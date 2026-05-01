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


# 🔹 Local storage config
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads", "profile_images")
ALLOWED_TYPES = ["image/jpeg", "image/jpg", "image/png", "image/x-png", "image/webp"]
MAX_SIZE = 2 * 1024 * 1024  # 2MB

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
            raise HTTPException(status_code=400, detail="Invalid file type")

        content = file.file.read()

        # validate size
        if len(content) > MAX_SIZE:
            raise HTTPException(status_code=400, detail="File too large")

        file.file.seek(0)

        # delete old image if uploaded
        if user.profile_image_url and getattr(user, "avatar_type", None) == "uploaded":
            old_filename = user.profile_image_url.split("/")[-1]
            old_path = os.path.join(UPLOAD_DIR, old_filename)
            if os.path.exists(old_path):
                os.remove(old_path)

        # save new file
        ext = file.filename.split(".")[-1]
        filename = f"{uuid.uuid4()}.{ext}"
        path = os.path.join(UPLOAD_DIR, filename)

        with open(path, "wb") as buffer:
            buffer.write(content)

        url = f"/uploads/profile_images/{filename}"

        user.profile_image_url = url
        user.avatar_type = "uploaded"

        self.db.commit()

        return {
            "message": "Profile image uploaded",
            "url": url
        }

    def set_avatar(self, seed: str, token: str):
        user = self.user_service.get_user_from_token(token)

        # delete old uploaded image
        if user.profile_image_url and getattr(user, "avatar_type", None) == "uploaded":
            old_filename = user.profile_image_url.split("/")[-1]
            old_path = os.path.join(UPLOAD_DIR, old_filename)
            if os.path.exists(old_path):
                os.remove(old_path)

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

        if user.profile_image_url and getattr(user, "avatar_type", None) == "uploaded":
            old_filename = user.profile_image_url.split("/")[-1]
            old_path = os.path.join(UPLOAD_DIR, old_filename)
            if os.path.exists(old_path):
                os.remove(old_path)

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