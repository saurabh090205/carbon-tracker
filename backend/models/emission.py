from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class EmissionBase(BaseModel):
    category: str
    value: float
    unit: str
    sub_type: Optional[str] = None
    date: datetime = Field(default_factory=datetime.utcnow)
    description: Optional[str] = None

class EmissionCreate(EmissionBase):
    co2e: Optional[float] = None

class EmissionResponse(EmissionBase):
    id: str
    user_id: str
    co2e: float

class EmissionInDB(EmissionBase):
    id: Optional[str] = Field(alias="_id")
    user_id: str
    co2e: float

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
