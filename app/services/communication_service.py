from collections import defaultdict
from datetime import datetime, timedelta
import httpx
import resend
from app.database import get_db
from app.services.user_service import UserService, get_user_service
from fastapi import Depends
from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException
import requests
import http.client
import json
import logging
from typing import List, Dict
from app.config import settings

logger = logging.getLogger(__name__)

SHORT_URL = "0"
SHORT_URL_EXPIRY = "60"
REAL_TIME_RESPONSE = "1"
resend.api_key = settings.resend_api_key

# Date and time formatting
TIME_FORMAT = "%I:%M %p"
DATE_TIME_FORMAT = "%d-%b-%Y %I:%M %p"
DATE_FORMAT = "%d-%b-%Y"

class CommunicationService:
    def __init__(self, db,
            user_service: UserService,
            logo_path: str = "logo.jpg"):
        
        self.db = db
        self.user_service = user_service
        self.logo_path = logo_path

    async def send_verification_email(self, email: str, firstname: str, token: str):
        try:
            verify_link = f"https://beta.openresume.pro/verify-email?token={token}"
            
            # Black & White Premium Template
            html_content = f"""
            <!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
            <html xmlns="http://www.w3.org/1999/xhtml">
            <body style="margin: 0; padding: 0; background-color: #f8f9fa; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
                <table width="100%" border="0" cellspacing="0" cellpadding="0" style="background-color: #f8f9fa; padding: 40px 20px;">
                    <tr>
                        <td align="center">
                            <table width="100%" border="0" cellspacing="0" cellpadding="0" style="max-width: 520px; background-color: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.03);">
                                <tr>
                                    <td style="padding: 40px;">
                                        <!-- Logo (Text only) -->
                                        <div style="font-weight: 700; font-size: 18px; color: #111827; letter-spacing: -0.5px; margin-bottom: 32px;">
                                            OpenResume
                                        </div>

                                        <!-- Content -->
                                        <h1 style="font-size: 24px; font-weight: 700; color: #111827; letter-spacing: -0.5px; margin: 0 0 16px 0;">Verify your email address</h1>
                                        <p style="font-size: 15px; line-height: 1.6; color: #4b5563; margin-bottom: 32px;">
                                            Hi {firstname},<br/><br/>
                                            Thank you for joining OpenResume. To get started, please confirm your email address by clicking the button below.
                                        </p>

                                        <!-- Black Button -->
                                        <table border="0" cellspacing="0" cellpadding="0" style="margin-bottom: 32px;">
                                            <tr>
                                                <td align="center" bgcolor="#111827" style="border-radius: 8px;">
                                                    <a href="{verify_link}" style="display: inline-block; padding: 14px 28px; font-size: 15px; font-weight: 600; color: #ffffff; text-decoration: none; background-color: #111827; border-radius: 8px;">
                                                        Verify Email Address
                                                    </a>
                                                </td>
                                            </tr>
                                        </table>

                                        <p style="font-size: 13px; color: #9ca3af; line-height: 1.5; margin: 0;">
                                            This link expires in 1 hour. If you didn't create this account, you can safely ignore this email.
                                        </p>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 0 40px 40px 40px; border-top: 1px solid #f3f4f6; padding-top: 24px;">
                                        <p style="font-size: 12px; color: #9ca3af; margin: 0;">
                                            &copy; 2026 OpenResume. All rights reserved.<br/>
                                            <a href="https://openresume.pro/privacy" style="color: #6b7280; text-decoration: none;">Privacy Policy</a> • <a href="https://openresume.pro/terms" style="color: #6b7280; text-decoration: none;">Terms of Service</a>
                                        </p>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                </table>
            </body>
            </html>
            """

            params: resend.Emails.SendParams = {
                "from": "OpenResume <resume@vichu.xyz>",
                "to": [email],
                "subject": "Verify your email - OpenResume",
                "html": html_content,
            }

            response = resend.Emails.send(params)
            return response

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Email sending failed: {str(e)}"
            )

    async def _send_sms_via_email(self, email: str, firstname: str, otpCode: str, subject: str):
        try:
            html_content = f"""
            <!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
            <html xmlns="http://www.w3.org/1999/xhtml">
            <body style="margin: 0; padding: 0; background-color: #f8f9fa; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
                <table width="100%" border="0" cellspacing="0" cellpadding="0" style="background-color: #f8f9fa; padding: 40px 20px;">
                    <tr>
                        <td align="center">
                            <table width="100%" border="0" cellspacing="0" cellpadding="0" style="max-width: 520px; background-color: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.03);">
                                <tr>
                                    <td style="padding: 40px;">
                                        <!-- Logo (Text only) -->
                                        <div style="font-weight: 700; font-size: 18px; color: #111827; letter-spacing: -0.5px; margin-bottom: 32px;">
                                            OpenResume
                                        </div>

                                        <!-- Content -->
                                        <h1 style="font-size: 24px; font-weight: 700; color: #111827; letter-spacing: -0.5px; margin: 0 0 16px 0;">{subject}</h1>
                                        <p style="font-size: 15px; line-height: 1.6; color: #4b5563; margin-bottom: 24px;">
                                            Hi {firstname},<br/><br/>
                                            To complete your action, please use the following verification code:
                                        </p>

                                        <!-- OTP Code Box (B&W) -->
                                        <table border="0" cellspacing="0" cellpadding="0" style="margin-bottom: 32px;">
                                            <tr>
                                                <td style="padding: 16px 32px; background-color: #f3f4f6; border: 1px solid #e5e7eb; border-radius: 12px; font-size: 32px; font-weight: 700; color: #111827; letter-spacing: 8px;">
                                                    {otpCode}
                                                </td>
                                            </tr>
                                        </table>

                                        <p style="font-size: 13px; color: #9ca3af; line-height: 1.5; margin: 0;">
                                            Expires in 10 minutes. If you didn't request this, you can safely ignore this email.
                                        </p>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 0 40px 40px 40px; border-top: 1px solid #f3f4f6; padding-top: 24px;">
                                        <p style="font-size: 12px; color: #9ca3af; margin: 0;">
                                            &copy; 2026 OpenResume. All rights reserved.<br/>
                                            <a href="https://openresume.pro/privacy" style="color: #6b7280; text-decoration: none;">Privacy Policy</a> • <a href="https://openresume.pro/terms" style="color: #6b7280; text-decoration: none;">Terms of Service</a>
                                        </p>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                </table>
            </body>
            </html>
            """

            params: resend.Emails.SendParams = {
                "from": "OpenResume <resume@vichu.xyz>",
                "to": [email],
                "subject": subject,
                "html": html_content,
            }

            response = resend.Emails.send(params)
            return response

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Email sending failed: {str(e)}"
            )

def get_communication_service(
        db: Session = Depends(get_db),
        user_service: UserService = Depends(get_user_service)) -> CommunicationService:
    return CommunicationService(db, user_service)
