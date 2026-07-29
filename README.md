# 🎓 Study Fatigue Analyzer

An AI-powered web application that monitors a student's eyes and mouth in real time through a webcam to detect signs of fatigue (blinking rate, yawning, eye closure) and provides live feedback, historical reports, and personalized recommendations.

## ✨ Features

- **Real-time AI Monitoring** — Uses MediaPipe Face Mesh to track eye and mouth landmarks and calculate Eye Aspect Ratio (EAR) and Mouth Aspect Ratio (MAR)
- **Automatic Calibration** — Calibrates thresholds to each user before monitoring begins
- **Fatigue Scoring** — Combines blink rate, yawn frequency, and eye-closure duration into a single fatigue score and recommendation
- **Session History** — Every monitoring session is saved and viewable in a history table
- **Detailed Reports** — Per-session report with AI-generated insights and a downloadable PDF
- **User Profile** — Aggregated statistics, achievement badges, and an AI performance summary
- **Notifications** — Optional sound/popup alerts when high fatigue is detected, plus break reminders
- **Dark/Light Theme** — Toggle available across the app
- **Secure Authentication** — Password hashing via Flask-Bcrypt, session management via Flask-Login

## 🛠 Tech Stack

- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt
- **AI / Computer Vision:** OpenCV, MediaPipe
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript, Jinja2
- **PDF Generation:** ReportLab

## 🚀 Setup Instructions

1. Clone the repository:

   ```
   git clone https://github.com/aminashujaat123-maker/study-fatigue-analyzer.git
   cd study-fatigue-analyzer
   ```

2. Create and activate a virtual environment:

   ```
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:

   ```
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root (see `.env.example`) and set your own `SECRET_KEY`.

5. Run the app:

   ```
   python app.py
   ```

6. Open `http://127.0.0.1:5000` in your browser.

## 📸 Screenshots

_(Add screenshots of the Dashboard, Monitoring page, and Report page here)_

## 👤 Author

**Amina Shujaat** — AI + Web Development Project
