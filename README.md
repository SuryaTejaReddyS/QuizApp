====================================================
  QuizApp - Python Flask Web Application
  College Project
====================================================

REQUIREMENTS
------------
- Python 3.10 or higher
- Download from: https://www.python.org/downloads/
- IMPORTANT (Windows): During installation, tick "Add Python to PATH"


HOW TO RUN (Windows)
--------------------
1. Extract the ZIP file to a folder (e.g., Desktop)

2. Open Command Prompt:
   - Press Windows + R, type "cmd", press Enter
   - Navigate to the project folder:
     cd Desktop\Surya

3. Create virtual environment:
     python -m venv venv

4. Activate virtual environment:
     venv\Scripts\activate
   (You should see "(venv)" appear at the start of the line)

5. Install dependencies:
     pip install -r requirements.txt

6. Set up the database with sample quizzes:
     python seed.py

7. Run the app:
     python app.py

8. Open your browser and go to:
     http://127.0.0.1:5001


HOW TO RUN (Mac)
----------------
1. Open Terminal and navigate to the project folder:
     cd ~/Desktop/Surya

2. Create virtual environment:
     python3 -m venv venv

3. Activate virtual environment:
     source venv/bin/activate

4. Install dependencies:
     pip install -r requirements.txt

5. Set up the database with sample quizzes:
     python seed.py

6. Run the app:
     python app.py

7. Open your browser and go to:
     http://127.0.0.1:5001


LOGIN DETAILS
-------------
Admin Account:
  Username : admin
  Password : admin123

  (Use admin account to create/edit/delete quizzes)

Student Account:
  Register a new account at http://127.0.0.1:5001/auth/register


FEATURES
--------
- 6 ready-made quizzes with 43 questions total
- Timed quizzes with countdown timer
- Score tracking and result breakdown
- Global leaderboard
- Admin panel to create and manage quizzes


QUIZZES INCLUDED
----------------
1. Python Basics          -  5 questions -  5 minutes
2. Data Structures        -  8 questions - 10 minutes
3. Web Development Basics -  7 questions -  8 minutes
4. Database & SQL         -  6 questions -  7 minutes
5. Operating Systems      -  9 questions - 10 minutes
6. Computer Networks      -  8 questions - 10 minutes


STOPPING THE APP
----------------
Press Ctrl + C in the terminal/command prompt to stop the server.


RESTARTING NEXT TIME
--------------------
Windows:
  venv\Scripts\activate
  python app.py

Mac:
  source venv/bin/activate
  python app.py

====================================================
