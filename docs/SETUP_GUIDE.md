# 🛠️ Bed Fall Detection System - Setup Guide

## Table of Contents
1. [Hardware Setup](#hardware-setup)
2. [Backend Setup](#backend-setup)
3. [Frontend Setup](#frontend-setup)
4. [Configuration](#configuration)
5. [Testing](#testing)
6. [Troubleshooting](#troubleshooting)

---

## Hardware Setup

### Components Needed

- **ESP32 Development Board** (or Arduino with WiFi shield)
- **FSR (Force Sensitive Resistor) Sensors** - 2 pieces under bed corners
- **Motion Sensor (PIR)** - Optional, detects movement
- **Buzzer/Speaker** - For local alarm sound
- **Relay Module (5V)** - To control house alarm
- **Power Supply** - 5V, 2A minimum
- **Pressure Pad** - Underneath bed mattress

### Wiring Diagram

```
ESP32 GPIO 34 (Analog) ---- FSR Sensor
ESP32 GPIO 27 (Digital) --- Motion Sensor (PIR)
ESP32 GPIO 32 ------------ Buzzer (+)
ESP32 GPIO 33 ------------ Relay Module IN
ESP32 GND --------------- All GND connections
ESP32 5V ----------all devices --------5V Supply
```

### Step-by-Step Assembly

1. **Mount Pressure Sensors**
   - Place FSR sensors under bed at two corner locations
   - Wire sensors to Analog Pin 34
   - Secure with waterproof tape

2. **Install Motion Sensor**
   - Mount PIR sensor at headboard height
   - Connect to GPIO 27
   - Ensure it has clear view of bed area

3. **Connect Buzzer**
   - Connect positive pin to GPIO 32
   - Connect negative to GND

4. **Connect Relay Module**
   - Connect relay IN pin to GPIO 33
   - Connect relay output to house alarm circuit
   - Ensure proper 5V power to relay

5. **Power Connection**
   - Use stable 5V power supply
   - Add capacitor (470µF) near power input

### Arduino IDE Setup

1. Install ESP32 Board Package:
   - Tools → Board Manager
   - Search "esp32" → Install by Espressif Systems

2. Upload the firmware:
   ```bash
   - Open: hardware/bed_sensor_firmware.ino
   - Select Board: "ESP32 Dev Module"
   - Select Port: COM3 (or your port)
   - Click Upload
   ```

3. Configure WiFi:
   - Edit these lines in the firmware:
   ```cpp
   const char* SSID = "YOUR_WIFI_SSID";
   const char* PASSWORD = "YOUR_WIFI_PASSWORD";
   const char* BACKEND_URL = "http://192.168.1.100:5000/api";
   ```

---

## Backend Setup

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Windows/Mac/Linux OS

### Installation Steps

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On Mac/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create .env file:**
   ```bash
   copy ..\.env.example .env
   ```

5. **Edit .env with your settings:**
   ```
   FLASK_ENV=development
   TWILIO_ACCOUNT_SID=your_sid
   TWILIO_AUTH_TOKEN=your_token
   SENDER_EMAIL=your_email@gmail.com
   ```

6. **Run the server:**
   ```bash
   python app.py
   ```

   You should see:
   ```
   ============================================================
   Elderly Bed Fall Detection System - Backend Server
   ============================================================
   Starting Flask API server...
   API Address: http://localhost:5000
   ============================================================
   ```

### API Endpoints Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/patients | Get all patients |
| POST | /api/patients | Create new patient |
| POST | /api/alert | Receive alert from ESP32 |
| POST | /api/status | Receive status update |
| GET | /api/events/{id} | Get patient events |
| GET | /api/alerts/{id} | Get alert history |
| GET | /api/caregivers/{id} | Get assigned caregivers |
| POST | /api/caregivers/{id} | Add new caregiver |

---

## Frontend Setup

### Running the Dashboard

1. **Simple Method - Python HTTP Server:**
   ```bash
   cd frontend
   python -m http.server 8000
   ```
   
   Then open: `http://localhost:8000`

2. **Alternative - Using Live Server (VS Code):**
   - Install "Live Server" extension
   - Right-click on `index.html` → "Open with Live Server"

### Accessing the Dashboard

- **Local Access:** `http://localhost:8000`
- **Network Access:** `http://<your-machine-ip>:8000`

---

## Configuration

### Setting Up Notifications

#### Email Notifications

1. **For Gmail:**
   ```
   1. Enable 2-Factor Authentication
   2. Generate App Password: https://myaccount.google.com/apppasswords
   3. Update .env:
      SENDER_EMAIL=your_email@gmail.com
      SENDER_PASSWORD=your_16_char_app_password
   ```

2. **For Other Email Providers:**
   - Set SMTP_SERVER and SMTP_PORT in .env
   - Use your mail provider's SMTP settings

#### SMS Notifications (Twilio)

1. **Sign up:** https://www.twilio.com
2. **Get credentials:** Account SID, Auth Token, Phone Number
3. **Update .env:**
   ```
   TWILIO_ACCOUNT_SID=your_sid
   TWILIO_AUTH_TOKEN=your_token
   TWILIO_FROM_NUMBER=+1234567890
   ```

### Adding Patients and Caregivers

Use the web dashboard:

1. Click **"➕ Add Patient"**
   - Patient ID: PATIENT_001 (unique)
   - Name: Name of elderly person
   - Age, Room, Contact info

2. Click **"👥 Add Caregiver"**
   - Name of family member/nurse
   - Phone (for SMS)
   - Email (for Email alerts)
   - Priority (1=most urgent)

---

## Testing

### Test 1: System Initialization

```bash
curl -X POST http://localhost:5000/api/init
```

Expected response: `{"message": "System initialized successfully"}`

### Test 2: Get Patients

```bash
curl http://localhost:5000/api/patients
```

### Test 3: Simulate Bed Alert

```bash
curl -X POST http://localhost:5000/api/alert \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PATIENT_001",
    "event_type": "OUT_OF_BED",
    "pressure_value": 100,
    "signal_strength": -60
  }'
```

### Test 4: View Dashboard

Open browser to: `http://localhost:8000`

---

## Troubleshooting

### ESP32/Arduino Issues

**Problem:** Board not detected
- **Solution:** Install CH340 driver: https://www.wemos.cc/en/latest/ch340_driver.html

**Problem:** WiFi connection fails
- **Solution:** Check SSID/password in firmware, ensure 2.4GHz network

**Problem:** Sensor reading 4095 (always max)
- **Solution:** FSR may be damaged, test with multimeter

### Backend Issues

**Problem:** "Address already in use" port 5000
- **Solution:** 
  ```bash
  # Windows
  netstat -ano | findstr :5000
  taskkill /PID <PID> /F
  
  # Mac/Linux
  lsof -i :5000
  kill -9 <PID>
  ```

**Problem:** Database locked error
- **Solution:** 
  ```bash
  rm backend/bed_monitor.db
  python app.py  # Recreates database
  ```

**Problem:** Email/SMS not sending
- **Solution:** Check .env credentials, verify Twilio account has balance

### Frontend Issues

**Problem:** "Cannot connect to backend"
- **Solution:** Ensure backend is running, check API URL in JavaScript

**Problem:** Data not updating
- **Solution:** Check browser console (F12) for errors, refresh cache (Ctrl+Shift+R)

### Network Issues

**Problem:** ESP32 can't reach backend server
- **Solution:** 
  ```bash
  1. Ping backend from ESP32's network
  2. Check firewall allows port 5000
  3. Verify both on same WiFi network
  ```

---

## Production Deployment

For real-world use:

1. **Use HTTPS** - Install SSL certificate
2. **Strong passwords** - Use strong database password
3. **Backups** - Set up automated database backups
4. **Monitoring** - Monitor server CPU/Memory
5. **Alerts** - Test alert system regularly
6. **HIPAA Compliance** (if in medical setting):
   - Encrypt databases
   - Limit access to authorized personnel
   - Maintain audit logs

---

## Next Steps

- ✅ Test the system completely before elderly person uses
- ✅ Train family members on dashboard
- ✅ Configure emergency contact numbers
- ✅ Test alarm system with local authorities if required
- ✅ Keep firmware updated
