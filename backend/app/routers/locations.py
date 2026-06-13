from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import shutil
from pathlib import Path

from app.database import get_db
from app.models import ParkingLocation, ParkingAnalysis
from app.schemas import LocationCreate, LocationResponse, LocationDetail, UploadResponse
from app.config import UPLOAD_DIR
from app.ml.detector import analyze_parking_video

router = APIRouter()


@router.get("/locations", response_model=List[LocationResponse])
async def get_locations(db: Session = Depends(get_db)):
    """Get all parking locations"""
    locations = db.query(ParkingLocation).all()
    
    result = []
    for loc in locations:
        latest_analysis = db.query(ParkingAnalysis).filter(
            ParkingAnalysis.location_id == loc.id
        ).order_by(ParkingAnalysis.analyzed_at.desc()).first()
        
        loc_response = LocationResponse(
            id=loc.id,
            name=loc.name,
            address=loc.address,
            latitude=loc.latitude,
            longitude=loc.longitude,
            total_spaces=loc.total_spaces,
            created_at=loc.created_at,
            available_spaces=latest_analysis.available_spaces if latest_analysis else loc.total_spaces,
            status=latest_analysis.status if latest_analysis else "unknown"
        )
        result.append(loc_response)
    
    return result


@router.get("/locations/{location_id}", response_model=LocationDetail)
async def get_location(location_id: int, db: Session = Depends(get_db)):
    """Get a specific parking location with its analyses"""
    location = db.query(ParkingLocation).filter(ParkingLocation.id == location_id).first()
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    analyses = db.query(ParkingAnalysis).filter(
        ParkingAnalysis.location_id == location_id
    ).order_by(ParkingAnalysis.analyzed_at.desc()).limit(10).all()
    
    return LocationDetail(
        id=location.id,
        name=location.name,
        address=location.address,
        latitude=location.latitude,
        longitude=location.longitude,
        total_spaces=location.total_spaces,
        created_at=location.created_at,
        analyses=analyses
    )


@router.post("/locations", response_model=LocationResponse)
async def create_location(location: LocationCreate, db: Session = Depends(get_db)):
    """Create a new parking location"""
    db_location = ParkingLocation(
        name=location.name,
        address=location.address,
        latitude=location.latitude,
        longitude=location.longitude,
        total_spaces=location.total_spaces
    )
    db.add(db_location)
    db.commit()
    db.refresh(db_location)
    
    return LocationResponse(
        id=db_location.id,
        name=db_location.name,
        address=db_location.address,
        latitude=db_location.latitude,
        longitude=db_location.longitude,
        total_spaces=db_location.total_spaces,
        created_at=db_location.created_at,
        available_spaces=db_location.total_spaces,
        status="empty"
    )


@router.post("/locations/{location_id}/upload", response_model=UploadResponse)
async def upload_video(location_id: int, video: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a video for parking space analysis"""
    location = db.query(ParkingLocation).filter(ParkingLocation.id == location_id).first()
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    video_path = UPLOAD_DIR / f"{location_id}_{video.filename}"
    with video_path.open("wb") as buffer:
        shutil.copyfileobj(video.file, buffer)
    
    analysis_result = analyze_parking_video(str(video_path), location.total_spaces)
    
    analysis = ParkingAnalysis(
        location_id=location_id,
        video_path=str(video_path),
        status=analysis_result["status"],
        available_spaces=analysis_result["available_spaces"],
        total_detected=analysis_result["total_detected"],
        confidence=analysis_result["confidence"]
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    
    return UploadResponse(
        message="Video analyzed successfully",
        analysis_id=analysis.id,
        status=analysis.status,
        available_spaces=analysis.available_spaces,
        confidence=analysis.confidence
    )


@router.get("/analysis/{location_id}")
async def get_location_analysis(location_id: int, db: Session = Depends(get_db)):
    """Get analysis results for a location"""
    analyses = db.query(ParkingAnalysis).filter(
        ParkingAnalysis.location_id == location_id
    ).order_by(ParkingAnalysis.analyzed_at.desc()).all()
    
    if not analyses:
        raise HTTPException(status_code=404, detail="No analyses found for this location")
    
    return {
        "location_id": location_id,
        "analyses": [
            {
                "id": a.id,
                "status": a.status,
                "available_spaces": a.available_spaces,
                "total_detected": a.total_detected,
                "confidence": a.confidence,
                "analyzed_at": a.analyzed_at
            }
            for a in analyses
        ]
    }