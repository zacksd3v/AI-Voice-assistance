import smtplib
from email.mime.text import MIMEText

def send_email(subject, msg, email, name, smtp_server='smtp.gmail.com', smtp_port=587):
    msg = MIMEText(msg)
    msg['Subject'] = subject
    msg['From'] = email
    msg['To'] = 'support.ai@200.com'
    msg['Return-Path'] = email

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login("deepseek.ai@support.com", "exzjrqyajfgityiq")
        server.sendmail(email, ['deepseek.ai@support.com'], msg.as_string())
    except Exception as e:
        print(f"Error: {e}")
    finally:
        server.quit()