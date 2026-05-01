from pydantic import BaseModel

class UpdateTemplateRequest(BaseModel):
    templateId: int
