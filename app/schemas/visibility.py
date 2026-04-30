from pydantic import BaseModel


class ToggleVisibilityRequest(BaseModel):
    section: str
    itemId: int
    isPublic: bool


class ToggleVisibilityResponse(BaseModel):
    section: str
    itemId: int
    isPublic: bool
