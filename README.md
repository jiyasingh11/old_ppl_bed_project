# 👵 Elderly Bed Fall Detection & Monitoring System

A comprehensive IoT-based safety system that detects when elderly people leave their bed and immediately alerts family members or caregivers through audible alarms and notifications.

## 🎯 Features

- **Real-time Bed Occupancy Monitoring**: Detects when a person gets out of bed
- **Instant Audible Alarm**: Triggers alarms in the house to alert caregivers
- **Mobile/Web Dashboard**: View real-time status and history of bed events
- **Automatic Notifications**: Email and SMS alerts to caregivers
- **Low Power Operation**: Efficient sensor integration for 24/7 monitoring
- **Data Logging**: Complete history of all bed events for medical records

## 📦 System Architecture

```
Hardware (Bed Sensors) 
    ↓
ESP32/Arduino Microcontroller
    ↓
Backend Server (Python)
    ↓
Alert System (Email/SMS/Sound)
    ↓
Web Dashboard & Mobile App
```

## 🛠️ Components

### 1. **Hardware** (`/hardware`)
- ESP32/Arduino firmware
- Pressure mat sensors
- Motion sensors
- Relay controller for alarms

### 2. **Backend** (`/backend`)
- Python REST API
- Sensor data processing
- Alert management
- Database integration

### 3. **Frontend** (`/frontend`)
- Real-time monitoring dashboard
- Event history
- Caregiver notifications

### 4. **Database**
- SQLite (local) / PostgreSQL (cloud)
- Event logging and statistics

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Arduino IDE or PlatformIO
- SQLite3
- Internet connection for notifications

### Installation

1. **Backend Setup**
```bash
cd backend
pip install -r requirements.txt
python app.py
```

2. **Hardware Setup**
- Flash ESP32 with Arduino code (see `/hardware`)
- Connect bed pressure sensors to GPIO pins
- Configure WiFi credentials in hardware config

3. **Frontend Access**
```
Open browser: http://localhost:5000
```

## 📡 How It Works

1. **Detection Phase**
   - Pressure sensors under bed matress detect weight changes
   - Motion sensors detect movement

2. **Transmission Phase**
   - ESP32 sends data to Python backend via MQTT/HTTP
   - Backend processes sensor input in real-time

3. **Alert Phase**
   - Alarm sound triggers immediately in house
   - SMS/Email notifications sent to caregivers
   - Dashboard updated with event info

4. **Logging Phase**
   - Event recorded in database
   - Analytics available in dashboard

## 📱 Configuration

Edit `config.json` to customize:
- Alert delay (default: 5 seconds)
- Alarm volume
- Caregiver contact numbers
- Notification preferences

## 🔐 Security

- HTTPS enabled for data transmission
- Password-protected dashboard
- Encrypted sensor communication
- GDPR compliant data handling

## 📞 Support

For issues or questions, refer to `/docs/TROUBLESHOOTING.md`

## 📄 License

MIT License - See LICENSE file
