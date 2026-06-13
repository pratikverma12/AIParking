from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class LocationBase(BaseModel):
    name: str
    address: Optional[str] = None
    latitude: float
    longitude: float
    total_spaces: int = 50


class LocationCreate(LocationBase):
    pass


class LocationResponse(LocationBase):
    id: int
    created_at: datetime
    available_spaces: Optional[int] = None
    status: Optional[str] = None
    
    class Config:
        from_attributes = True


class LocationDetail(LocationResponse):
    analyses: List['AnalysisResponse'] = []
    
    class Config:
        from_attributes = True


class AnalysisResponse(BaseModel):
    id: int
    location_id: int
    status: str
    available_spaces: int
    total_detected: int
    confidence: float
    analyzed_at: datetime
    
    class Config:
        from_attributes = True


class PredictionRequest(BaseModel):
    location_id: int
    date: str  # YYYY-MM-DD
    time: str  # HH:MM


class PredictionResponse(BaseModel):
    location_id: int
    predicted_available: int
    occupancy_rate: float
    confidence: float
    timestamp: datetime


class UploadResponse(BaseModel):
    message: str
    analysis_id: int
    status: str
    available_spaces: int
    confidence: float


# Update forward refs
LocationDetail.model_rebuild()