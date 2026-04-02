# 🚀 Quick Start Reference

## 5-Minute Setup Guide

### 1. Start Backend (Windows)
```bash
cd backend
start_backend.bat
```

**Output should show:**
```
============================================================
Elderly Bed Fall Detection System - Backend Server
============================================================
API Address: http://localhost:5000
```

### 2. Start Frontend
```bash
cd frontend
python -m http.server 8000
```

**Then open:** http://localhost:8000

### 3. Initialize System
```bash
# In another terminal
curl -X POST http://localhost:5000/api/init
```

### 4. View Dashboard
- System creates default patient: **PATIENT_001**
- Check "Patient Information" card
- Status should show "✓ IN BED"

---

## Testing the System

### Option A: Manual Testing
1. Go to ESP32 bed sensor physically 
2. Lift/disturb the pressure mat
3. Watch for:
   - Buzzer sound (local alarm)
   - Dashboard updates
   - SMS/Email sent (if configured)

### Option B: Simulated Testing
```bash
cd backend

# Send test alert
curl -X POST http://localhost:5000/api/alert \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PATIENT_001",
    "event_type": "OUT_OF_BED",
    "pressure_value": 250,
    "signal_strength": -65
  }'

# Run full test suite
python test_system.py
```

---

## Key Endpoints Quick Reference

| Action | Command |
|--------|---------|
| **Health Check** | `GET /api/health` |
| **Create Patient** | `POST /api/patients` |
| **Send Alert** | `POST /api/alert` |
| **Get Events** | `GET /api/events/{id}` |
| **Get Summary** | `GET /api/events/{id}/summary` |
| **Add Caregiver** | `POST /api/caregivers/{id}` |

---

## Configuration Checklist

- [ ] Install Python 3.8+
- [ ] Copy `.env.example` to `.env`
- [ ] Edit `.env` with your settings
- [ ] Install pip packages: `pip install -r requirements.txt`
- [ ] For SMS: Set Twilio credentials
- [ ] For Email: Set SMTP settings
- [ ] upload firmware to ESP32
- [ ] Configure WiFi in Arduino sketch
- [ ] Test hardware sensors with Serial Monitor

---

## Dashboard Features

| Feature | Location |
|---------|----------|
| **Patient Info** | Top-left card |
| **Bed Status** | Top-center card |
| **Today's Stats** | Top-right card |
| **Event History** | Main table |
| **Alert History** | Bottom-left |
| **Caregivers** | Bottom-right |
| **Add Patient** | Button below table |
| **Add Caregiver** | Button below table |

---

## Common Issues Quick Fixes

| Problem | Solution |
|---------|----------|
| "Port 5000 in use" | Change port in app.py or kill process |
| Python not found | Install from python.org |
| Module not found | Run `pip install -r requirements.txt` |
| No data showing | Check backend is running |
| Notifications not sending | Update .env with credentials |
| ESP32 not connecting | Verify WiFi SSID/password |

---

## API Response Examples

### Alert Response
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

### Events Response
```json
[
  {
    "id": 1,
    "patient_id": "PATIENT_001",
    "event_type": "OUT_OF_BED",
    "timestamp": "2024-04-02T10:15:30",
    "pressure_value": 250,
    "severity": "CRITICAL"
  }
]
```

---

## File Structure
```
old_ppl_bed_project/
├── hardware/
│   └── bed_sensor_firmware.ino       ← Upload to ESP32
├── backend/
│   ├── app.py                         ← Main server
│   ├── requirements.txt
│   ├── test_system.py
│   └── bed_monitor.db (auto-created)
├── frontend/
│   └── index.html                     ← Open in browser
├── docs/
│   ├── SETUP_GUIDE.md
│   ├── TROUBLESHOOTING.md
│   ├── API.md
│   └── ARCHITECTURE.md
├── .env.example
├── config.json
├── README.md
└── LICENSE
```

---

## Troubleshooting

### Backend Won't Start
```bash
# Check if port 5000 is free
netstat -ano | findstr :5000

# Start on different port
python app.py  # Edit app.run(port=5001)
```

### No Data in Dashboard
```bash
# Check backend is running
curl http://localhost:5000/api/health

# Check frontend can reach backend
# Open browser console (F12) for errors
```

### Notifications Not Working
```bash
# Verify .env is configured
cat .env | grep TWILIO

# Test manually
# Check Twilio account has balance
```

---

## Next Steps

1. **Complete Hardware Setup**
   - Mount pressure sensors under bed
   - Connect all wiring
   - Upload Arduino sketch to ESP32

2. **Configure Notifications**
   - Get Twilio SMS credentials
   - Set up Gmail App Password
   - Update .env file

3. **Add Real Patients**
   - Use dashboard to add patients
   - Add family members as caregivers
   - Test complete workflow

4. **Deploy to Production**
   - Use HTTPS certificate
   - Set up database backups
   - Configure firewall

5. **Regular Maintenance**
   - Test alerts weekly
   - Monitor system logs
   - Keep firmware updated

---

## Support Resources

- 📖 Full Docs: See `/docs` folder
- 🔧 Setup Guide: `docs/SETUP_GUIDE.md`
- 🐛 Troubleshooting: `docs/TROUBLESHOOTING.md`
- 📡 API Docs: `docs/API.md`
- 🏗️ Architecture: `docs/ARCHITECTURE.md`

---

## Quick Commands Cheat Sheet

```bash
# Start backend
cd backend && python app.py

# Start frontend
cd frontend && python -m http.server 8000

# Run tests
python backend/test_system.py

# Get patient info
curl http://localhost:5000/api/patients/PATIENT_001

# Send test alert
curl -X POST http://localhost:5000/api/alert \
  -H "Content-Type: application/json" \
  -d '{"patient_id":"PATIENT_001","event_type":"OUT_OF_BED"}'

# Check system health
curl http://localhost:5000/api/health
```

---

**Remember:** Always test the system thoroughly before deploying to real elderly patients!
