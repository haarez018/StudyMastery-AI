import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from backend.config import settings
import logging

logger = logging.getLogger(__name__)

class EmailService:
    @staticmethod
    def send_verification_email(email: str, verification_code: str):
        """Send email verification code"""
        try:
            msg = MIMEMultipart()
            msg['From'] = settings.SMTP_EMAIL
            msg['To'] = email
            msg['Subject'] = "StudyMasteryAI - Verify Your Email"
            
            body = f"""
            <html>
                <body>
                    <h2>Welcome to StudyMasteryAI! 🎓</h2>
                    <p>Your verification code is: <strong>{verification_code}</strong></p>
                    <p>This code expires in 24 hours.</p>
                    <p>If you didn't create this account, please ignore this email.</p>
                </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            server = smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT)
            server.starttls()
            server.login(settings.SMTP_EMAIL, settings.SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Verification email sent to {email}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    @staticmethod
    def send_password_reset_email(email: str, reset_link: str):
        """Send password reset link"""
        try:
            msg = MIMEMultipart()
            msg['From'] = settings.SMTP_EMAIL
            msg['To'] = email
            msg['Subject'] = "StudyMasteryAI - Reset Your Password"
            
            body = f"""
            <html>
                <body>
                    <h2>Reset Your Password</h2>
                    <p>Click the link below to reset your password:</p>
                    <p><a href="{reset_link}">Reset Password</a></p>
                    <p>This link expires in 1 hour.</p>
                </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            server = smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT)
            server.starttls()
            server.login(settings.SMTP_EMAIL, settings.SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Reset email sent to {email}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False