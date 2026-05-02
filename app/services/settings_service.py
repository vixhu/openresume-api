from fastapi import HTTPException, Depends, UploadFile
from sqlalchemy.orm import Session
import os
import uuid

from app.models.users import User
from app.database import get_db

from app.services.password_service import PasswordService, get_password_service
from app.services.token_service import TokenService, get_token_service
from app.services.user_service import UserService, get_user_service
from app.services.validation_service import ValidationService, get_validation_service
import cloudinary
import cloudinary.uploader
from app.config import settings

# 🔹 Cloudinary config
cloudinary.config(
    cloud_name=settings.cloudinary_cloud_name,
    api_key=settings.cloudinary_api_key,
    api_secret=settings.cloudinary_api_secret
)


# 🔹 Local storage config
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads", "profile_images")
ALLOWED_TYPES = ["image/jpeg", "image/jpg", "image/png", "image/webp"]
MAX_SIZE = 3 * 1024 * 1024  # 3MB

os.makedirs(UPLOAD_DIR, exist_ok=True)


class SettingsService:
    def __init__(self, db,
                 user_service: UserService,
                 validation_service: ValidationService,
                 token_service: TokenService,
                 password_service: PasswordService):
        self.db = db
        self.user_service = user_service
        self.validation_service = validation_service
        self.token_service = token_service
        self.password_service = password_service


    def get_settings(self, token: str):
        user = self.user_service.get_user_from_token(token)

        # fallback logic if no image set
        if not user.profile_image_url:
            gender_map = {"M": "male", "F": "female"}
            gender = gender_map.get(user.gender, "male")
            user.profile_image_url = f"https://api.dicebear.com/7.x/adventurer/svg?seed={user.email}&gender={gender}"
            user.avatar_type = "dicebear"
            self.db.commit()

        return {
            "username": user.username,
            "email": user.email,
            "firstname": user.firstname,
            "lastname": user.lastname,
            "profile_image_url": user.profile_image_url,
            "avatar_type": user.avatar_type
        }

    def update_username(self, username: str, token):
        user = self.user_service.get_user_from_token(token)
        self.validation_service.check_username_validity(username)

        if username != user.username:
            existing_user = self.db.query(User).filter(User.username == username).first()
            if existing_user:
                raise HTTPException(status_code=400, detail="Username already exists")

        user.username = username
        self.db.commit()
        return {
            "message": "Username updated successfully"
        }

    def update_password(self, password: str, token):
        user = self.user_service.get_user_from_token(token)
        validation_result = self.validation_service.check_password_validity(password)

        if not validation_result["is_valid"]:
            raise HTTPException(status_code=400, detail=validation_result["errors"][0])

        hash_password = self.password_service.hash_password(password)
        user.password = hash_password
        self.db.commit()

        return {
            "message": "Password updated successfully"
        }

    def update_email(self, email: str, token):
        user = self.user_service.get_user_from_token(token)
        self.validation_service.check_email_validity(email)

        if email != user.email:
            existing_user = self.db.query(User).filter(User.email == email).first()
            if existing_user:
                raise HTTPException(status_code=400, detail="Email already exists")

        user.email = email
        self.db.commit()

        return {
            "message": "Email updated successfully"
        }

    def update_firstname(self, firstname: str, token):
        user = self.user_service.get_user_from_token(token)
        self.validation_service.check_firstname_validity(firstname)

        user.firstname = firstname
        self.db.commit()

        return {
            "message": "Firstname updated successfully"
        }

    def update_lastname(self, lastname: str, token):
        user = self.user_service.get_user_from_token(token)
        self.validation_service.check_lastname_validity(lastname)

        user.lastname = lastname
        self.db.commit()

        return {
            "message": "Lastname updated successfully"
        }


    def upload_profile_image(self, file: UploadFile, token: str):
        user = self.user_service.get_user_from_token(token)

        # validate file type
        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(status_code=400, detail="Invalid file format. Only JPG, PNG, JPEG, and WEBP are allowed.")

        content = file.file.read()

        # validate size
        if len(content) > MAX_SIZE:
            raise HTTPException(status_code=400, detail="File too large. Maximum size allowed is 3MB.")

        file.file.seek(0)

        try:
            # upload to cloudinary
            upload_result = cloudinary.uploader.upload(
                file.file,
                folder="profile_images",
                upload_preset="openresume_profiles"
            )
            url = upload_result.get("secure_url")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Cloudinary upload failed: {str(e)}")

        user.profile_image_url = url
        user.avatar_type = "uploaded"

        self.db.commit()

        return {
            "message": "Profile image uploaded",
            "url": url
        }

    def set_avatar(self, seed: str, token: str):
        user = self.user_service.get_user_from_token(token)

        gender_map = {"M": "male", "F": "female"}
        gender = gender_map.get(user.gender, "male")
        url = f"https://api.dicebear.com/7.x/adventurer/svg?seed={seed}&gender={gender}"

        user.profile_image_url = url
        user.avatar_type = "dicebear"

        self.db.commit()

        return {
            "message": "Avatar updated",
            "url": url
        }

    def get_profile_image(self, token: str):
        user = self.user_service.get_user_from_token(token)

        if not user.profile_image_url:
            gender_map = {"M": "male", "F": "female"}
            gender = gender_map.get(user.gender, "male")
            url = f"https://api.dicebear.com/7.x/adventurer/svg?seed={user.email}&gender={gender}"
            user.profile_image_url = url
            user.avatar_type = "dicebear"
            self.db.commit()

        return {
            "url": user.profile_image_url,
            "type": getattr(user, "avatar_type", "dicebear")
        }

    def delete_profile_image(self, token: str):
        user = self.user_service.get_user_from_token(token)

        # fallback avatar
        gender_map = {"M": "male", "F": "female"}
        gender = gender_map.get(user.gender, "male")
        url = f"https://api.dicebear.com/7.x/adventurer/svg?seed={user.email}&gender={gender}"

        user.profile_image_url = url
        user.avatar_type = "dicebear"

        self.db.commit()

        return {
            "message": "Profile image removed",
            "url": url
        }


# ---------------- DEPENDENCY ---------------- #

def get_settings_service(
    db: Session = Depends(get_db),
    user_service: UserService = Depends(get_user_service),
    validation_service: ValidationService = Depends(get_validation_service),
    token_service: TokenService = Depends(get_token_service),
    password_service: PasswordService = Depends(get_password_service)
) -> SettingsService:
    return SettingsService(db, user_service, validation_service, token_service, password_service)