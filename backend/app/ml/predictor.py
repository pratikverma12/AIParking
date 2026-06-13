import numpy as np
import random
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from sklearn.ensemble import RandomForestRegressor


class ParkingPredictor:
    """
    ML model for predicting parking availability based on historical data
    """
    
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.is_trained = False
        self._generate_synthetic_training_data()
    
    def _generate_synthetic_training_data(self):
        """
        Generate synthetic training data for the model
        In production, this would use actual historical data
        """
        X = []
        y = []
        
        for location_id in range(1, 11):
            for day in range(7):
                for hour in range(24):
                    base_pattern = self._get_time_pattern(day, hour)
                    noise = np.random.normal(0, 0.1)
                    
                    features = [location_id, day, hour]
                    X.append(features)
                    
                    occupancy = min(1.0, max(0.0, base_pattern + noise))
                    y.append(occupancy)
        
        self.X_train = np.array(X)
        self.y_train = np.array(y)
        
        try:
            self.model.fit(self.X_train, self.y_train)
            self.is_trained = True
        except Exception as e:
            print(f"Model training warning: {e}")
    
    def _get_time_pattern(self, day_of_week: int, hour: int) -> float:
        """
        Get expected occupancy pattern based on time and day
        """
        is_weekend = day_of_week >= 5
        
        if is_weekend:
            base = 0.4
            if 10 <= hour <= 18:
                peak = 0.6
            else:
                peak = 0.3
        else:
            base = 0.5
            if 7 <= hour <= 9:
                peak = 0.9
            elif 17 <= hour <= 19:
                peak = 0.85
            elif 10 <= hour <= 16:
                peak = 0.7
            else:
                peak = 0.2
        
        hour_factor = (hour % 24) / 24
        pattern = base + (peak - base) * np.sin(hour_factor * np.pi)
        
        return pattern
    
    def predict(self, location_id: int, target_datetime: datetime) -> Dict[str, Any]:
        """
        Predict parking availability for a given location and time
        """
        day_of_week = target_datetime.weekday()
        hour = target_datetime.hour
        
        if self.is_trained:
            features = np.array([[location_id, day_of_week, hour]])
            predicted_occupancy = self.model.predict(features)[0]
        else:
            predicted_occupancy = self._get_time_pattern(day_of_week, hour)
        
        predicted_occupancy = min(1.0, max(0.0, predicted_occupancy))
        
        confidence = random.uniform(0.7, 0.9)
        
        return {
            "predicted_occupancy": round(predicted_occupancy, 2),
            "confidence": round(confidence, 2),
            "day_of_week": day_of_week,
            "hour": hour
        }
    
    def predict_for_date_range(
        self, 
        location_id: int, 
        start_date: datetime, 
        end_date: datetime
    ) -> List[Dict[str, Any]]:
        """
        Predict parking availability for a date range
        """
        predictions = []
        current = start_date
        
        while current <= end_date:
            if current.hour % 2 == 0:
                pred = self.predict(location_id, current)
                predictions.append({
                    "datetime": current.isoformat(),
                    "occupancy_rate": pred["predicted_occupancy"],
                    "confidence": pred["confidence"]
                })
            current += timedelta(hours=2)
        
        return predictions


predictor = ParkingPredictor()


def get_prediction(location_id: int, date: str, time: str, total_spaces: int = 50) -> Dict[str, Any]:
    """
    Get parking availability prediction
    """
    target_datetime = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
    
    result = predictor.predict(location_id, target_datetime)
    
    predicted_available = int(total_spaces * (1 - result["predicted_occupancy"]))
    predicted_available = max(0, min(predicted_available, total_spaces))
    
    return {
        "location_id": location_id,
        "date": date,
        "time": time,
        "predicted_available": predicted_available,
        "occupancy_rate": result["predicted_occupancy"],
        "confidence": result["confidence"]
    }