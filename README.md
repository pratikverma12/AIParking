# SmartPark - Intelligent Parking Detection System

A full-stack parking availability detection system with ML-based video analysis and interactive map visualization.

## Features

- **Video Analysis**: Upload parking lot videos to detect empty/wrongly parked/properly parked vehicles using computer vision
- **Interactive Map**: View all parking locations with color-coded availability markers
- **Availability Prediction**: ML-based predictions for future parking availability
- **REST API**: FastAPI backend with Swagger documentation
- **Responsive UI**: React frontend with Leaflet maps

## Tech Stack

### Backend
- FastAPI (Python web framework)
- SQLite database
- OpenCV (computer vision)
- scikit-learn (ML predictions)
- TensorFlow (deep learning - optional)

### Frontend
- React 18 with Vite
- Leaflet (OpenStreetMap)
- Axios (API calls)
- CSS Modules

## Prerequisites

- Python 3.8+
- Node.js 18+
- npm or yarn

## Installation & Setup

### 1. Clone the Repository

```bash
cd parking-detection
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Initialize Database

The database will be automatically seeded with sample parking locations when you first run the server:

```bash
cd backend
python -c "from app.seeds import seed_database; seed_database()"
```

Or run it via the main app (it will auto-create tables):

```bash
uvicorn app.main:app --reload
```

### 4. Frontend Setup

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## Running the Application

### Start Backend

```bash
cd backend
uvicorn app.main:app --reload
```

The API will be available at: http://localhost:8000

API Documentation (Swagger): http://localhost:8000/docs

### Start Frontend

```bash
cd frontend
npm run dev
```

The frontend will be available at: http://localhost:5173

## API Endpoints

### Locations

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/locations` | List all parking locations |
| GET | `/api/locations/{id}` | Get location details |
| POST | `/api/locations` | Create new location |
| POST | `/api/locations/{id}/upload` | Upload video for analysis |

### Predictions

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/predict` | Get availability prediction |
| POST | `/api/predict` | Create prediction |
| GET | `/api/predictions/{id}/hourly` | Get hourly predictions |

## Project Structure

```
parking-detection/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # Database setup
│   │   ├── models.py            # SQLAlchemy models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── routers/
│   │   │   ├── locations.py     # Location endpoints
│   │   │   └── predict.py       # Prediction endpoints
│   │   └── ml/
│   │       ├── detector.py      # Video analysis
│   │       └── predictor.py     # ML predictor
│   ├── uploads/                 # Video uploads
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Usage

1. **View Map**: The map displays parking locations as colored markers
   - Green: Available spaces
   - Yellow: Limited availability (< 30%)
   - Red: Full

2. **Search**: Use the search bar to find specific locations

3. **Select Time**: Choose a date and time to see predictions

4. **Upload Video**: Click on a location marker or the "Upload Video" button to analyze a parking video

5. **View Predictions**: The dashboard shows predicted availability for the selected time

## ML Model

### Parking Detection (Computer Vision)
- Uses OpenCV for video frame analysis
- Detects parking space markings using edge detection and contours
- Identifies vehicles using motion detection
- Classifies as: empty, wrongly_parked, or properly_parked

### Availability Prediction (Machine Learning)
- Random Forest Regressor trained on historical data
- Uses day of week and hour as features
- Predicts occupancy rate for any given time

## Environment Variables

Backend `.env` file:
```
DATABASE_URL=sqlite:///./parking.db
APP_NAME=Smart Parking Detection API
```

## Troubleshooting

### Port Already in Use
If ports 8000 or 5173 are in use, you can change them:

Backend: `uvicorn app.main:app --reload --port 8001`
Frontend: Change port in `vite.config.js`

### Database Issues
Delete the SQLite database file and re-run:
```bash
rm backend/parking.db
python -c "from app.seeds import seed_database; seed_database()"
```

### Video Upload Not Working
Ensure the `uploads` directory exists and has write permissions.

## License

MIT License