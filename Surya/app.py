import json
from datetime import datetime, timezone

from flask import (Flask, Blueprint, render_template, redirect, url_for,
                   flash, request, session)
from flask_login import (LoginManager, login_user, logout_user, 
                         login_required, current_user)
from flask_wtf.csrf import generate_csrf

from models import db, User, Quiz, Question, Option, QuizAttempt
from forms import LoginForm, RegisterForm, QuizForm, QuestionForm
from decorators import admin_required

# ─── App Factory ────────────────────────────────────────────────────────────────

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'quiz-app-secret-key-change-in-production'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quiz.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Make csrf_token() available in ALL templates (including manual forms)
    @app.context_processor
    def inject_csrf_token():
        return dict(csrf_token=generate_csrf)

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)

    return app


# ─── Auth Blueprint ─────────────────────────────────────────────────────────────

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Logged in successfully!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.index'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('auth/login.html', form=form)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = RegisterForm()
    if form.validate_on_submit():
        # Check if username or email already exists
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already taken.', 'danger')
            return render_template('auth/register.html', form=form)
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered.', 'danger')
            return render_template('auth/register.html', form=form)

        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))


# ─── Main Blueprint ─────────────────────────────────────────────────────────────

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    return render_template('index.html')


@main_bp.route('/quizzes')
@login_required
def quiz_list():
    quizzes = Quiz.query.filter_by(is_published=True).order_by(Quiz.created_at.desc()).all()
    return render_template('quiz/list.html', quizzes=quizzes)


@main_bp.route('/quiz/<int:quiz_id>', methods=['GET', 'POST'])
@login_required
def take_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)

    if not quiz.is_published:
        flash('This quiz is not available.', 'warning')
        return redirect(url_for('main.quiz_list'))

    questions = Question.query.filter_by(quiz_id=quiz_id).order_by(Question.order).all()

    if not questions:
        flash('This quiz has no questions yet.', 'warning')
        return redirect(url_for('main.quiz_list'))

    if request.method == 'GET':
        # Store start time in session
        started_at = datetime.now(timezone.utc)
        session[f'quiz_{quiz_id}_start'] = started_at.isoformat()
        return render_template('quiz/take.html', quiz=quiz, questions=questions,
                               time_limit=quiz.time_limit)

    # POST - Submit quiz
    started_iso = session.get(f'quiz_{quiz_id}_start')
    if not started_iso:
        flash('Invalid quiz session. Please try again.', 'danger')
        return redirect(url_for('main.quiz_list'))

    started_at = datetime.fromisoformat(started_iso)
    now = datetime.now(timezone.utc)
    elapsed = (now - started_at).total_seconds()

    # Allow 5-second grace period for network latency
    if elapsed > quiz.time_limit + 5:
        flash('Time expired! Your quiz was not submitted in time.', 'danger')
        session.pop(f'quiz_{quiz_id}_start', None)
        return redirect(url_for('main.quiz_list'))

    # Calculate score
    score = 0
    total = len(questions)
    user_answers = {}

    for question in questions:
        selected_option_id = request.form.get(f'question_{question.id}')
        if selected_option_id:
            user_answers[str(question.id)] = selected_option_id
            option = db.session.get(Option, int(selected_option_id))
            if option and option.is_correct:
                score += 1

    percentage = round((score / total * 100), 2) if total > 0 else 0
    time_taken = int(elapsed)

    attempt = QuizAttempt(
        user_id=current_user.id,
        quiz_id=quiz_id,
        score=score,
        total=total,
        percentage=percentage,
        started_at=started_at,
        time_taken=time_taken,
        user_answers=json.dumps(user_answers)
    )
    db.session.add(attempt)
    db.session.commit()

    # Clean up session
    session.pop(f'quiz_{quiz_id}_start', None)

    return redirect(url_for('main.quiz_result', quiz_id=quiz_id, attempt_id=attempt.id))


@main_bp.route('/quiz/<int:quiz_id>/result/<int:attempt_id>')
@login_required
def quiz_result(quiz_id, attempt_id):
    attempt = QuizAttempt.query.get_or_404(attempt_id)

    # Only allow the user who took the quiz to view the result
    if attempt.user_id != current_user.id:
        flash('You cannot view this result.', 'danger')
        return redirect(url_for('main.quiz_list'))

    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).order_by(Question.order).all()
    user_answers = json.loads(attempt.user_answers)

    return render_template('quiz/result.html', quiz=quiz, attempt=attempt,
                           questions=questions, user_answers=user_answers)


@main_bp.route('/history')
@login_required
def history():
    attempts = QuizAttempt.query.filter_by(user_id=current_user.id)\
        .order_by(QuizAttempt.finished_at.desc()).all()
    return render_template('quiz/history.html', attempts=attempts)


@main_bp.route('/leaderboard')
@login_required
def leaderboard():
    scores = db.session.query(
        QuizAttempt, User, Quiz
    ).join(User, QuizAttempt.user_id == User.id
    ).join(Quiz, QuizAttempt.quiz_id == Quiz.id
    ).order_by(QuizAttempt.percentage.desc(), QuizAttempt.time_taken.asc()
    ).limit(50).all()

    return render_template('quiz/leaderboard.html', scores=scores)


# ─── Admin Blueprint ────────────────────────────────────────────────────────────

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    quizzes = Quiz.query.order_by(Quiz.created_at.desc()).all()
    total_quizzes = Quiz.query.count()
    total_questions = Question.query.count()
    total_attempts = QuizAttempt.query.count()

    return render_template('admin/dashboard.html', quizzes=quizzes,
                           total_quizzes=total_quizzes,
                           total_questions=total_questions,
                           total_attempts=total_attempts)


@admin_bp.route('/quiz/new', methods=['GET', 'POST'])
@login_required
@admin_required
def create_quiz():
    form = QuizForm()
    if form.validate_on_submit():
        quiz = Quiz(
            title=form.title.data,
            description=form.description.data,
            time_limit=form.time_limit.data * 60,  # convert minutes to seconds
            is_published=form.is_published.data,
            created_by=current_user.id
        )
        db.session.add(quiz)
        db.session.commit()
        flash('Quiz created successfully!', 'success')
        return redirect(url_for('admin.manage_questions', quiz_id=quiz.id))

    return render_template('admin/quiz_form.html', form=form, quiz=None)


@admin_bp.route('/quiz/<int:quiz_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    form = QuizForm(obj=quiz)

    if request.method == 'GET':
        # Convert seconds back to minutes for the form
        form.time_limit.data = quiz.time_limit // 60

    if form.validate_on_submit():
        quiz.title = form.title.data
        quiz.description = form.description.data
        quiz.time_limit = form.time_limit.data * 60
        quiz.is_published = form.is_published.data
        db.session.commit()
        flash('Quiz updated successfully!', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/quiz_form.html', form=form, quiz=quiz)


@admin_bp.route('/quiz/<int:quiz_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    db.session.delete(quiz)
    db.session.commit()
    flash('Quiz deleted successfully!', 'success')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/quiz/<int:quiz_id>/questions')
@login_required
@admin_required
def manage_questions(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).order_by(Question.order).all()
    return render_template('admin/manage_questions.html', quiz=quiz, questions=questions)


@admin_bp.route('/quiz/<int:quiz_id>/question/new', methods=['GET', 'POST'])
@login_required
@admin_required
def add_question(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    form = QuestionForm()

    if form.validate_on_submit():
        # Get next order number
        last_question = Question.query.filter_by(quiz_id=quiz_id)\
            .order_by(Question.order.desc()).first()
        next_order = (last_question.order + 1) if last_question else 1

        question = Question(
            quiz_id=quiz_id,
            text=form.text.data,
            order=next_order
        )
        db.session.add(question)
        db.session.flush()  # get question.id

        # Create 4 options
        options_data = [
            ('a', form.option_a.data),
            ('b', form.option_b.data),
            ('c', form.option_c.data),
            ('d', form.option_d.data),
        ]
        for key, text in options_data:
            option = Option(
                question_id=question.id,
                text=text,
                is_correct=(key == form.correct_option.data)
            )
            db.session.add(option)

        db.session.commit()
        flash('Question added successfully!', 'success')
        return redirect(url_for('admin.manage_questions', quiz_id=quiz_id))

    return render_template('admin/question_form.html', form=form, quiz=quiz, question=None)


@admin_bp.route('/question/<int:question_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_question(question_id):
    question = Question.query.get_or_404(question_id)
    quiz = question.quiz
    form = QuestionForm()

    if request.method == 'GET':
        form.text.data = question.text
        options = question.options
        if len(options) >= 4:
            form.option_a.data = options[0].text
            form.option_b.data = options[1].text
            form.option_c.data = options[2].text
            form.option_d.data = options[3].text
            # Find which option is correct
            for i, opt in enumerate(options):
                if opt.is_correct:
                    form.correct_option.data = ['a', 'b', 'c', 'd'][i]
                    break

    if form.validate_on_submit():
        question.text = form.text.data

        # Update options
        options = question.options
        options_data = [
            (options[0] if len(options) > 0 else None, form.option_a.data, 'a'),
            (options[1] if len(options) > 1 else None, form.option_b.data, 'b'),
            (options[2] if len(options) > 2 else None, form.option_c.data, 'c'),
            (options[3] if len(options) > 3 else None, form.option_d.data, 'd'),
        ]

        for opt, text, key in options_data:
            if opt:
                opt.text = text
                opt.is_correct = (key == form.correct_option.data)
            else:
                new_opt = Option(
                    question_id=question.id,
                    text=text,
                    is_correct=(key == form.correct_option.data)
                )
                db.session.add(new_opt)

        db.session.commit()
        flash('Question updated successfully!', 'success')
        return redirect(url_for('admin.manage_questions', quiz_id=quiz.id))

    return render_template('admin/question_form.html', form=form, quiz=quiz, question=question)


@admin_bp.route('/question/<int:question_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_question(question_id):
    question = Question.query.get_or_404(question_id)
    quiz_id = question.quiz_id
    db.session.delete(question)
    db.session.commit()
    flash('Question deleted successfully!', 'success')
    return redirect(url_for('admin.manage_questions', quiz_id=quiz_id))


# ─── Run ────────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5001)
