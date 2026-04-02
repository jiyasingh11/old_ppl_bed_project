# API Documentation

## Base URL
```
http://localhost:5000/api
```

## Endpoints

### System Health

#### Check API Health
```
GET /api/health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2024-04-02T10:30:00",
  "database": "connected"
}
```

---

### Patient Management

#### Get All Patients
```
GET /api/patients
```

Response:
```json
[
  {
    "id": "PATIENT_001",
    "name": "John Doe",
    "age": 75,
    "room_number": "101",
    "phone": "+1234567890",
    "email": "john@example.com",
    "is_active": true
  }
]
```

---

#### Get Patient Details
```
GET /api/patients/{patient_id}
```

Example:
```
GET /api/patients/PATIENT_001
```

---

#### Create New Patient
```
POST /api/patients
Content-Type: application/json

{
  "id": "PATIENT_002",
  "name": "Jane Smith",
  "age": 80,
  "room_number": "102",
  "phone": "+1987654321",
  "email": "jane@example.com",
  "emergency_contacts": [
    {
      "name": "John Smith",
      "phone": "+1555555555",
      "relationship": "Son"
    }
  ]
}
```

---

#### Update Patient
```
PUT /api/patients/{patient_id}
Content-Type: application/json

{
  "name": "Jane Smith",
  "age": 81,
  "room_number": "102"
}
```

---

### Bed Events & Alerts

#### Receive Alert from ESP32
```
POST /api/alert
Content-Type: application/json

{
  "patient_id": "PATIENT_001",
  "event_type": "OUT_OF_BED",
  "timestamp": 1234567890,
  "pressure_value": 250,
  "signal_strength": -65
}
```

Event Types:
- `OUT_OF_BED` - Patient has gotten out of bed
- `BACK_IN_BED` - Patient returned to bed
- `ALARM_TRIGGERED` - Alarm was activated

Response:
```json
{
  "message": "Alert received and processed",
  "event_id": 42,
  "actions_taken": [
    "Audio alarm triggered",
    "Notifications sent to caregivers"
  ]
}
```

---

#### Receive Status Update
```
POST /api/status
Content-Type: application/json

{
  "patient_id": "PATIENT_001",
  "bed_occupied": true,
  "pressure_value": 3200,
  "timestamp": 1234567890,
  "battery": 95
}
```

---

#### Get Events for Patient
```
GET /api/events/{patient_id}
GET /api/events/{patient_id}?hours=24&type=OUT_OF_BED
```

Query Parameters:
- `hours` - Hours of history to retrieve (default: 24)
- `type` - Filter by event type (OUT_OF_BED, BACK_IN_BED, STATUS_UPDATE)

Response:
```json
[
  {
    "id": 1,
    "patient_id": "PATIENT_001",
    "event_type": "OUT_OF_BED",
    "timestamp": "2024-04-02T10:15:30",
    "pressure_value": 250,
    "severity": "CRITICAL",
    "alert_sent": true
  }
]
```

---

#### Get Event Summary
```
GET /api/events/{patient_id}/summary
GET /api/events/{patient_id}/summary?hours=48
```

Response:
```json
{
  "time_period_hours": 24,
  "total_events": 12,
  "out_of_bed_count": 4,
  "back_in_bed_count": 4,
  "alert_sent_count": 4
}
```

---

### Caregivers

#### Get Caregivers for Patient
```
GET /api/caregivers/{patient_id}
```

Response:
```json
[
  {
    "id": 1,
    "name": "John Smith",
    "phone": "+1555555555",
    "email": "john@example.com",
    "relationship": "Son",
    "priority": 1
  }
]
```

---

#### Add Caregiver
```
POST /api/caregivers/{patient_id}
Content-Type: application/json

{
  "name": "Mary Smith",
  "phone": "+1666666666",
  "email": "mary@example.com",
  "relationship": "Daughter",
  "priority": 2
}
```

---

### Alerts History

#### Get Alert History
```
GET /api/alerts/{patient_id}
GET /api/alerts/{patient_id}?hours=48
```

Response:
```json
[
  {
    "id": 1,
    "patient_id": "PATIENT_001",
    "alert_type": "SMS",
    "contact_info": "+1555555555",
    "status": "SENT",
    "timestamp": "2024-04-02T10:15:35",
    "message": "ALERT: Patient has gotten out of bed!"
  },
  {
    "id": 2,
    "patient_id": "PATIENT_001",
    "alert_type": "EMAIL",
    "contact_info": "john@example.com",
    "status": "SENT",
    "timestamp": "2024-04-02T10:15:35",
    "message": "ALERT: Patient has gotten out of bed!"
  }
]
```

---

### System Initialization

#### Initialize System
```
POST /api/init
```

**Note:** Call this once to create default patient and caregiver for testing.

Response:
```json
{
  "message": "System initialized successfully"
}
```

---

## Error Responses

### 400 - Bad Request
```json
{
  "error": "Missing required fields: id, name"
}
```

### 404 - Not Found
```json
{
  "error": "Patient not found"
}
```

### 409 - Conflict
```json
{
  "error": "Patient ID already exists"
}
```

### 500 - Server Error
```json
{
  "error": "Internal server error"
}
```

---

## cURL Examples

### Create Patient
```bash
curl -X POST http://localhost:5000/api/patients \
  -H "Content-Type: application/json" \
  -d '{
    "id": "PATIENT_001",
    "name": "John Doe",
    "age": 75,
    "phone": "+1234567890",
    "email": "john@example.com"
  }'
```

### Send Alert
```bash
curl -X POST http://localhost:5000/api/alert \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PATIENT_001",
    "event_type": "OUT_OF_BED",
    "pressure_value": 250,
    "signal_strength": -65
  }'
```

### Get Events
```bash
curl http://localhost:5000/api/events/PATIENT_001?hours=24
```

### Get Alert Summary
```bash
curl http://localhost:5000/api/events/PATIENT_001/summary?hours=24
```

---

## Rate Limiting
Currently unlimited. Production deployment should implement:
- 100 requests/minute per IP
- 1000 alerts/hour per patient

## Authentication
Currently none. Production deployment should implement:
- JWT tokens
- Role-based access control (Admin, Caregiver, Doctor)
