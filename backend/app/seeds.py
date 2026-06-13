import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine, Base
from app.models import ParkingLocation, UsageHistory

SAMPLE_LOCATIONS = [
    {"name": "Downtown Parking Plaza", "address": "123 Main Street, Downtown", "latitude": 40.7128, "longitude": -74.0060, "total_spaces": 100},
    {"name": "City Mall Parking", "address": "456 Shopping Avenue", "latitude": 40.7580, "longitude": -73.9855, "total_spaces": 250},
    {"name": "Stadium Parking Lot", "address": "789 Sports Boulevard", "latitude": 40.8296, "longitude": -73.9262, "total_spaces": 500},
    {"name": "Hospital Parking Garage", "address": "321 Medical Center Drive", "latitude": 40.7614, "longitude": -73.9776, "total_spaces": 150},
    {"name": "Train Station Parking", "address": "555 Transit Way", "latitude": 40.7527, "longitude": -73.9772, "total_spaces": 80},
    {"name": "Beach Parking Area", "address": "999 Ocean Drive", "latitude": 40.5731, "longitude": -73.9712, "total_spaces": 200},
    {"name": "University Parking Deck", "address": "777 College Road", "latitude": 40.8075, "longitude": -73.9626, "total_spaces": 300},
    {"name": "Airport Long-term Parking", "address": "111 Terminal Access", "latitude": 40.6413, "longitude": -73.7781, "total_spaces": 1000},
    {"name": "Business Park Parking", "address": "222 Corporate Boulevard", "latitude": 40.6892, "longitude": -74.0445, "total_spaces": 180},
    {"name": "Market Square Parking", "address": "888 Market Street", "latitude": 40.7484, "longitude": -73.9857, "total_spaces": 75}
]


def generate_usage_history(db: Session, location_id: int, total_spaces: int):
    """Generate 30 days of historical usage data"""
    start_date = datetime.now() - timedelta(days=30)
    
    for day_offset in range(30):
        current_date = start_date + timedelta(days=day_offset)
        day_of_week = current_date.weekday()
        
        is_weekend = day_of_week >= 5
        
        for hour in range(24):
            if is_weekend:
                base_occupancy = 0.4 if 10 <= hour <= 18 else 0.25
                if 12 <= hour <= 14:
                    base_occupancy += 0.15
            else:
                if 7 <= hour <= 9:
                    base_occupancy = 0.85
                elif 17 <= hour <= 19:
                    base_occupancy = 0.80
                elif 10 <= hour <= 16:
                    base_occupancy = 0.65
                else:
                    base_occupancy = 0.20
            
            noise = random.uniform(-0.1, 0.1)
            occupancy_rate = min(1.0, max(0.1, base_occupancy + noise))
            
            available = int(total_spaces * (1 - occupancy_rate))
            
            history = UsageHistory(
                location_id=location_id,
                date_time=current_date.replace(hour=hour, minute=0),
                day_of_week=day_of_week,
                hour=hour,
                available_spaces=available,
                occupancy_rate=round(occupancy_rate, 2)
            )
            db.add(history)


def seed_database():
    """Seed the database with initial data"""
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        existing_locations = db.query(ParkingLocation).count()
        if existing_locations > 0:
            print(f"Database already has {existing_locations} locations. Skipping seed.")
            return
        
        print("Seeding parking locations...")
        for loc_data in SAMPLE_LOCATIONS:
            location = ParkingLocation(**loc_data)
            db.add(location)
        
        db.commit()
        
        print("Generating usage history...")
        locations = db.query(ParkingLocation).all()
        for location in locations:
            generate_usage_history(db, location.id, location.total_spaces)
        
        db.commit()
        print(f"Database seeded with {len(locations)} locations and historical data.")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()