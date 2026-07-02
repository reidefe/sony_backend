from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CertificateOut(BaseModel):
    id: int
    course_id: int
    certificate_number: str
    issued_at: datetime
    file_url: Optional[str]

    class Config:
        from_attributes = True
