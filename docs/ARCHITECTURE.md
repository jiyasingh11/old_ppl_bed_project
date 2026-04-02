# Architecture Documentation

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Internet / WiFi                         │
└─────────────┬──────────────────────────────────────┬────────┘
              │                                      │
        ┌─────▼─────┐                         ┌────▼──────┐
        │   ESP32    │                         │  Desktop  │
        │  (Sensor   │                         │ (Backend  │
        │  Module)   │                         │  Server)  │
        └─────┬─────┘                         └────▲──────┘
              │                                    │
              │ HTTP POST                          │ 
              │ (alerts, status)                   │
              │                                    │
              ├──────────────────────────────────►│
              │                                    │
              │                                    │ Database
              │                                ┌───▼────┐
              │                                │ SQLite │
              │                                │   DB   │
              │                                └────────┘
              │
       ┌──────▼────────┐
       │  Bed Sensors  │
       │ - Pressure    │
       │ - Motion      │
       │ - Temperature │
       └───────────────┘
       
       ┌──────────────┐
       │  Transducers │
       │ - Buzzer     │
       │ - Relay      │
       │ - LED Panel  │
       └──────────────┘
```

## Component Details

### 1. Hardware Layer (ESP32 Microcontroller)

**Responsibilities:**
- Read sensor data from pressure mats
- Detect motion with PIR sensor
- Process sensor signals locally
- Trigger local alarm (buzzer)
- Send events to backend over WiFi
- Maintain persistent connection

**Key Functions:**
```
setup()
  └─ Initialize pins
  └─ Connect WiFi
  └─ Load configuration

loop()
  └─ Read sensors
  └─ Debounce signals
  └─ Detect state changes
  └─ Trigger local alarm
  └─ Send to backend
  └─ Log data
```

**Data Flow:**
```
Sensors → ESP32 ADC → Processing → Decision → Backend/Alarm
(100ms)   (continuous)  (threshold)  (rule)    (POST)
```

### 2. Backend Service (Python Flask)

**Responsibilities:**
- Receive sensor data from ESP32
- Validate and process alerts
- Manage patient/caregiver data
- Send notifications (Email, SMS)
- Store events in database
- Provide API for frontend

**Architecture:**
```
HTTP Request → Flask App → Request Handler → Database → Response
                   ↓ (if alert)
              Notification Service
                   ├→ Email
                   ├→ SMS (Twilio)
                   └→ Event Log
```

**Database Schema:**

```sql
Patients
├─ id (PK)
├─ name
├─ age
├─ room_number
├─ contact_info
└─ is_active

BedEvents
├─ id (PK)
├─ patient_id (FK)
├─ event_type (OUT_OF_BED, BACK_IN_BED)
├─ timestamp
├─ pressure_value
├─ severity
└─ alert_sent

Alerts
├─ id (PK)
├─ patient_id (FK)
├─ alert_type (EMAIL, SMS, ALARM)
├─ contact_info
├─ timestamp
└─ status (SENT, FAILED)

Caregivers
├─ id (PK)
├─ patient_id (FK)
├─ name
├─ phone
├─ email
├─ priority
└─ active
```

### 3. Frontend Layer (Web Dashboard)

**Responsibilities:**
- Display real-time bed status
- Show patient information
- Display alert history
- Manage patients and caregivers
- Provide manual controls

**Key Pages:**
```
Dashboard
├─ Patient Info Card
├─ Bed Status Display
├─ Event Chart
├─ Alert History
├─ Caregiver List
└─ Admin Controls
```

**Data Refresh Strategy:**
```
Auto-refresh every 5 seconds
├─ Patient status
├─ Recent events
├─ Alerts history
└─ Caregiver list
```

## Data Flow Sequence

### Scenario: Person Gets Out of Bed

```
1. Person moves out of bed
   └─ Pressure sensor value drops below threshold

2. ESP32 detects change
   └─ Debounces signal (2 seconds)
   └─ Confirms state change

3. Alert delay countdown starts
   └─ Waits 5 seconds (configurable)
   └─ Verifies person still out of bed

4. Trigger alarm sequence
   ├─ Local buzzer activates
   └─ Relay triggers house alarm

5. Send to backend
   ├─ POST /api/alert with event data
   └─ Backend receives and processes

6. Backend sends notifications
   ├─ Fetch caregivers for patient
   ├─ Send SMS to primary caregiver
   ├─ Send Email to secondary
   └─ Log alert event

7. Update dashboard
   ├─ Frontend detects new event
   ├─ Updates bed status
   ├─ Updates event history
   └─ Sounds browser notification

8. Caregiver action
   ├─ Reads SMS/Email
   └─ Checks on patient
```

## Communication Protocols

### ESP32 ↔ Backend
```
Method: HTTP POST
Content-Type: application/json

Endpoint: /api/alert

Payload:
{
  "patient_id": "PATIENT_001",
  "event_type": "OUT_OF_BED",
  "timestamp": 1712145000,
  "pressure_value": 250,
  "signal_strength": -65
}

Timeout: 10 seconds
Retry: 3 times with 5s delay
```

### Backend ↔ Frontend
```
Method: HTTP GET/POST
Content-Type: application/json

Polling: 5-second intervals for real-time display

Events API:
GET /api/events/{patient_id}

Response:
[
  {
    "id": 1,
    "event_type": "OUT_OF_BED",
    "timestamp": "2024-04-02T10:15:30",
    "severity": "CRITICAL"
  }
]
```

### Notifications
```
Email:
- SMTP Protocol
- Gmail App Password
- Template-based messages

SMS:
- Twilio API
- Over internet
- Immediate delivery
```

## Timing Diagram

```
Time    ESP32           Buzzer          Backend         Frontend
────    ─────           ──────          ───────         ────────
0ms     Sensor drop     OFF             idle            waiting
        [pressure < 300]
        
2000ms  Debounce OK     OFF             idle            waiting
        
5000ms  POST /api/alert ACTIVATES       receive         auto-refresh
        [OUT_OF_BED]    [buzzer on]     [process]       [update]
        
5100ms  ────────────    [beeping]       POST Twilio     [red alert]
        
5200ms  ────────────    [beeping]       SMS sent        [sound]
        
10000ms Complete        [stays on]      email sent      [updated]


Person back in bed:

15000ms Sensor up       STOP            receive         auto-refresh
        [pressure > 300][buzzer off]    [BACK_IN_BED]   [update]
```

## Scalability Considerations

### Current (Single Patient)
```
- One ESP32 per patient
- One database
- One backend server
- Suitable for: Home/small facility
```

### Future (Multi-patient)
```
- Multiple ESP32 units → MQTT hub
- Database replication
- Load balancer
- Microservices architecture:
  ├─ Alert Service
  ├─ Notification Service
  ├─ Data Service
  └─ API Gateway
```

## Security Considerations

### Current Implementation
- ✗ No authentication
- ✗ No data encryption
- ✗ HTTP only (not HTTPS)
- ✗ CORS allows all origins

### Production Recommendations
- ✓ JWT token authentication
- ✓ HTTPS with SSL certificate
- ✓ Encrypt sensitive data
- ✓ Rate limiting
- ✓ Input validation
- ✓ HIPAA compliance (if medical)
- ✓ Audit logging
- ✓ Role-based access control:
  ```
  Admin: Full system access
  Caregiver: View events/alerts
  Doctor: View and annotate
  Patient: View own data
  ```

## Failure Modes & Recovery

### ESP32 Offline
```
Current: Alarm still sounds (local)
Future: 
  - SMS to primary contact immediately
  - Escalate to secondary contacts
  - Alert monitoring center
```

### Backend Server Down
```
Current: No notifications sent
Recovery:
  - Queue alerts locally
  - Retry when online
  - Local alarm continues
```

### Network Disconnection
```
Current: Status shows "disconnected"
Future:
  - Use local storage
  - Sync when reconnected
  - Last-known-good state display
```

## Performance Metrics

### Current System Capabilities
```
Sensor sampling:     100ms
Debounce time:       2 seconds
Alert delay:         5 seconds
Total response time: ~7-8 seconds
Notifications:       < 30 seconds

Throughput:
- Single patient: unlimited
- Multi-patient: TBD (test)

Latency targets:
- Sensor to alarm: < 10 seconds
- Alarm to notification: < 30 seconds
```

## Deployment Scenarios

### Home Setup
```
- 1 ESP32 in bedroom
- Python backend on home PC/NAS
- Notifications to family phone
- Local network only
```

### Small Facility (5-10 beds)
```
- 1 ESP32 per room
- Dedicated server (Linux/Windows)
- SMS to staff phones
- On-site + cloud backup
```

### Hospital / Large Facility
```
- Distributed ESP32 network
- Cloud-based backend (AWS/Azure)
- Integration with hospital systems
- Real-time monitoring station
- Licensed medical device
```
