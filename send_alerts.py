import smtplib
from email.mime.text import MIMEText
import pandas as pd

# --- Email Configuration ---
# IMPORTANT: Do not hardcode credentials in a real application.
# Use environment variables or a secure secrets manager.
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_gmail_app_password" # Use an App Password from Google
MENTOR_EMAIL = "mentor_email@example.com" # The recipient

def send_alert_email(student_name, student_id, risk_factors):
    """Sends an email alert for a high-risk student."""
    subject = f"High-Risk Alert for Student: {student_name}"
    body = f"""
    Hello Mentor,

    This is an automated alert from the Student Success Dashboard.

    Student '{student_name}' (ID: {student_id}) has been flagged as HIGH RISK.

    Contributing Factors:
    {risk_factors}

    Please review their profile on the dashboard and initiate an intervention.

    Thank you.
    """
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = SENDER_EMAIL
    msg['To'] = MENTOR_EMAIL

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp_server:
            smtp_server.login(SENDER_EMAIL, SENDER_PASSWORD)
            smtp_server.sendmail(SENDER_EMAIL, MENTOR_EMAIL, msg.as_string())
        print(f"Alert sent for {student_name}")
    except Exception as e:
        print(f"Error sending email for {student_name}: {e}")

def check_for_alerts():
    """Checks the data for high-risk students and triggers alerts."""
    df = pd.read_csv('consolidated_student_data.csv')
    high_risk_students = df[df['risk_levels'] == 'High']

    if high_risk_students.empty:
        print("No high-risk students found. No alerts sent.")
        return

    print(f"Found {len(high_risk_students)} high-risk students. Sending alerts...")

    for index, student in high_risk_students.iterrows():
        factors = []
        if student['Attendance_Percentage'] < 80: factors.append(f"- Low Attendance ({student['Attendance_Percentage']}%)")
        if student['Average_Grade'] < 65: factors.append(f"- Low Grades ({student['Average_Grade']}%)")
        if student['Behavior_Incidents'] > 2: factors.append(f"- High Behavior Incidents ({student['Behavior_Incidents']})")
        
        risk_factors_str = "\n".join(factors)
        send_alert_email(student, student, risk_factors_str)

if __name__ == "__main__":
    check_for_alerts()