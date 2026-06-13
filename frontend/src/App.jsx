import { useState, useEffect } from 'react'
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet'
import L from 'leaflet'
import axios from 'axios'
import './App.css'

const API_BASE = 'http://localhost:8000/api'

const createCustomIcon = (status, available, total) => {
  let color = '#28A745'
  if (status === 'full' || available === 0) {
    color = '#DC3545'
  } else if (available < total * 0.3) {
    color = '#FFC107'
  }
  
  return L.divIcon({
    className: 'custom-marker',
    html: `
      <div style="
        background-color: ${color};
        width: 36px;
        height: 36px;
        border-radius: 50%;
        border: 3px solid white;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: bold;
        font-size: 12px;
      ">${available}</div>
    `,
    iconSize: [36, 36],
    iconAnchor: [18, 18]
  })
}

function MapUpdater({ center }) {
  const map = useMap()
  useEffect(() => {
    if (center) {
      map.setView(center, map.getZoom())
    }
  }, [center, map])
  return null
}

function App() {
  const [locations, setLocations] = useState([])
  const [selectedLocation, setSelectedLocation] = useState(null)
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0])
  const [selectedTime, setSelectedTime] = useState(new Date().toTimeString().slice(0, 5))
  const [prediction, setPrediction] = useState(null)
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [uploadModal, setUploadModal] = useState(null)
  const [videoFile, setVideoFile] = useState(null)

  useEffect(() => {
    fetchLocations()
  }, [])

  useEffect(() => {
    if (selectedLocation) {
      fetchPrediction(selectedLocation.id)
    }
  }, [selectedLocation, selectedDate, selectedTime])

  const fetchLocations = async () => {
    try {
      setLoading(true)
      const response = await axios.get(`${API_BASE}/locations`)
      setLocations(response.data)
    } catch (error) {
      console.error('Error fetching locations:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchPrediction = async (locationId) => {
    try {
      const response = await axios.get(`${API_BASE}/predict`, {
        params: {
          location_id: locationId,
          date: selectedDate,
          time: selectedTime
        }
      })
      setPrediction(response.data)
    } catch (error) {
      console.error('Error fetching prediction:', error)
    }
  }

  const handleUpload = async (locationId) => {
    if (!videoFile) return
    
    try {
      setUploading(true)
      const formData = new FormData()
      formData.append('video', videoFile)
      
      await axios.post(`${API_BASE}/locations/${locationId}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      
      setUploadModal(null)
      setVideoFile(null)
      fetchLocations()
      alert('Video uploaded and analyzed successfully!')
    } catch (error) {
      console.error('Error uploading video:', error)
      alert('Error uploading video')
    } finally {
      setUploading(false)
    }
  }

  const filteredLocations = locations.filter(loc =>
    loc.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    loc.address?.toLowerCase().includes(searchTerm.toLowerCase())
  )

  const getStatusColor = (available, total) => {
    if (available === 0) return '#DC3545'
    if (available < total * 0.3) return '#FFC107'
    return '#28A745'
  }

  const mapCenter = [40.7128, -74.0060]

  return (
    <div className="app">
      <header className="header">
        <div className="logo">
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <rect x="3" y="3" width="18" height="18" rx="2" />
            <line x1="9" y1="3" x2="9" y2="21" />
            <line x1="15" y1="3" x2="15" y2="21" />
          </svg>
          <h1>SmartPark</h1>
        </div>
        <div className="header-tagline">Intelligent Parking Detection</div>
      </header>

      <div className="main-content">
        <div className="controls-panel">
          <div className="search-section">
            <h2>Find Parking</h2>
            <div className="search-box">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="11" cy="11" r="8" />
                <path d="M21 21l-4.35-4.35" />
              </svg>
              <input
                type="text"
                placeholder="Search location..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
          </div>

          <div className="time-section">
            <h3>Select Time</h3>
            <div className="time-inputs">
              <div className="input-group">
                <label>Date</label>
                <input
                  type="date"
                  value={selectedDate}
                  onChange={(e) => setSelectedDate(e.target.value)}
                />
              </div>
              <div className="input-group">
                <label>Time</label>
                <input
                  type="time"
                  value={selectedTime}
                  onChange={(e) => setSelectedTime(e.target.value)}
                />
              </div>
            </div>
            <button 
              className="now-button"
              onClick={() => {
                setSelectedDate(new Date().toISOString().split('T')[0])
                setSelectedTime(new Date().toTimeString().slice(0, 5))
              }}
            >
              Now
            </button>
          </div>

          <div className="locations-list">
            <h3>Parking Locations</h3>
            {loading ? (
              <div className="loading">Loading locations...</div>
            ) : (
              filteredLocations.map(loc => (
                <div
                  key={loc.id}
                  className={`location-card ${selectedLocation?.id === loc.id ? 'selected' : ''}`}
                  onClick={() => setSelectedLocation(loc)}
                >
                  <div className="location-header">
                    <span className="location-name">{loc.name}</span>
                    <span 
                      className="status-badge"
                      style={{ backgroundColor: getStatusColor(loc.available_spaces || 0, loc.total_spaces) }}
                    >
                      {loc.available_spaces || 0} / {loc.total_spaces}
                    </span>
                  </div>
                  <div className="location-address">{loc.address}</div>
                  <div className="location-status">
                    {loc.status === 'empty' && 'Spaces Available'}
                    {loc.status === 'full' && 'Full'}
                    {loc.status === 'properly_parked' && 'Properly Parked'}
                    {loc.status === 'wrongly_parked' && 'Wrongly Parked'}
                    {!loc.status && 'Unknown'}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="map-container">
          <MapContainer center={mapCenter} zoom={12} style={{ height: '100%', width: '100%' }}>
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            {filteredLocations.map(loc => (
              <Marker
                key={loc.id}
                position={[loc.latitude, loc.longitude]}
                icon={createCustomIcon(
                  loc.available_spaces === 0 ? 'full' : 'available',
                  loc.available_spaces || 0,
                  loc.total_spaces
                )}
                eventHandlers={{
                  click: () => setSelectedLocation(loc)
                }}
              >
                <Popup>
                  <div className="popup-content">
                    <h3>{loc.name}</h3>
                    <p>{loc.address}</p>
                    <p><strong>Available:</strong> {loc.available_spaces || 0} / {loc.total_spaces}</p>
                    <p><strong>Status:</strong> {loc.status || 'Unknown'}</p>
                    <button 
                      className="upload-btn"
                      onClick={() => setUploadModal(loc)}
                    >
                      Upload Video
                    </button>
                  </div>
                </Popup>
              </Marker>
            ))}
            {selectedLocation && (
              <MapUpdater center={[selectedLocation.latitude, selectedLocation.longitude]} />
            )}
          </MapContainer>
        </div>

        <div className="dashboard-panel">
          <h2>Dashboard</h2>
          {selectedLocation ? (
            <div className="dashboard-content">
              <div className="selected-location">
                <h3>{selectedLocation.name}</h3>
                <p>{selectedLocation.address}</p>
              </div>
              
              {prediction && (
                <div className="prediction-card">
                  <h4>Prediction</h4>
                  <div className="prediction-value">
                    <span className="big-number" style={{ color: getStatusColor(prediction.predicted_available, selectedLocation.total_spaces) }}>
                      {prediction.predicted_available}
                    </span>
                    <span className="total">/ {selectedLocation.total_spaces}</span>
                  </div>
                  <div className="prediction-details">
                    <div className="detail-row">
                      <span>Occupancy:</span>
                      <span>{(prediction.occupancy_rate * 100).toFixed(0)}%</span>
                    </div>
                    <div className="detail-row">
                      <span>Confidence:</span>
                      <span>{(prediction.confidence * 100).toFixed(0)}%</span>
                    </div>
                  </div>
                </div>
              )}

              <div className="stats-grid">
                <div className="stat-card">
                  <span className="stat-label">Total Spaces</span>
                  <span className="stat-value">{selectedLocation.total_spaces}</span>
                </div>
                <div className="stat-card">
                  <span className="stat-label">Available Now</span>
                  <span className="stat-value" style={{ color: getStatusColor(selectedLocation.available_spaces || 0, selectedLocation.total_spaces) }}>
                    {selectedLocation.available_spaces || 0}
                  </span>
                </div>
                <div className="stat-card">
                  <span className="stat-label">Current Status</span>
                  <span className="stat-value status-text">
                    {selectedLocation.status === 'empty' && 'Available'}
                    {selectedLocation.status === 'full' && 'Full'}
                    {selectedLocation.status === 'properly_parked' && 'Parked'}
                    {selectedLocation.status === 'wrongly_parked' && 'Warning'}
                    {!selectedLocation.status && 'Unknown'}
                  </span>
                </div>
              </div>

              <button 
                className="upload-main-btn"
                onClick={() => setUploadModal(selectedLocation)}
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                  <polyline points="17 8 12 3 7 8" />
                  <line x1="12" y1="3" x2="12" y2="15" />
                </svg>
                Upload Video for Analysis
              </button>
            </div>
          ) : (
            <div className="no-selection">
              <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#ccc" strokeWidth="1">
                <rect x="3" y="3" width="18" height="18" rx="2" />
                <line x1="9" y1="3" x2="9" y2="21" />
                <line x1="15" y1="3" x2="15" y2="21" />
              </svg>
              <p>Select a location on the map to view details</p>
            </div>
          )}
        </div>
      </div>

      {uploadModal && (
        <div className="modal-overlay" onClick={() => setUploadModal(null)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h3>Upload Video for Analysis</h3>
            <p>Location: {uploadModal.name}</p>
            <div className="upload-area">
              <input
                type="file"
                accept="video/*"
                onChange={(e) => setVideoFile(e.target.files[0])}
                id="video-upload"
              />
              <label htmlFor="video-upload" className="upload-label">
                {videoFile ? videoFile.name : 'Choose video file'}
              </label>
            </div>
            <div className="modal-actions">
              <button className="cancel-btn" onClick={() => setUploadModal(null)}>Cancel</button>
              <button 
                className="submit-btn" 
                onClick={() => handleUpload(uploadModal.id)}
                disabled={!videoFile || uploading}
              >
                {uploading ? 'Analyzing...' : 'Upload & Analyze'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default App