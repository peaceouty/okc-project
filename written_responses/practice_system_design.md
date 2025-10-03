# Practice Performance Analysis System

## System Overview

The system processes multi-camera feeds through a real-time video pipeline, extracting player movements and actions to generate performance metrics. Core architecture consists of video ingestion, ML-based tracking, data aggregation, and a web dashboard for coaches.

## Technology Stack

**Video Processing:**
- FFmpeg for stream ingestion and frame extraction
- OpenCV for preprocessing and synchronization across camera angles
- AWS S3 for raw footage storage

**ML/Tracking:**
- YOLOv8 for player detection and jersey number recognition
- DeepSORT for multi-camera player tracking
- MediaPipe Pose for skeletal tracking and movement analysis
- Custom CNN for shot classification (form, release angle)

**Backend:**
- Python/FastAPI for processing pipeline
- PostgreSQL for structured metrics storage
- Redis for real-time data caching
- Celery for async video processing jobs

**Frontend:**
- React for coach dashboard
- D3.js for shot charts and movement heatmaps
- Video.js for playback with synchronized metrics overlay

## Data Collection Approach

**Spatial Tracking:**
Camera calibration maps pixel coords to court coordinates. Track player positions at 30fps, store as time-series data. Calculated metrics: distance covered, speed, acceleration zones, defensive positioning relative to ball handler.

**Shot Mechanics:**
Skeletal tracking captures elbow angle, release height, follow-through consistency. Each shot attempt logged with outcome, location, defender distance. Compare form across attempts to identify fatigue patterns.

**Ball Movement:**
Track passes using motion vectors between player hand-offs. Log pass type (chest, bounce, overhead), velocity, receiver position. Turnover events tagged with context (pressure level, time in possession).

**Drill Performance:**
Define drill templates (pick-and-roll, transition, etc.) with expected movement patterns. Compare player execution against template using DTW algorithm on trajectory data. Flag deviations for coach review.

**Biometric Integration:**
Ingest heart rate data from wearables via BLE gateway. Correlate performance drops with HR zones to identify conditioning needs.

## Data Points

- Player position/velocity (x,y,t) at 30Hz
- Shot attempts: location, form angles, outcome, contest level
- Pass metrics: type, distance, receiver separation
- Defensive stats: closeout speed, contest frequency
- Drill execution score (0-100 vs template)
- Workload: distance, sprint count, HR zones

Dashboard shows per-player summaries with drill breakdowns, video clips of flagged moments, and trend analysis across sessions. Coaches can query specific scenarios like "all contested 3pt attempts" with linked video.

Processing happens post-practice due to compute requirements. Initial run takes ~2hrs for 90min session, reduces to 30min after optimizing with frame sampling and edge deployment for tracking.
