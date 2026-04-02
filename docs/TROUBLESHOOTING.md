# 🔧 Troubleshooting Guide

## Common Issues and Solutions

### 1. System Won't Detect Person Getting Out of Bed

**Symptoms:**
- No alerts triggered when person gets up
- Pressure sensor readings fluctuate

**Solutions:**

a) **Check sensor calibration:**
```cpp
// Open Serial Monitor and check pressure readings
Serial.println(analogRead(BED_PRESSURE_PIN));
```

- Values should drop significantly when person gets up
- Threshold might need adjustment (default: 300)

b) **Verify sensor placement:**
- Ensure weight is distributed evenly on sensors
- Sensors should be under mattress, not frame
- Test with manual weight application

c) **Check sensor connections:**
- Verify wiring to GPIO 34 is secure
- No loose connections or frayed wires
- Test with multimeter if doubt (should show 0-4095 Ohms change)

---

### 2. False Alarms Triggering Too Often

**Symptoms:**
- Alarm triggers when person is still in bed
- Multiple alerts for one event

**Solutions:**

a) **Increase debounce time:**
```cpp
// In firmware, increase from 2000ms to 3000ms-5000ms
const unsigned long DEBOUNCE_TIME = 5000;
```

b) **Adjust pressure threshold:**
```cpp
// If threshold too low, increase it
const int PRESSURE_THRESHOLD = 400;  // Was 300, now 400
```

c) **Check for sensor interference:**
- Remove other electronic devices near bed
- Check for static electricity issues
- Ensure power supply is stable

---

### 3. Alarm Not Triggering in House

**Symptoms:**
- Backend receives alert but no sound
- Relay isn't activating

**Solutions:**

a) **Test relay directly:**
```cpp
// Add test code to Arduino
digitalWrite(HOUSE_ALARM_RELAY_PIN, HIGH);  // Should click
delay(1000);
digitalWrite(HOUSE_ALARM_RELAY_PIN, LOW);
```

b) **Check relay wiring:**
- Verify relay IN pin connected to GPIO 33
- Check relay power supply (should be 5V)
- Test relay with multimeter

c) **Verify alarm device:**
- Connect alarm directly to battery to test
- If alarm doesn't work, replace it
- Check alarm switch is in ON position

---

### 4. WiFi Connection Drops Frequently

**Symptoms:**
- ESP32 keeps disconnecting from WiFi
- "WiFi Not Connected" messages in Serial Monitor

**Solutions:**

a) **Check signal strength:**
- Move WiFi router closer to bedroom
- Check for walls/obstacles blocking signal
- Switch to 5GHz band if available (may not be supported)

b) **Power supply issue:**
- Use quality 5V power supply (at least 2A)
- Add capacitor near power input
- Check for voltage drops

c) **Router issues:**
- Restart WiFi router
- Update router firmware
- Check for WiFi interference (microwaves, cordless phones)

d) **Code adjustment:**
```cpp
// Add WiFi reconnection in loop()
if (WiFi.status() != WL_CONNECTED) {
    connectToWiFi();
}
```

---

### 5. Backend Server Won't Start

**Symptoms:**
- Error when running `python app.py`
- Port 5000 in use

**Solutions:**

a) **Port already in use:**
```bash
# Check what's using port 5000
netstat -ano | findstr :5000

# Kill the process
taskkill /PID <PID> /F

# Or use different port
# Edit app.py: app.run(port=5001)
```

b) **Missing dependencies:**
```bash
pip install -r requirements.txt

# If specific package fails:
pip install Flask==2.3.3 --force-reinstall
```

c) **Database permission issue:**
```bash
# Delete old database and restart
rm backend/bed_monitor.db
python app.py
```

---

### 6. Notifications (Email/SMS) Not Sending

**Symptoms:**
- Alert received but no email/SMS sent
- Backend shows error in logs

**Solutions:**

a) **Email configuration:**
```
1. Check .env has correct SMTP settings
2. For Gmail: Use 16-char App Password, not regular password
3. Allow "Less secure apps" if not using App Password
4. Check email address is correct
```

b) **SMS (Twilio) configuration:**
```
1. Verify TWILIO_ACCOUNT_SID is correct
2. Check TWILIO_AUTH_TOKEN not expired
3. Ensure Twilio account has balance
4. Verify phone number format: +1XXXXXXXXXX
```

c) **Firewall blocking:**
```bash
# Test if smtp/email port is open
telnet smtp.gmail.com 587

# If blocked, contact network admin
```

d) **Debug email sending:**
```python
# Add to app.py temporarily
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

### 7. Dashboard Shows "Disconnected"

**Symptoms:**
- Dashboard system status shows red
- Data not loading

**Solutions:**

a) **Backend not running:**
```bash
# Check if backend is running
curl http://localhost:5000/api/health

# If not, start it:
python app.py
```

b) **Frontend CORS issue:**
- Check browser console (F12) for errors
- Verify backend CORS is enabled (it is, in app.py)
- Clear browser cache: Ctrl+Shift+Delete

c) **Network/firewall blocking:**
```bash
# Test backend from another machine
curl http://<machine-ip>:5000/api/health
```

---

### 8. ESP32 Not Sending Data to Backend

**Symptoms:**
- Serial Monitor shows sending but backend not receiving
- No new events in dashboard

**Solutions:**

a) **Check backend URL:**
```cpp
// Verify in firmware:
const char* BACKEND_URL = "http://192.168.1.100:5000/api";
// Should match your actual server IP
```

b) **Test connectivity:**
```bash
# From ESP32's network, test:
ping 192.168.1.100

# From backend machine:
curl http://192.168.1.100:5000/api/patients
```

c) **Firewall blocking port 5000:**
```bash
# Windows Firewall: Add exception for port 5000
# OR: Disable firewall for testing (not production!)
```

d) **JSON payload issue:**
```cpp
// Ensure JSON is valid - add debug logging:
serializeJson(doc, Serial);  // Print JSON being sent
```

---

### 9. Sensor Readings Inconsistent

**Symptoms:**
- Pressure readings vary wildly
- Can't determine reliable threshold

**Solutions:**

a) **Sensor calibration:**
```cpp
// Create calibration routine
void calibrateSensor() {
    Serial.println("Place weight on bed...");
    delay(3000);
    int weightedValue = analogRead(BED_PRESSURE_PIN);
    Serial.print("Weighted value: ");
    Serial.println(weightedValue);
    
    Serial.println("Remove weight...");
    delay(3000);
    int emptyValue = analogRead(BED_PRESSURE_PIN);
    Serial.print("Empty value: ");
    Serial.println(emptyValue);
}
```

b) **Use averaging:**
```cpp
// Smooth sensor readings
int sensorSum = 0;
for (int i = 0; i < 10; i++) {
    sensorSum += analogRead(BED_PRESSURE_PIN);
    delay(10);
}
int averageReading = sensorSum / 10;
```

c) **Replace faulty sensor:**
- If readings still inconsistent, sensor may be damaged
- Test with multimeter
- Replace if resistance doesn't change

---

### 10. Battery Draining Quickly (if using battery backup)

**Symptoms:**
- System stops working after few hours
- Battery depleted

**Solutions:**

a) **Check power consumption:**
```cpp
// Reduce WiFi polling time
// Increase sleep intervals
// Use deep sleep when not needed
```

b) **Use larger battery:**
- 5000mAh minimum for 24-hour operation
- Consider external power outlet as primary

c) **Optimize code:**
```cpp
// Reduce radio usage
// Use MQTT instead of HTTP for frequent updates
// Turn off unused sensors
```

---

## Getting Help

If issue persists:

1. **Check logs:**
   - Backend: Look in terminal output
   - Frontend: Browser console (F12)
   - Arduino: Serial Monitor (Ctrl+Shift+M)

2. **Share diagnostics:**
   - Serial Monitor output
   - Backend log messages
   - Browser console errors
   - Network configuration

3. **Test connectivity:**
   ```bash
   # Test each component
   ping <ESP32-IP>
   curl http://localhost:5000/api/health
   # Check firewall settings
   ```

---

## Emergency Override Procedure

If system fails:

1. **Manual alarm activation:**
   - Locate buzzer/relay
   - Apply 5V directly to test
   - If it works, wiring issue
   - If it doesn't, hardware failure

2. **Manual notification:**
   - Call family members/caregiver directly
   - Use phone to contact emergency services

3. **Reset system:**
   - Power cycle ESP32
   - Restart backend server
   - Refresh dashboard

---

## Maintenance Schedule

For reliable operation:

- **Weekly:** Test full alert flow (get out of bed, verify alerts)
- **Monthly:** Check sensor calibration, battery levels
- **Quarterly:** Update firmware, test notifications
- **Annually:** Replace batteries, inspect wiring
