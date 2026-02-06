import streamlit as st
import random
import smtplib
import datetime
import os
import re
from email.mime.text import MIMEText
from github import Github
from dotenv import load_dotenv

# Load environment variables (Local dev)
load_dotenv()

# Page config
st.set_page_config(page_title="NSS Attendance Portal", page_icon="📝", layout="centered")

# Configuration (Supports both Local .env and Streamlit Secrets)
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN") or st.secrets.get("GITHUB_TOKEN")
GITHUB_REPO = os.getenv("GITHUB_REPO") or st.secrets.get("GITHUB_REPO")
SENDER_EMAIL = os.getenv("SENDER_EMAIL") or st.secrets.get("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD") or st.secrets.get("SENDER_PASSWORD")

# Custom CSS
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stButton>button { width: 100%; border-radius: 10px; height: 3em; background-color: #007bff; color: white; font-weight: bold; }
    .stTextInput>div>div>input { border-radius: 10px; }
    .success-msg { padding: 20px; background-color: #d4edda; color: #155724; border-radius: 10px; text-align: center; border: 1px solid #c3e6cb; }
    </style>
""", unsafe_allow_html=True)

# Helper Functions
def is_valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

def send_otp_email(target_email, otp):
    msg = MIMEText(f"Your NSS Attendance OTP is: {otp}")
    msg['Subject'] = 'NSS Attendance Verification'
    msg['From'] = SENDER_EMAIL
    msg['To'] = target_email
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)

def log_attendance_to_github(roll_no, email):
    g = Github(GITHUB_TOKEN)
    repo = g.get_repo(GITHUB_REPO)
    file_path = "attendance.csv"
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_row = f"{roll_no},{email},{timestamp}\n"
    try:
        contents = repo.get_contents(file_path)
        updated_data = contents.decoded_content.decode() + new_row
        repo.update_file(contents.path, f"Add attendance for {roll_no}", updated_data, contents.sha)
    except:
        header = "Roll Number,Email,Timestamp\n"
        repo.create_file(file_path, "Initial attendance file", header + new_row)

# App Title
st.title("🏛️ NSS Attendance Portal")
st.markdown("---")

# Session State
if 'otp' not in st.session_state:
    st.session_state.otp = None
if 'otp_sent' not in st.session_state:
    st.session_state.otp_sent = False

# UI Logic
with st.container():
    col1, col2 = st.columns(2)
    with col1:
        roll_no = st.text_input("Roll Number", placeholder="e.g. 21CS001")
    with col2:
        email = st.text_input("Email ID", placeholder="yourname@gmail.com")

    if not st.session_state.otp_sent:
        if st.button("Send Verification OTP"):
            if not roll_no or not email:
                st.error("Please fill in all fields.")
            elif not is_valid_email(email):
                st.error("Please enter a valid email address.")
            else:
                try:
                    with st.spinner("Sending OTP..."):
                        otp = str(random.randint(100000, 999999))
                        send_otp_email(email, otp)
                        st.session_state.otp = otp
                        st.session_state.otp_sent = True
                        st.success("OTP sent to your email!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Failed to send email: {str(e)}")
    else:
        user_otp = st.text_input("Enter 6-digit OTP", type="password")
        if st.button("Verify & Log Attendance"):
            if user_otp == st.session_state.otp:
                try:
                    with st.spinner("Logging attendance..."):
                        log_attendance_to_github(roll_no, email)
                        st.markdown(f'<div class="success-msg">🎉 Success! Attendance logged for {roll_no}</div>', unsafe_allow_html=True)
                        st.balloons()
                        st.session_state.otp_sent = False
                        st.session_state.otp = None
                except Exception as e:
                    st.error(f"GitHub Error: {str(e)}")
            else:
                st.error("Invalid OTP. Please try again.")
        
        if st.button("Resend OTP"):
            st.session_state.otp_sent = False
            st.rerun()

st.markdown("---")
st.caption("NSS Attendance System - Powered by Streamlit")
