# 🏥 Elderly Bed Monitoring System - Demo Credentials

## 📍 System Access

### **Frontend Links:**
- **Login Page:** http://localhost:8000/login.html
- **Dashboard:** http://localhost:8000/index.html (after login)

### **Backend API:**
- **Base URL:** http://localhost:5000/api
- **Status:** http://localhost:5000/api/health

---

## 👤 Demo User Accounts

### **1. Caregiver Account**
```
Email:    demo@example.com
Password: demo123
Role:     Caregiver
Phone:    +1-800-DEMO-1
```

### **2. Medical Staff Account**
```
Email:    doctor@example.com
Password: doctor123
Role:     Medical Staff
Phone:    +1-800-DOC-HELP
```

### **3. Family Member Account**
```
Email:    family@example.com
Password: family123
Role:     Family
Phone:    +1-800-FAM-HELP
```

---

## 🚀 How to Test the System

### **Step 1: Initial Setup**
1. First time accessing the system, it initializes automatically
2. Demo users and patient data are created

### **Step 2: Login**
1. Open http://localhost:8000/login.html
2. Click on "Login" tab
3. Use any demo account credentials above
4. Click "Login" button
5. You'll be redirected to the dashboard

### **Step 3: Create New Account**
1. Open http://localhost:8000/login.html
2. Click on "Create Account" tab
3. Fill in:
   - First Name
   - Last Name
   - Email (must be unique)
   - Phone Number
   - Select Role (Caregiver, Medical Staff, Family Member, Administrator)
   - Password (min 6 characters)
   - Confirm Password
   - Accept Terms & Conditions
4. Click "Create Account"
5. New account will be created and you'll be logged in

### **Step 4: Dashboard Features**
Once logged in, you can:
- ✅ View patient information (Default Patient in Room 101)
- ✅ Check bed status (IN BED / OUT OF BED)
- ✅ View event history
- ✅ See alert logs
- ✅ View caregiver contacts
- ✅ Add new patients
- ✅ Add caregivers for patients
- ✅ Logout from top-right button

---

## 🧪 API Endpoints (for testing)

### **Authentication**

**Login:**
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "password": "demo123"
  }'
```

**Signup:**
```bash
curl -X POST http://localhost:5000/api/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "password": "password123",
    "first_name": "John",
    "last_name": "Smith",
    "role": "caregiver",
    "phone": "+1-800-NEW-USER"
  }'
```

### **Patients**

**Get all patients:**
```bash
GET http://localhost:5000/api/patients
```

**Get specific patient:**
```bash
GET http://localhost:5000/api/patients/PATIENT_001
```

**Create new patient:**
```bash
curl -X POST http://localhost:5000/api/patients \
  -H "Content-Type: application/json" \
  -d '{
    "id": "PATIENT_002",
    "name": "John Doe",
    "age": 80,
    "room_number": "102",
    "phone": "+1-999-9999",
    "email": "patient@example.com"
  }'
```

### **Events & Alerts**

**Get patient events:**
```bash
GET http://localhost:5000/api/events/PATIENT_001?hours=24
```

**Simulate bed alert:**
```bash
curl -X POST http://localhost:5000/api/alert \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PATIENT_001",
    "event_type": "OUT_OF_BED",
    "pressure_value": 100,
    "signal_strength": 85
  }'
```

**Get alerts for patient:**
```bash
GET http://localhost:5000/api/alerts/PATIENT_001?hours=24
```

### **Health Check**

```bash
GET http://localhost:5000/api/health
```

---

## 📝 Test Scenarios

### **Scenario 1: Normal Login Flow**
1. Open login page
2. Use `demo@example.com` / `demo123`
3. Verify dashboard loads with user info displayed
4. Check "Logout" button appears in top-right

### **Scenario 2: Account Creation**
1. Go to "Create Account" tab
2. Fill all fields with unique email
3. Account created and auto-logged in
4. Verify new user appears in dashboard

### **Scenario 3: Logout Flow**
1. Click "Logout" button in dashboard
2. Confirm logout dialog
3. Redirected back to login page
4. Verify login page shows empty form

### **Scenario 4: Invalid Credentials**
1. Try login with wrong password
2. Should see error: "Invalid email or password"
3. Try login with non-existent email
4. Should see same error message

### **Scenario 5: Email Already Registered**
1. Try to create account with existing email (demo@example.com)
2. Should see error: "Email already registered"

---

## 🔧 Troubleshooting

### **Issue: "Cannot connect to localhost:8000"**
- **Solution:** Ensure frontend server is running: `python -m http.server 8000` in `frontend/` directory

### **Issue: "Cannot connect to localhost:5000"**
- **Solution:** Ensure backend server is running: `python app.py` in `backend/` directory

### **Issue: "Invalid email or password" on valid credentials**
- **Solution:** Make sure system was initialized by visiting POST `/api/init` endpoint or restarting backend

### **Issue: Login works but dashboard shows "Disconnected"**
- **Solution:** Check browser console for errors. Verify both frontend and backend ports are open.

### **Issue: Changes not reflecting in frontend**
- **Solution:** Try clearing browser cache (Ctrl+Shift+Delete) and refresh page

---

## 📱 Default Patient Info

**Patient ID:** PATIENT_001  
**Name:** Default Patient  
**Age:** 75  
**Room:** 101  
**Phone:** +1234567890  
**Email:** patient@example.com  

**Primary Caregiver:**  
**Name:** Family Member  
**Phone:** +1987654321  
**Email:** caregiver@example.com  
**Relationship:** Family  
**Priority:** 1 (Highest)  

---

## 🎯 Next Steps

1. **Test with Real Hardware**
   - Upload `bed_sensor_firmware.ino` to ESP32
   - Configure WiFi SSID/password in firmware
   - Update backend API URL to your server IP
   - Test with actual pressure sensors

2. **Configure Notifications**
   - Set Twilio credentials in `.env` for SMS alerts
   - Configure SMTP for email notifications
   - Test alert delivery

3. **Production Deployment**
   - Use a production WSGI server (Gunicorn, uWSGI)
   - Deploy on cloud platform (Azure, AWS, etc.)
   - Configure SSL/TLS for HTTPS
   - Set up database backups

---

## 📞 Support

For issues or questions, check the main README.md in the project root directory.

Enjoy your Elderly Care Monitoring System! 🎉
