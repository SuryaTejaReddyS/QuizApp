from app import create_app
from models import db, User, Quiz, Question, Option

app = create_app()


def add_question(quiz_id, order, text, options):
    """options: list of (text, is_correct)"""
    q = Question(quiz_id=quiz_id, text=text, order=order)
    db.session.add(q)
    db.session.flush()
    for opt_text, is_correct in options:
        db.session.add(Option(question_id=q.id, text=opt_text, is_correct=is_correct))


with app.app_context():
    db.create_all()

    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', email='admin@quiz.com', is_admin=True)
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.flush()
        print('Admin user created.')
    else:
        print('Admin already exists, adding quizzes only.')

    # ─── Quiz 1: Python Basics (5 questions, 5 min) ───────────────────────────
    if not Quiz.query.filter_by(title='Python Basics').first():
        q = Quiz(title='Python Basics',
                 description='Fundamental Python concepts for beginners.',
                 time_limit=300, is_published=True, created_by=admin.id)
        db.session.add(q)
        db.session.flush()

        add_question(q.id, 1, 'What is the output of print(2 ** 3)?', [
            ('6', False), ('8', True), ('9', False), ('5', False)])
        add_question(q.id, 2, 'Which keyword defines a function in Python?', [
            ('function', False), ('func', False), ('def', True), ('define', False)])
        add_question(q.id, 3, 'What is the data type of 3.14 in Python?', [
            ('int', False), ('float', True), ('str', False), ('double', False)])
        add_question(q.id, 4, 'Which of these is a mutable data type?', [
            ('tuple', False), ('string', False), ('list', True), ('int', False)])
        add_question(q.id, 5, 'What does len() return?', [
            ('Data type of object', False), ('Number of items in object', True),
            ('Maximum value', False), ('Memory address', False)])
        print('Quiz 1: Python Basics added (5 questions)')

    # ─── Quiz 2: Data Structures (8 questions, 10 min) ────────────────────────
    if not Quiz.query.filter_by(title='Data Structures').first():
        q = Quiz(title='Data Structures',
                 description='Test your knowledge of arrays, stacks, queues, trees and graphs.',
                 time_limit=600, is_published=True, created_by=admin.id)
        db.session.add(q)
        db.session.flush()

        add_question(q.id, 1, 'Which data structure uses LIFO order?', [
            ('Queue', False), ('Stack', True), ('Array', False), ('Tree', False)])
        add_question(q.id, 2, 'Which data structure uses FIFO order?', [
            ('Stack', False), ('Tree', False), ('Queue', True), ('Graph', False)])
        add_question(q.id, 3, 'What is the time complexity of binary search?', [
            ('O(n)', False), ('O(log n)', True), ('O(n²)', False), ('O(1)', False)])
        add_question(q.id, 4, 'Which traversal visits root node first?', [
            ('Inorder', False), ('Postorder', False), ('Preorder', True), ('Level order', False)])
        add_question(q.id, 5, 'What is the worst-case time complexity of quicksort?', [
            ('O(n log n)', False), ('O(n)', False), ('O(n²)', True), ('O(log n)', False)])
        add_question(q.id, 6, 'A linked list node contains:', [
            ('Only data', False), ('Only pointer', False),
            ('Data and pointer to next node', True), ('Two pointers only', False)])
        add_question(q.id, 7, 'Which data structure is used to implement recursion?', [
            ('Queue', False), ('Stack', True), ('Array', False), ('Heap', False)])
        add_question(q.id, 8, 'What is a complete binary tree?', [
            ('All nodes have 2 children', False),
            ('All levels filled except possibly last, filled left to right', True),
            ('A tree with only leaf nodes', False),
            ('A tree with no children', False)])
        print('Quiz 2: Data Structures added (8 questions)')

    # ─── Quiz 3: Web Development Basics (7 questions, 8 min) ──────────────────
    if not Quiz.query.filter_by(title='Web Development Basics').first():
        q = Quiz(title='Web Development Basics',
                 description='HTML, CSS and JavaScript fundamentals every developer should know.',
                 time_limit=480, is_published=True, created_by=admin.id)
        db.session.add(q)
        db.session.flush()

        add_question(q.id, 1, 'What does HTML stand for?', [
            ('Hyper Text Markup Language', True),
            ('High Text Machine Language', False),
            ('Hyperlinks and Text Markup Language', False),
            ('Home Tool Markup Language', False)])
        add_question(q.id, 2, 'Which HTML tag is used to link an external CSS file?', [
            ('<style>', False), ('<css>', False), ('<link>', True), ('<script>', False)])
        add_question(q.id, 3, 'Which CSS property changes text color?', [
            ('font-color', False), ('text-color', False), ('color', True), ('foreground', False)])
        add_question(q.id, 4, 'What does DOM stand for?', [
            ('Document Object Model', True), ('Data Object Model', False),
            ('Document Oriented Model', False), ('Digital Object Module', False)])
        add_question(q.id, 5, 'Which JavaScript method selects an element by its ID?', [
            ('document.getElement()', False), ('document.getElementById()', True),
            ('document.selectId()', False), ('document.findById()', False)])
        add_question(q.id, 6, 'Which HTTP method is used to send form data to a server?', [
            ('GET', False), ('POST', True), ('PUT', False), ('DELETE', False)])
        add_question(q.id, 7, 'What does CSS stand for?', [
            ('Computer Style Sheets', False), ('Cascading Style Sheets', True),
            ('Creative Style System', False), ('Colorful Style Sheets', False)])
        print('Quiz 3: Web Development Basics added (7 questions)')

    # ─── Quiz 4: Database & SQL (6 questions, 7 min) ──────────────────────────
    if not Quiz.query.filter_by(title='Database & SQL').first():
        q = Quiz(title='Database & SQL',
                 description='Core SQL queries, joins, keys and database design concepts.',
                 time_limit=420, is_published=True, created_by=admin.id)
        db.session.add(q)
        db.session.flush()

        add_question(q.id, 1, 'Which SQL statement retrieves data from a database?', [
            ('INSERT', False), ('UPDATE', False), ('SELECT', True), ('DELETE', False)])
        add_question(q.id, 2, 'What is a PRIMARY KEY?', [
            ('A key that can have NULL values', False),
            ('A unique identifier for each record in a table', True),
            ('A key linking two tables', False),
            ('A key that allows duplicates', False)])
        add_question(q.id, 3, 'Which JOIN returns all records from both tables?', [
            ('INNER JOIN', False), ('LEFT JOIN', False),
            ('RIGHT JOIN', False), ('FULL OUTER JOIN', True)])
        add_question(q.id, 4, 'What does GROUP BY do in SQL?', [
            ('Sorts results in ascending order', False),
            ('Groups rows with same values into summary rows', True),
            ('Filters records based on a condition', False),
            ('Joins two tables together', False)])
        add_question(q.id, 5, 'Which command removes all rows from a table without deleting it?', [
            ('DELETE', False), ('DROP', False), ('TRUNCATE', True), ('REMOVE', False)])
        add_question(q.id, 6, 'What is a FOREIGN KEY?', [
            ('A key used for encryption', False),
            ('A field that links to the primary key of another table', True),
            ('A key with no constraints', False),
            ('A unique key in a table', False)])
        print('Quiz 4: Database & SQL added (6 questions)')

    # ─── Quiz 5: Operating Systems (9 questions, 10 min) ──────────────────────
    if not Quiz.query.filter_by(title='Operating Systems').first():
        q = Quiz(title='Operating Systems',
                 description='Processes, memory management, scheduling and OS concepts.',
                 time_limit=600, is_published=True, created_by=admin.id)
        db.session.add(q)
        db.session.flush()

        add_question(q.id, 1, 'What is a process in an OS?', [
            ('A program stored on disk', False),
            ('A program in execution', True),
            ('A file in memory', False),
            ('An input/output device', False)])
        add_question(q.id, 2, 'Which scheduling algorithm gives the shortest job priority?', [
            ('FCFS', False), ('Round Robin', False), ('SJF', True), ('Priority Scheduling', False)])
        add_question(q.id, 3, 'What is a deadlock?', [
            ('A process that runs forever', False),
            ('A situation where processes wait for each other indefinitely', True),
            ('A memory overflow error', False),
            ('A CPU scheduling failure', False)])
        add_question(q.id, 4, 'What is virtual memory?', [
            ('Physical RAM installed in a computer', False),
            ('Memory on the GPU', False),
            ('Technique to use disk space as extended RAM', True),
            ('Cache memory in the CPU', False)])
        add_question(q.id, 5, 'Which is NOT a valid page replacement algorithm?', [
            ('LRU', False), ('FIFO', False), ('Optimal', False), ('LIFO Sort', True)])
        add_question(q.id, 6, 'What does a semaphore do?', [
            ('Manages CPU scheduling', False),
            ('Controls access to shared resources among processes', True),
            ('Handles file I/O operations', False),
            ('Allocates virtual memory', False)])
        add_question(q.id, 7, 'What is thrashing?', [
            ('High CPU utilization', False),
            ('Excessive page swapping causing low CPU utilization', True),
            ('A type of CPU scheduling', False),
            ('Overflow of the process queue', False)])
        add_question(q.id, 8, 'Which memory allocation strategy fits the smallest sufficient block?', [
            ('First Fit', False), ('Best Fit', True), ('Worst Fit', False), ('Next Fit', False)])
        add_question(q.id, 9, 'What is a thread?', [
            ('An independent process', False),
            ('The smallest unit of CPU execution within a process', True),
            ('A type of memory block', False),
            ('A network connection', False)])
        print('Quiz 5: Operating Systems added (9 questions)')

    # ─── Quiz 6: Computer Networks (8 questions, 10 min) ──────────────────────
    if not Quiz.query.filter_by(title='Computer Networks').first():
        q = Quiz(title='Computer Networks',
                 description='Protocols, OSI model, IP addressing and networking fundamentals.',
                 time_limit=600, is_published=True, created_by=admin.id)
        db.session.add(q)
        db.session.flush()

        add_question(q.id, 1, 'How many layers does the OSI model have?', [
            ('4', False), ('5', False), ('6', False), ('7', True)])
        add_question(q.id, 2, 'Which layer of OSI is responsible for routing?', [
            ('Data Link Layer', False), ('Network Layer', True),
            ('Transport Layer', False), ('Session Layer', False)])
        add_question(q.id, 3, 'What does IP stand for?', [
            ('Internet Protocol', True), ('Internal Process', False),
            ('Input Port', False), ('Interface Packet', False)])
        add_question(q.id, 4, 'Which protocol is used for sending emails?', [
            ('FTP', False), ('HTTP', False), ('SMTP', True), ('DNS', False)])
        add_question(q.id, 5, 'What is the purpose of DNS?', [
            ('Encrypting data', False),
            ('Translating domain names to IP addresses', True),
            ('Assigning IP addresses dynamically', False),
            ('Routing packets between networks', False)])
        add_question(q.id, 6, 'Which protocol ensures reliable data transfer?', [
            ('UDP', False), ('TCP', True), ('IP', False), ('HTTP', False)])
        add_question(q.id, 7, 'What is the default port for HTTPS?', [
            ('80', False), ('21', False), ('443', True), ('8080', False)])
        add_question(q.id, 8, 'What does MAC address stand for?', [
            ('Machine Access Control', False),
            ('Media Access Control', True),
            ('Main Address Code', False),
            ('Multiple Access Channel', False)])
        print('Quiz 6: Computer Networks added (8 questions)')

    db.session.commit()
    print('\nAll quizzes seeded successfully!')
    print('Admin login: username=admin, password=admin123')
