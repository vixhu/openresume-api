from pydantic import BaseModel

class ProfileCreate(BaseModel):
    phone: int
    github_url: str
    linkedin_url: str
    twitter_url: str
    behance_url: str

class ProfileResponse(BaseModel):
    phone: int
    github_url: str
    linkedin_url: str
    twitter_url: str
    behance_url: str
