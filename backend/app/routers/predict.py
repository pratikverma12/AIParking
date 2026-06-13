from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from typing import Optional

from app.database import get_db
from app.models import ParkingLocation, ParkingAnalysis, UsageHistory
from app.schemas import PredictionRequest, PredictionResponse

router = APIRouter()


@router.get("/predict", response_model=PredictionResponse)
async def get_prediction(
    location_id: int,
    date: Optional[str] = None,
    time: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get parking availability prediction for a location"""
    location = db.query(ParkingLocation).filter(ParkingLocation.id == location_id).first()
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    if date and time:
        target_datetime = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
    else:
        target_datetime = datetime.now()
    
    historical_data = db.query(UsageHistory).filter(
        UsageHistory.location_id == location_id,
        UsageHistory.day_of_week == target_datetime.weekday(),
        UsageHistory.hour == target_datetime.hour
    ).all()
    
    if historical_data:
        avg_occupancy = sum(h.occupancy_rate for h in historical_data) / len(historical_data)
    else:
        avg_occupancy = 0.5
    
    base_available = location.total_spaces * (1 - avg_occupancy)
    predicted_available = max(0, int(base_available + random.uniform(-5, 5)))
    predicted_available = min(predicted_available, location.total_spaces)
    
    occupancy_rate = 1 - (predicted_available / location.total_spaces)
    confidence = 0.75 + random.uniform(-0.1, 0.1)
    
    return PredictionResponse(
        location_id=location_id,
        predicted_available=predicted_available,
        occupancy_rate=round(occupancy_rate, 2),
        confidence=round(confidence, 2),
        timestamp=target_datetime
    )


@router.post("/predict", response_model=PredictionResponse)
async def create_prediction(request: PredictionRequest, db: Session = Depends(get_db)):
    """Create a parking availability prediction"""
    location = db.query(ParkingLocation).filter(ParkingLocation.id == request.location_id).first()
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    target_datetime = datetime.strptime(f"{request.date} {request.time}", "%Y-%m-%d %H:%M")
    
    historical_data = db.query(UsageHistory).filter(
        UsageHistory.location_id == request.location_id,
        UsageHistory.day_of_week == target_datetime.weekday(),
        UsageHistory.hour == target_datetime.hour
    ).all()
    
    if historical_data:
        avg_occupancy = sum(h.occupancy_rate for h in historical_data) / len(historical_data)
    else:
        avg_occupancy = 0.5
    
    base_available = location.total_spaces * (1 - avg_occupancy)
    predicted_available = max(0, int(base_available + random.uniform(-5, 5)))
    predicted_available = min(predicted_available, location.total_spaces)
    
    occupancy_rate = 1 - (predicted_available / location.total_spaces)
    confidence = 0.75 + random.uniform(-0.1, 0.1)
    
    return PredictionResponse(
        location_id=request.location_id,
        predicted_available=predicted_available,
        occupancy_rate=round(occupancy_rate, 2),
        confidence=round(confidence, 2),
        timestamp=target_datetime
    )


@router.get("/predictions/{location_id}/hourly")
async def get_hourly_predictions(location_id: int, date: str, db: Session = Depends(get_db)):
    """Get hourly predictions for a specific date"""
    location = db.query(ParkingLocation).filter(ParkingLocation.id == location_id).first()
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    target_date = datetime.strptime(date, "%Y-%m-%d")
    
    predictions = []
    for hour in range(24):
        target_datetime = target_date.replace(hour=hour)
        
        day_of_week = target_datetime.weekday()
        historical_data = db.query(UsageHistory).filter(
            UsageHistory.location_id == location_id,
            UsageHistory.day_of_week == day_of_week,
            UsageHistory.hour == hour
        ).all()
        
        if historical_data:
            avg_occupancy = sum(h.occupancy_rate for h in historical_data) / len(historical_data)
        else:
            avg_occupancy = 0.5
        
        base_available = location.total_spaces * (1 - avg_occupancy)
        predicted_available = max(0, int(base_available + random.uniform(-5, 5)))
        predicted_available = min(predicted_available, location.total_spaces)
        
        predictions.append({
            "hour": hour,
            "predicted_available": predicted_available,
            "occupancy_rate": round(1 - (predicted_available / location.total_spaces), 2)
        })
    
    return {
        "location_id": location_id,
        "date": date,
        "predictions": predictions
    }