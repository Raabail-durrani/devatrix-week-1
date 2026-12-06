from pydantic import BaseModel, Field
from typing import Optional,List


class BusinessInquiry(BaseModel):
    service: Optional[str] = None
    project_type: Optional[str] = None
    budget: Optional[float] = None
    currency: Optional[str] = None
    deadline: Optional[str] = None
    summary: str
    missing_fields: List[str] = Field(default_factory=list)
    needs_review: bool = False