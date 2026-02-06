import os
import random
import smtplib
import datetime
import pandas as pd
from io import StringIO
from email.mime.text import MIMEText
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from github import Github
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="NSS Attendance API")

# Configuration
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO = os.getenv("GITHUB_REPO")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")

# In-memory OTP storage (For demo purposes, use Redis or a DB for production)
otp_store = {}

class OTPRequest(BaseModel):
    email: EmailStr
    roll_number: str

class VerifyRequest(BaseModel):
    email: EmailStr
    roll_number: str
    otp: str

def send_email(target_email: str, otp: str):
    msg = MIMEText(f"Your NSS Attendance OTP is: {otp}")
    msg['Subject'] = 'NSS Attendance Verification'
    msg['From'] = SENDER_EMAIL
    msg['To'] = target_email

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")

@app.post("/send-otp")
async def send_otp(request: OTPRequest):
    otp = str(random.randint(100000, 999999))
    otp_store[request.email] = otp
    send_email(request.email, otp)
    return {"message": "OTP sent successfully"}

@app.post("/verify-otp-and-log")
async def verify_otp_and_log(request: VerifyRequest):
    if request.email not in otp_store or otp_store[request.email] != request.otp:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    
    # Process attendance logging to GitHub
    try:
        g = Github(GITHUB_TOKEN)
        repo = g.get_repo(GITHUB_REPO)
        
        file_path = "attendance.csv"
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_row = f"{request.roll_number},{request.email},{timestamp}\n"

        try:
            # Try to get existing file
            contents = repo.get_contents(file_path)
            current_data = contents.decoded_content.decode()
            updated_data = current_data + new_row
            repo.update_file(contents.path, f"Add attendance for {request.roll_number}", updated_data, contents.sha)
        except Exception:
            # Create new file if it doesn't exist
            header = "Roll Number,Email,Timestamp\n"
            repo.create_file(file_path, "Initial attendance file", header + new_row)

        # Clear OTP after successful use
        del otp_store[request.email]
        
        return {"message": "Attendance logged successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"GitHub Update Failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
