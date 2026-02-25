from collections import defaultdict
from datetime import datetime, timedelta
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

MSG91_API_URL = settings.msg91_api_url
AUTH_KEY = settings.auth_key
TEMPLATE_NAME = "pooja_successful"
NAMESPACE = settings.namespace

MSG91_API_URL_SMS = settings.msg91_api_url_sms
TEMPLATE_ID = settings.template_id
TEMPLATE_NAME_EMAIL = settings.template_name_email
EMAIL_TEMPLATE_NAME = "online_booking_receipt"

MOBILE_NUMBER = settings.mobile_number
ALERT_TYPE_CREATE = "create"
TEMPLATE_NAME_CREATE = "ticket_alert_create"
TEMPLATE_NAME_UPDATE = "ticket_alert_update"
ALERT_TYPE_UPDATE = "update"

SHORT_URL = "0"
SHORT_URL_EXPIRY = "60"
REAL_TIME_RESPONSE = "1"

FROM_EMAIL = "no-reply@mail.mannarasala.org"
DOMAIN = "mail.mannarasala.org"

TEMPLATE_SEND_PRASADAM_NOTIFICATION = "prasadam_delivery_notification"
TEMPLATE_PRE_POOJA_REMINDER = "pooja_pre_reminder"
TEMPLATE_POST_POOJA_REMINDER = "pooja_post_notification"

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


    def _send_sms_via_email(self,email,user_name,otp_code):
        conn = http.client.HTTPSConnection("control.msg91.com")

        payload = {
              "recipients": [
                {
                  "to": [
                    {
                      "email": f"{email}",
                      "name": f"{user_name}"
                    }
                  ],
                  "variables": {
                    "var1": f"{user_name}",
                    "var2": f"{otp_code}"
                  }
                }
              ],
              "from": {
                "email": "no-reply@mail.mannarasala.org"
              },
              "domain": "mail.mannarasala.org",
              "template_id": "register_otp_2"
            }

        headers = {
            'accept': "application/json",
            'authkey': f"{AUTH_KEY}",
            'content-type': "application/JSON"
        }
        json_payload = json.dumps(payload).encode("utf-8")  # convert dict -> JSON string -> bytes

        conn.request("POST", "/api/v5/email/send", json_payload, headers)

        res = conn.getresponse()
        data = res.read()

        print(data.decode("utf-8"))


    def _send_whatsapp(self,existing_transaction,pdf_url, user):
        tran_date = existing_transaction.tran_date + timedelta(hours=5, minutes=30)
        tran_date_ist = tran_date.strftime(DATE_TIME_FORMAT)
        payload = {
            "integrated_number": "918590889231",  
            "content_type": "template",
            "payload": {
                "messaging_product": "whatsapp",
                "type": "template",
                "template": {
                    "name": TEMPLATE_NAME,
                    "language": {
                        "code": "en",
                        "policy": "deterministic"
                    },
                    "namespace": NAMESPACE,
                    "to_and_components": [
                        {
                            "to": [
                               f'91{user.mobile_number}'
                            ],
                            "components": {
                                "header_1": {
                                    "type": "document",
                                    "value": pdf_url ,
                                    "filename": f'{existing_transaction.receipt_number}.pdf'
                                },
                                "body_1": {
                                    "type": "text",
                                    "value": user.first_name
                                },
                                "body_2": {
                                    "type": "text",
                                    "value": f"{tran_date_ist} IST"
                                },
                            }
                        }
                    ]
                }
            }
        }

        headers = {
        "Content-Type": "application/json",
        "authkey": AUTH_KEY
        }

        try:
            response = requests.post(MSG91_API_URL, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise HTTPException(status_code=500, detail=str(e))
     

def get_communication_service(
        db: Session = Depends(get_db),
        user_service: UserService = Depends(get_user_service)) -> CommunicationService:
    return CommunicationService(db, user_service)