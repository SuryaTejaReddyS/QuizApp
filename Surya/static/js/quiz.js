document.addEventListener('DOMContentLoaded', function () {
    // Highlight selected option
    document.querySelectorAll('.option-radio').forEach(function (radio) {
        radio.addEventListener('change', function () {
            // Remove highlight from all options in this question
            var questionCard = this.closest('.question-card');
            questionCard.querySelectorAll('.option-label').forEach(function (label) {
                label.classList.remove('selected');
            });
            // Add highlight to selected option
            this.closest('.option-label').classList.add('selected');
        });
    });

    // Confirm before submit if there are unanswered questions
    var quizForm = document.getElementById('quiz-form');
    if (quizForm) {
        quizForm.addEventListener('submit', function (e) {
            // Skip confirmation if auto-submitted by timer
            if (this.dataset.autoSubmit === 'true') return;

            var totalQuestions = document.querySelectorAll('.question-card').length;
            var answeredQuestions = document.querySelectorAll('.option-radio:checked').length;
            var unanswered = totalQuestions - answeredQuestions;

            if (unanswered > 0) {
                if (!confirm('You have ' + unanswered + ' unanswered question(s). Submit anyway?')) {
                    e.preventDefault();
                }
            }
        });
    }
});
