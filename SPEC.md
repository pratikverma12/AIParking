# Smart Parking Detection System - Specification

## Project Overview

**Project Name:** SmartPark - Intelligent Parking Availability System

**Project Type:** Full-stack Web Application with ML

**Core Functionality:** An intelligent parking management system that uses computer vision to detect parking space availability from uploaded videos, displays parking locations on an interactive map with real-time availability status, and provides predictions for future parking availability based on historical data.

**Target Users:** Parking lot operators, drivers looking for parking spaces, and city planners analyzing parking patterns.

---

## Technical Architecture

### Backend
- **Framework:** FastAPI (Python)
- **ML Framework:** TensorFlow/Keras with OpenCV
- **Database:** SQLite (development) / PostgreSQL (production)
- **API Documentation:** Swagger UI

### Frontend
- **Framework:** React with Vite
- **Map Library:** Leaflet with OpenStreetMap
- **State Management:** React Context + Hooks
- **Styling:** CSS Modules

---

## API Endpoints

### REST APIs

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/locations` | GET | List all parking locations |
| `/api/locations` | POST | Add new parking location |
| `/api/locations/{id}/upload` | POST | Upload video for parking analysis |
| `/api/predict` | GET | Get parking availability prediction |
| `/api/predict` | POST | Predict availability based on date/time |
| `/api/analysis/{location_id}` | GET | Get analysis results for a location |

---

## Database Schema

### Tables

**parking_locations**
- id (INTEGER, PRIMARY KEY)
- name (TEXT)
- latitude (REAL)
- longitude (REAL)
- total_spaces (INTEGER)
- created_at (TIMESTAMP)

**parking_analysis**
- id (INTEGER, PRIMARY KEY)
- location_id (INTEGER, FOREIGN KEY)
- video_path (TEXT)
- status (TEXT) - "empty", "wrongly_parked", "properly_parked"
- available_spaces (INTEGER)
- analyzed_at (TIMESTAMP)

**usage_history**
- id (INTEGER, PRIMARY KEY)
- location_id (INTEGER, FOREIGN KEY)
- date_time (TIMESTAMP)
- day_of_week (INTEGER)
- hour (INTEGER)
- available_spaces (INTEGER)
- occupancy_rate (REAL)

---

## ML Model Specification

### Parking Detection Model

**Input:** Video file (MP4, AVI)

**Output:**
- Parking space status: empty / wrongly_parked / properly_parked
- Confidence score

**Method:**
1. Frame extraction from video
2. Parking space detection using painted marks (edge detection + contour analysis)
3. Vehicle detection using pre-trained YOLO or custom CNN
4. Position analysis relative to parking space boundaries
5. Status classification

### Availability Prediction Model

**Input:** Date, time, location_id

**Output:** Predicted available spaces, occupancy rate

**Method:** Random Forest Regressor trained on historical usage data

---

## UI/UX Specification

### Layout Structure

**Main Page:**
- Header with logo and title
- Search bar (location search)
- Time selector (date + time picker)
- Interactive map (70% width on desktop)
- Dashboard panel (30% width on desktop)
- Floating upload button per location

**Responsive Breakpoints:**
- Mobile: < 768px (stacked layout)
- Tablet: 768px - 1024px
- Desktop: > 1024px (side-by-side)

### Visual Design

**Color Palette:**
- Primary: #1E3A5F (Dark Blue)
- Secondary: #4A90A4 (Teal)
- Accent: #FF6B35 (Orange)
- Available: #28A745 (Green)
- Full/Occupied: #DC3545 (Red)
- Warning: #FFC107 (Yellow)
- Background: #F8F9FA (Light Gray)
- Card Background: #FFFFFF

**Typography:**
- Font Family: 'Inter', sans-serif
- Heading 1: 28px, bold
- Heading 2: 22px, semi-bold
- Body: 16px, regular
- Small: 14px, regular

**Spacing:**
- Base unit: 8px
- Small: 8px
- Medium: 16px
- Large: 24px
- XL: 32px

### Components

**Map Markers:**
- Green marker: Available spaces
- Red marker: Full
- Yellow marker: Limited availability
- Custom icon with space count

**Location Card:**
- Name and address
- Total/Available spaces
- Last updated timestamp
- Upload video button

**Time Selector:**
- Date picker (calendar)
- Time picker (dropdown)
- "Now" quick button

**Dashboard:**
- Current availability summary
- Prediction chart
- Recent activity list

### Interactive Behaviors

- Hover on marker: Show popup with details
- Click on marker: Open location details panel
- Drag on map: Pan to explore
- Scroll on map: Zoom in/out

---

## Folder Structure

```
parking-detection/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # Database setup
│   │   ├── models.py            # SQLAlchemy models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── locations.py     # Location endpoints
│   │   │   └── predict.py       # Prediction endpoints
│   │   └── ml/
│   │       ├── __init__.py
│   │       ├── detector.py      # Video analysis
│   │       └── predictor.py     # ML prediction model
│   ├── uploads/                 # Video upload directory
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Map/
│   │   │   ├── Dashboard/
│   │   │   ├── SearchBar/
│   │   │   ├── TimeSelector/
│   │   │   └── LocationCard/
│   │   ├── context/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
└── README.md
```

---

## Functionality Specification

### Core Features

1. **Video Upload & Analysis**
   - User uploads video for a parking location
   - System processes video frame-by-frame
   - Detects parking space markings using computer vision
   - Identifies vehicles and their position
   - Determines if space is empty, wrongly parked, or properly parked

2. **Interactive Map**
   - Display multiple parking locations as markers
   - Color-coded markers based on availability
   - Click marker to see details
   - Pan and zoom functionality

3. **Search & Time Selection**
   - Search parking locations by name
   - Select future date/time for predictions
   - View availability at selected time

4. **Availability Prediction**
   - ML-based prediction using historical data
   - Returns predicted available spaces for requested time
   - Shows confidence level

### Data Simulation

For demonstration purposes, the system will:
- Seed initial parking locations with coordinates
- Generate simulated historical usage data
- Allow video upload to simulate real detection

---

## Acceptance Criteria

### Backend
- [ ] FastAPI server starts without errors
- [ ] All endpoints return correct responses
- [ ] Video upload works and saves file
- [ ] ML model processes video and returns status
- [ ] Prediction endpoint returns valid predictions
- [ ] Database operations work correctly

### Frontend
- [ ] Map renders with all location markers
- [ ] Markers are color-coded correctly
- [ ] Search filters locations
- [ ] Time selector updates predictions
- [ ] Dashboard shows correct information
- [ ] Responsive design works on mobile/desktop
- [ ] Loading states display properly

### Integration
- [ ] Frontend successfully calls backend APIs
- [ ] Video upload sends to backend correctly
- [ ] Real-time updates reflect on map

---

## Installation Requirements

### System Requirements
- Python 3.8+
- Node.js 18+
- npm or yarn

### Python Packages (Backend)
- fastapi
- uvicorn
- sqlalchemy
- opencv-python
- tensorflow
- numpy
- python-multipart
- pydantic

### Node Packages (Frontend)
- react
- react-dom
- leaflet
- react-leaflet
- axios

---

## Running the Application

1. **Backend Setup**
   ```
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```

2. **Frontend Setup**
   ```
   cd frontend
   npm install
   npm run dev
   ```

3. **Access**
   - Backend API: http://localhost:8000
   - Swagger Docs: http://localhost:8000/docs
   - Frontend: http://localhost:5173