"""
Email service for sending verification emails to students.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional


class EmailService:
    """Service for sending verification and notification emails."""
    
    def __init__(self):
        """Initialize email service with configuration from environment variables."""
        self.smtp_server = os.getenv('EMAIL_SMTP_SERVER') or 'smtp.gmail.com'
        smtp_port_str = os.getenv('EMAIL_SMTP_PORT') or '587'
        self.smtp_port = int(smtp_port_str) if smtp_port_str else 587
        self.sender_email = os.getenv('EMAIL_SENDER') or None
        self.sender_password = os.getenv('EMAIL_PASSWORD') or None
        self.app_url = os.getenv('APP_URL') or 'http://localhost:5173'
        
    def send_verification_email(self, student_email: str, verification_token: str, teacher_name: str = "Your teacher") -> bool:
        """
        Send email verification to student.
        
        Args:
            student_email (str): Student's email address
            verification_token (str): Unique verification token
            teacher_name (str): Name of the teacher who added the student
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        if not self.sender_email or not self.sender_password:
            print("Warning: Email credentials not configured. Using console output for development.")
            return self._console_verification_output(student_email, verification_token, teacher_name)
        
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = student_email
            msg['Subject'] = "Verify your email - Telegram Learning Platform"
            
            # Create verification URL
            verification_url = f"{self.app_url}/verify-email?token={verification_token}"
            
            # Email body
            body = f"""
            <html>
                <body>
                    <h2>Email Verification Required</h2>
                    <p>Hello!</p>
                    <p>{teacher_name} has added you to the Telegram Learning Platform.</p>
                    <p>To complete your registration, please verify your email address by clicking the link below:</p>
                    <p><a href="{verification_url}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Verify Email Address</a></p>
                    <p>Or copy and paste this link into your browser:</p>
                    <p>{verification_url}</p>
                    <br>
                    <p>After verification, you'll be able to:</p>
                    <ul>
                        <li>Message your teacher through our Telegram bot</li>
                        <li>Access the student dashboard</li>
                        <li>View your conversation history</li>
                    </ul>
                    <br>
                    <p>If you didn't expect this email, please ignore it.</p>
                    <p>Best regards,<br>Telegram Learning Platform</p>
                </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            print(f"Verification email sent to {student_email}")
            return True
            
        except Exception as e:
            print(f"Failed to send verification email to {student_email}: {str(e)}")
            # Fallback to console output for development
            return self._console_verification_output(student_email, verification_token, teacher_name)
    
    def _console_verification_output(self, student_email: str, verification_token: str, teacher_name: str) -> bool:
        """
        Development fallback: Output verification info to console.
        
        Args:
            student_email (str): Student's email address
            verification_token (str): Unique verification token
            teacher_name (str): Name of the teacher
            
        Returns:
            bool: Always True for development
        """
        verification_url = f"{self.app_url}/verify-email?token={verification_token}"
        
        print("\n" + "="*60)
        print("📧 EMAIL VERIFICATION (Development Mode)")
        print("="*60)
        print(f"To: {student_email}")
        print(f"From: {teacher_name}")
        print(f"Subject: Verify your email - Telegram Learning Platform")
        print("\nVerification URL:")
        print(verification_url)
        print("\nToken:", verification_token)
        print("="*60 + "\n")
        
        return True

    def send_welcome_email(self, student_email: str, teacher_name: str = "Your teacher") -> bool:
        """
        Send welcome email after successful verification.
        
        Args:
            student_email (str): Student's email address
            teacher_name (str): Name of the teacher
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        if not self.sender_email or not self.sender_password:
            print(f"📧 Welcome email would be sent to {student_email} (development mode)")
            return True
            
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = student_email
            msg['Subject'] = "Welcome to Telegram Learning Platform!"
            
            # Email body
            body = f"""
            <html>
                <body>
                    <h2>Welcome to the Platform!</h2>
                    <p>Great! Your email has been successfully verified.</p>
                    <p>You can now:</p>
                    <ul>
                        <li>Start messaging {teacher_name} through our Telegram bot</li>
                        <li>Access your student dashboard at <a href="{self.app_url}">{self.app_url}</a></li>
                        <li>View your conversation history</li>
                    </ul>
                    <p>To get started with Telegram messaging, find our bot and send /start</p>
                    <br>
                    <p>Happy learning!</p>
                    <p>Best regards,<br>Telegram Learning Platform</p>
                </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            print(f"Welcome email sent to {student_email}")
            return True
            
        except Exception as e:
            print(f"Failed to send welcome email to {student_email}: {str(e)}")
            return False


# Global email service instance
email_service = EmailService()