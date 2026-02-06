# NSS Student Attendance Tracking Web App

A modular attendance tracking system built with **FastAPI** and **Streamlit**, using a GitHub repository as a flat-file database.

## Features
- **OTP Authentication**: 6-digit OTP sent via email (smtplib).
- **GitHub Persistence**: Attendance logs are pushed to `attendance.csv` using the GitHub API.
- **Modern UI**: Clean and responsive Streamlit interface.

## Tech Stack
- **Frontend**: Streamlit
- **Backend**: FastAPI
- **Database**: GitHub (CSV file)
- **Email**: Gmail SMTP

## Setup
1. Clone the repo.
2. Install dependencies: `pip install -r requirements.txt`.
3. Create a `.env` file with:
   - `GITHUB_TOKEN`
   - `GITHUB_REPO`
   - `SENDER_EMAIL`
   - `SENDER_PASSWORD`
4. Run Backend: `python main.py`.
5. Run Frontend: `streamlit run app.py`.
