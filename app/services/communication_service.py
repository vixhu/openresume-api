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
import json
import http.client
from app.config import settings
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

SHORT_URL = "0"
SHORT_URL_EXPIRY = "60"
REAL_TIME_RESPONSE = "1"
resend.api_key = settings.resend_api_key

#date and time formatting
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

    async def send_verification_email(self,email: str,firstname: str,token: str):
        try:
            verify_link = f"https://beta.openresume.pro/verify-email?token={token}"

            html_content = """<!DOCTYPE html>
    <html>
    <body style="font-family:Arial, sans-serif; background:#f9fafb; padding:40px;">

    <div style="max-width:420px; margin:auto; background:#ffffff; padding:30px; border-radius:12px; text-align:center;">

        <h1 style="font-size:22px; color:#111827;">OpenResume</h1>

        <p style="font-size:16px; margin-top:10px;">Verify your email</p>

        <p style="font-size:14px; color:#6b7280;">
        Hi {firstname}, click the button below to activate your account.
        </p>

        <a href="{verify_link}" 
        style="
            display:inline-block;
            margin-top:20px;
            padding:12px 24px;
            background:#111827;
            color:#ffffff;
            text-decoration:none;
            border-radius:8px;
            font-size:14px;
            font-weight:500;
        ">
        Verify Email
        </a>

        <p style="font-size:12px; color:#9ca3af; margin-top:20px;">
        This link expires in 1 hour.
        </p>

        <p style="font-size:12px; color:#9ca3af;">
        If you didn’t create this account, you can ignore this email.
        </p>

    </div>

    </body>
    </html>
    """

            # inject dynamic values
            html_content = html_content.format(
                firstname=firstname,
                verify_link=verify_link
            )

            params: resend.Emails.SendParams = {
                "from": "OpenResume <resume@vichu.xyz>",
                "to": [email],
                "subject": "Verify your email",
                "html": html_content,
            }

            response = resend.Emails.send(params)
            print("RESEND RESPONSE:", response)

            return response

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Email sending failed: {str(e)}"
            )
    
    async def _send_sms_via_email(self, email: str, firstname: str, otpCode: str, subject: str):
        try:

            html_content = """<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
    <html dir="ltr" lang="en">
    <head>
        <meta content="width=device-width" name="viewport" />
        <meta content="text/html; charset=UTF-8" http-equiv="Content-Type" />
        <meta name="x-apple-disable-message-reformatting" />
        <meta content="IE=edge" http-equiv="X-UA-Compatible" />
        <meta name="x-apple-disable-message-reformatting" />
        <meta content="telephone=no,address=no,email=no,date=no,url=no" name="format-detection" />
    </head>
    <body>
        <!--$--><!--html--><!--head-->
        <div style="display:none;overflow:hidden;line-height:1px;opacity:0;max-height:0;max-width:0" data-skip-in-text="true">
        Verify your email to get started
        <div>
            ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿ ‌​‍‎‏﻿
        </div>
        </div>
        <!--body-->
        <table border="0" width="100%" cellpadding="0" cellspacing="0" role="presentation" align="center">
        <tbody>
            <tr>
            <td>
                <table align="center" width="100%" border="0" cellpadding="0" cellspacing="0" role="presentation">
                <tbody>
                    <tr>
                    <td>
                        <table width="100%" border="0" cellpadding="0" cellspacing="0" role="presentation" style="width:100%">
                        <tbody>
                            <tr>
                            <td>
                                <table width="100%" border="0" cellpadding="0" cellspacing="0" role="presentation" style="margin:0;padding:0">
                                <tbody>
                                    <tr>
                                    <td>
                                        <tr style="margin:0;padding:0">
                                        <td align="center" data-id="__react-email-column" style="margin:0;padding:40px 20px">
                                            <table width="420px" border="0" cellpadding="0" cellspacing="0" role="presentation" style="margin:0;padding:40px 30px;background:#ffffff;border-radius:12px">
                                            <tbody>
                                                <tr>
                                                <td>
                                                    <tr style="margin:0;padding:0">
                                                    <td align="center" data-id="__react-email-column" style="margin:0;padding:0;padding-bottom:20px">
                                                        <h1 style="margin:0;padding:0;font-size:22px;font-weight:600;color:#111827">
                                                        <span>OpenResume</span>
                                                        </h1>
                                                    </td>
                                                    </tr>
                                                    <tr style="margin:0;padding:0">
                                                    <td align="center" data-id="__react-email-column" style="margin:0;padding:0;text-align:center">
                                                        <p style="margin:0 0 10px;padding:0;font-size:16px;color:#111827">
                                                        <span>Verify your email</span>
                                                        </p>
                                                        <p style="margin:0 0 25px;padding:0;font-size:14px;color:#6b7280">
                                                        <span>Hi {firstname}, enter the code below to continue.</span>
                                                        </p>
                                                    </td>
                                                    </tr>
                                                    <tr style="margin:0;padding:0">
                                                    <td align="center" data-id="__react-email-column" style="margin:0;padding:0;padding-bottom:25px">
                                                        <div style="margin:0;padding:14px 28px;display:inline-block;font-size:26px;letter-spacing:6px;font-weight:600;color:#111827;background:#f3f4f6;border-radius:8px">
                                                        <p style="margin:0;padding:0">
                                                            <span>{otpCode}</span>
                                                        </p>
                                                        </div>
                                                    </td>
                                                    </tr>
                                                    <tr style="margin:0;padding:0">
                                                    <td align="center" data-id="__react-email-column" style="margin:0;padding:0;text-align:center">
                                                        <p style="margin:0;padding:0;font-size:12px;color:#9ca3af">
                                                        <span>Expires in 10 minutes.</span>
                                                        </p>
                                                        <p style="margin:6px 0 0;padding:0;font-size:12px;color:#9ca3af">
                                                        <span>If you didn’t request or initiate this action, you can safely ignore this message.</span>
                                                        </p>
                                                    </td>
                                                    </tr>
                                                </td>
                                                </tr>
                                            </tbody>
                                            </table>
                                        </td>
                                        </tr>
                                    </td>
                                    </tr>
                                </tbody>
                                </table>
                                <p style="margin:0;padding:0"><br /></p>
                            </td>
                            </tr>
                        </tbody>
                        </table>
                    </td>
                    </tr>
                </tbody>
                </table>
            </td>
            </tr>
        </tbody>
        </table>
        <!--/$-->
    </body>
    </html>"""

            # Inject values directly into the HTML
            html_content = html_content.format(firstname=firstname, otpCode=otpCode)

            params: resend.Emails.SendParams = {
                "from": "OpenResume <resume@vichu.xyz>",
                "to": [email],
                "subject": subject,
                "html": html_content,
            }

            response = resend.Emails.send(params)
            print("RESEND RESPONSE:", response)

            return response

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Email sending failed: {str(e)}"
            )




    # def _send_whatsapp(self,existing_transaction,pdf_url, user):
    #     tran_date = existing_transaction.tran_date + timedelta(hours=5, minutes=30)
    #     tran_date_ist = tran_date.strftime(DATE_TIME_FORMAT)
    #     payload = {
    #         "integrated_number": "918590889231",  
    #         "content_type": "template",
    #         "payload": {
    #             "messaging_product": "whatsapp",
    #             "type": "template",
    #             "template": {
    #                 "name": TEMPLATE_NAME,
    #                 "language": {
    #                     "code": "en",
    #                     "policy": "deterministic"
    #                 },
    #                 "namespace": NAMESPACE,
    #                 "to_and_components": [
    #                     {
    #                         "to": [
    #                            f'91{user.mobile_number}'
    #                         ],
    #                         "components": {
    #                             "header_1": {
    #                                 "type": "document",
    #                                 "value": pdf_url ,
    #                                 "filename": f'{existing_transaction.receipt_number}.pdf'
    #                             },
    #                             "body_1": {
    #                                 "type": "text",
    #                                 "value": user.first_name
    #                             },
    #                             "body_2": {
    #                                 "type": "text",
    #                                 "value": f"{tran_date_ist} IST"
    #                             },
    #                         }
    #                     }
    #                 ]
    #             }
    #         }
    #     }

    #     headers = {
    #     "Content-Type": "application/json",
    #     "authkey": AUTH_KEY
    #     }

    #     try:
    #         response = requests.post(MSG91_API_URL, json=payload, headers=headers)
    #         response.raise_for_status()
    #         return response.json()
    #     except requests.exceptions.RequestException as e:
    #         raise HTTPException(status_code=500, detail=str(e))
     

def get_communication_service(
        db: Session = Depends(get_db),
        user_service: UserService = Depends(get_user_service)) -> CommunicationService:
    return CommunicationService(db, user_service)
