"""
Elderly Bed Fall Detection System - Backend API
Handles sensor data, alerts, and notifications
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import json
import os
from dotenv import load_dotenv
import threading
import time
import hashlib
import secrets

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'bed_monitor.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_SORT_KEYS'] = False

db = SQLAlchemy(app)

# ============ DATABASE MODELS ============

class User(db.Model):
    """User account model for authentication"""
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    role = db.Column(db.String(50), default='caregiver')  # caregiver, medical_staff, family, admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime)
    
    def set_password(self, password):
        """Hash and set password"""
        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        self.password_hash = f"{salt}${password_hash.hex()}"
    
    def check_password(self, password):
        """Verify password"""
        try:
            salt, hash_hex = self.password_hash.split('$')
            password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
            return password_hash.hex() == hash_hex
        except:
            return False
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'role': self.role,
            'phone': self.phone,
            'created_at': self.created_at.isoformat()
        }

class Patient(db.Model):
    """Patient information"""
    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)
    room_number = db.Column(db.String(20))
    emergency_contacts = db.Column(db.JSON)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    image_url = db.Column(db.Text)  # Base64 encoded image or URL
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    events = db.relationship('BedEvent', backref='patient', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.id,
            'name': self.name,
            'age': self.age,
            'room_number': self.room_number,
            'phone': self.phone,
            'email': self.email,
            'image_url': self.image_url,
            'is_active': self.is_active
        }


class BedEvent(db.Model):
    """Bed occupancy events"""
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.String(50), db.ForeignKey('patient.id'), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)  # OUT_OF_BED, BACK_IN_BED, ALARM_TRIGGERED
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    pressure_value = db.Column(db.Integer)
    signal_strength = db.Column(db.Integer)
    alert_sent = db.Column(db.Boolean, default=False)
    severity = db.Column(db.String(20), default='INFO')  # INFO, WARNING, CRITICAL
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'event_type': self.event_type,
            'timestamp': self.timestamp.isoformat(),
            'pressure_value': self.pressure_value,
            'severity': self.severity,
            'alert_sent': self.alert_sent
        }


class Alert(db.Model):
    """Alert history"""
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.String(50), db.ForeignKey('patient.id'), nullable=False)
    alert_type = db.Column(db.String(50), nullable=False)  # EMAIL, SMS, IN_HOUSE_ALARM, PUSH
    contact_info = db.Column(db.String(100))
    message = db.Column(db.Text)
    status = db.Column(db.String(20), default='SENT')  # SENT, FAILED, PENDING
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    response_code = db.Column(db.Integer)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'alert_type': self.alert_type,
            'status': self.status,
            'timestamp': self.timestamp.isoformat(),
            'message': self.message
        }


class Caregiver(db.Model):
    """Caregiver contact information"""
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.String(50), db.ForeignKey('patient.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    relationship = db.Column(db.String(50))  # family, nurse, doctor, etc.
    priority = db.Column(db.Integer, default=1)  # 1=highest priority
    active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'email': self.email,
            'relationship': self.relationship,
            'priority': self.priority
        }


# ============ API ENDPOINTS ============

# ========== PATIENT MANAGEMENT ==========

@app.route('/api/patients', methods=['GET'])
def get_patients():
    """Get all active patients"""
    patients = Patient.query.filter_by(is_active=True).all()
    return jsonify([p.to_dict() for p in patients]), 200


@app.route('/api/patients/<patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Get specific patient details"""
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    return jsonify(patient.to_dict()), 200


@app.route('/api/patients', methods=['POST'])
def create_patient():
    """Create new patient"""
    try:
        data = request.get_json()
        
        if not data or not data.get('id') or not data.get('name'):
            return jsonify({'error': 'Missing required fields: id, name'}), 400
        
        if Patient.query.get(data['id']):
            return jsonify({'error': 'Patient ID already exists'}), 409
        
        patient = Patient(
            id=data['id'],
            name=data['name'],
            age=data.get('age'),
            room_number=data.get('room_number'),
            phone=data.get('phone'),
            email=data.get('email'),
            emergency_contacts=data.get('emergency_contacts', [])
        )
        
        db.session.add(patient)
        db.session.commit()
        
        return jsonify({'message': 'Patient created successfully', 'data': patient.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        print(f'Error creating patient: {str(e)}')
        return jsonify({'error': f'Failed to create patient: {str(e)}'}), 500


@app.route('/api/patients/<patient_id>', methods=['PUT'])
def update_patient(patient_id):
    """Update patient information"""
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    data = request.get_json()
    patient.name = data.get('name', patient.name)
    patient.age = data.get('age', patient.age)
    patient.room_number = data.get('room_number', patient.room_number)
    patient.phone = data.get('phone', patient.phone)
    patient.email = data.get('email', patient.email)
    
    db.session.commit()
    return jsonify({'message': 'Patient updated', 'data': patient.to_dict()}), 200


@app.route('/api/patients/<patient_id>/image', methods=['POST'])
def upload_patient_image(patient_id):
    """Upload patient profile image"""
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    data = request.get_json()
    if not data or not data.get('image_data'):
        return jsonify({'error': 'Missing image_data'}), 400
    
    try:
        # Store the base64 encoded image
        image_data = data.get('image_data')
        
        # Validate it's a valid base64 image (basic check)
        if not image_data.startswith('data:image/'):
            return jsonify({'error': 'Invalid image format'}), 400
        
        patient.image_url = image_data
        db.session.commit()
        
        return jsonify({
            'message': 'Image uploaded successfully',
            'patient_id': patient_id,
            'image_url': patient.image_url[:50] + '...'  # Return truncated for logging
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ========== SENSOR DATA & ALERTS ==========

@app.route('/api/alert', methods=['POST'])
def receive_alert():
    """Receive bed event alert from ESP32"""
    data = request.get_json()
    
    if not data or not data.get('patient_id'):
        return jsonify({'error': 'Missing patient_id'}), 400
    
    patient_id = data['patient_id']
    event_type = data.get('event_type', 'UNKNOWN')
    
    # Check patient exists
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    # Create event record
    event = BedEvent(
        patient_id=patient_id,
        event_type=event_type,
        pressure_value=data.get('pressure_value'),
        signal_strength=data.get('signal_strength'),
        severity='CRITICAL' if event_type == 'OUT_OF_BED' else 'INFO'
    )
    
    db.session.add(event)
    
    # If OUT_OF_BED event, send alerts
    if event_type == 'OUT_OF_BED':
        event.alert_sent = True
        send_alerts_to_caregivers(patient_id, f"ALERT: {patient.name} has gotten out of bed!")
        print(f"🚨 CRITICAL ALERT: Patient {patient.name} is OUT OF BED!")
    
    db.session.commit()
    
    return jsonify({
        'message': 'Alert received and processed',
        'event_id': event.id,
        'actions_taken': ['Audio alarm triggered', 'Notifications sent to caregivers']
    }), 200


@app.route('/api/status', methods=['POST'])
def receive_status():
    """Receive periodic status update from ESP32"""
    data = request.get_json()
    
    if not data or not data.get('patient_id'):
        return jsonify({'error': 'Missing patient_id'}), 400
    
    patient_id = data['patient_id']
    
    # Log status update (for debugging/analytics)
    event = BedEvent(
        patient_id=patient_id,
        event_type='STATUS_UPDATE',
        pressure_value=data.get('pressure_value'),
        signal_strength=data.get('signal_strength'),
        severity='INFO'
    )
    
    db.session.add(event)
    db.session.commit()
    
    return jsonify({'message': 'Status received'}), 200


# ========== EVENT HISTORY ==========

@app.route('/api/events/<patient_id>', methods=['GET'])
def get_events(patient_id):
    """Get bed events for a patient"""
    hours = request.args.get('hours', 24, type=int)
    event_type = request.args.get('type', None)
    
    query = BedEvent.query.filter_by(patient_id=patient_id)
    
    # Filter by time range
    since = datetime.utcnow() - timedelta(hours=hours)
    query = query.filter(BedEvent.timestamp >= since)
    
    # Filter by event type
    if event_type:
        query = query.filter_by(event_type=event_type)
    
    events = query.order_by(BedEvent.id.desc()).all()
    
    return jsonify([e.to_dict() for e in events]), 200


@app.route('/api/events/<patient_id>/summary', methods=['GET'])
def get_event_summary(patient_id):
    """Get summary statistics for patient events"""
    hours = request.args.get('hours', 24, type=int)
    
    since = datetime.utcnow() - timedelta(hours=hours)
    
    total_events = BedEvent.query.filter(
        BedEvent.patient_id == patient_id,
        BedEvent.timestamp >= since
    ).count()
    
    out_of_bed_events = BedEvent.query.filter(
        BedEvent.patient_id == patient_id,
        BedEvent.event_type == 'OUT_OF_BED',
        BedEvent.timestamp >= since
    ).count()
    
    back_in_bed_events = BedEvent.query.filter(
        BedEvent.patient_id == patient_id,
        BedEvent.event_type == 'BACK_IN_BED',
        BedEvent.timestamp >= since
    ).count()
    
    return jsonify({
        'time_period_hours': hours,
        'total_events': total_events,
        'out_of_bed_count': out_of_bed_events,
        'back_in_bed_count': back_in_bed_events,
        'alert_sent_count': out_of_bed_events  # Each out-of-bed triggers alert
    }), 200


# ========== CAREGIVER MANAGEMENT ==========

@app.route('/api/caregivers/<patient_id>', methods=['GET'])
def get_caregivers(patient_id):
    """Get caregivers for a patient"""
    caregivers = Caregiver.query.filter_by(patient_id=patient_id, active=True).all()
    return jsonify([c.to_dict() for c in caregivers]), 200


@app.route('/api/caregivers/<patient_id>', methods=['POST'])
def add_caregiver(patient_id):
    """Add caregiver for patient"""
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    data = request.get_json()
    
    caregiver = Caregiver(
        patient_id=patient_id,
        name=data.get('name'),
        phone=data.get('phone'),
        email=data.get('email'),
        relationship=data.get('relationship'),
        priority=data.get('priority', 1)
    )
    
    db.session.add(caregiver)
    db.session.commit()
    
    return jsonify({'message': 'Caregiver added', 'data': caregiver.to_dict()}), 201


# ========== ALERTS HISTORY ==========

@app.route('/api/alerts/<patient_id>', methods=['GET'])
def get_alerts(patient_id):
    """Get alert history for patient"""
    hours = request.args.get('hours', 24, type=int)
    
    since = datetime.utcnow() - timedelta(hours=hours)
    alerts = Alert.query.filter(
        Alert.patient_id == patient_id,
        Alert.timestamp >= since
    ).order_by(Alert.id.desc()).all()
    
    return jsonify([a.to_dict() for a in alerts]), 200


@app.route('/api/alerts/<patient_id>', methods=['POST'])
def create_alert(patient_id):
    """Create an alert for patient"""
    patient = Patient.query.get(patient_id)
    if not patient:
        return jsonify({'error': 'Patient not found'}), 404
    
    data = request.get_json()
    alert = Alert(
        patient_id=patient_id,
        alert_type=data.get('alert_type', 'EMAIL'),
        status=data.get('status', 'SENT'),
        message=data.get('message'),
        contact_info=data.get('contact_info')
    )
    
    db.session.add(alert)
    db.session.commit()
    
    return jsonify({'message': 'Alert created', 'data': alert.to_dict()}), 201


# ========== HEALTH CHECK ==========

@app.route('/api/health', methods=['GET'])
def health_check():
    """System health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'database': 'connected'
    }), 200


# ========== AUTHENTICATION ==========

@app.route('/api/signup', methods=['POST'])
def signup():
    """Create new user account"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Validate required fields
    required = ['email', 'password', 'first_name', 'last_name', 'role']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    email = data['email'].lower().strip()
    password = data['password']
    
    # Validate email format
    if '@' not in email or '.' not in email:
        return jsonify({'error': 'Invalid email format'}), 400
    
    # Check if user already exists
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 409
    
    # Validate password length
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    
    # Create new user
    user = User(
        email=email,
        first_name=data['first_name'].strip(),
        last_name=data['last_name'].strip(),
        phone=data.get('phone', ''),
        role=data.get('role', 'caregiver').lower()
    )
    user.set_password(password)
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': 'Account created successfully',
        'user': user.to_dict()
    }), 201


@app.route('/api/login', methods=['POST'])
def login():
    """Authenticate user and return session token"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    email = data.get('email', '').lower().strip()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400
    
    # Find user
    user = User.query.filter_by(email=email).first()
    
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    if not user.is_active:
        return jsonify({'error': 'Account is inactive'}), 403
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    # Return user info
    return jsonify({
        'message': 'Login successful',
        'user': {
            'id': user.id,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'full_name': f"{user.first_name} {user.last_name}",
            'role': user.role,
            'phone': user.phone
        }
    }), 200


# ============ ALERT FUNCTIONS ============

def send_alerts_to_caregivers(patient_id, message):
    """Send alerts to all caregivers of a patient via SMS, Email, etc."""
    caregivers = Caregiver.query.filter_by(patient_id=patient_id, active=True).all()
    
    for caregiver in sorted(caregivers, key=lambda x: x.priority):
        # Send SMS
        if caregiver.phone:
            send_sms(caregiver.phone, message)
        
        # Send Email
        if caregiver.email:
            send_email(caregiver.email, "Bed Alert", message)
        
        # Log alert
        alert = Alert(
            patient_id=patient_id,
            alert_type='SMS' if caregiver.phone else 'EMAIL',
            contact_info=caregiver.phone or caregiver.email,
            message=message,
            status='SENT'
        )
        db.session.add(alert)
    
    db.session.commit()


def send_sms(phone, message):
    """Send SMS notification (using Twilio)"""
    try:
        from twilio.rest import Client
        account_sid = os.getenv('TWILIO_ACCOUNT_SID', '')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN', '')
        from_number = os.getenv('TWILIO_FROM_NUMBER', '')
        
        if not account_sid or not auth_token:
            print(f"Twilio not configured. SMS skipped for: {phone}")
            return
        
        client = Client(account_sid, auth_token)
        message_obj = client.messages.create(
            body=message,
            from_=from_number,
            to=phone
        )
        print(f"✅ SMS sent to {phone}: {message_obj.sid}")
    except Exception as e:
        print(f"❌ Failed to send SMS: {str(e)}")


def send_email(email, subject, message):
    """Send email notification"""
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', 587))
        sender_email = os.getenv('SENDER_EMAIL', '')
        sender_password = os.getenv('SENDER_PASSWORD', '')
        
        if not sender_email or not sender_password:
            print(f"Email not configured. Email skipped for: {email}")
            return
        
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = email
        msg['Subject'] = subject
        
        body = f"""
        <html>
          <body>
            <h2>Bed Alert Notification</h2>
            <p>{message}</p>
            <p>Timestamp: {datetime.utcnow().isoformat()}</p>
            <p>Please check on the patient immediately.</p>
          </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
        
        print(f"✅ Email sent to {email}")
    except Exception as e:
        print(f"❌ Failed to send email: {str(e)}")


# ============ INITIALIZATION ============

@app.route('/api/init', methods=['POST'])
def initialize_system():
    """Initialize system with default patient, caregiver, and demo users"""
    # Check if data already exists
    if Patient.query.first():
        return jsonify({'message': 'System already initialized'}), 200
    
    # Create demo users if they don't exist
    demo_users = [
        {'email': 'demo@example.com', 'password': 'demo123', 'first_name': 'Demo', 'last_name': 'Caregiver', 'role': 'caregiver', 'phone': '+1-800-DEMO-1'},
        {'email': 'doctor@example.com', 'password': 'doctor123', 'first_name': 'Dr.', 'last_name': 'Smith', 'role': 'medical_staff', 'phone': '+1-800-DOC-HELP'},
        {'email': 'family@example.com', 'password': 'family123', 'first_name': 'John', 'last_name': 'Doe', 'role': 'family', 'phone': '+1-800-FAM-HELP'}
    ]
    
    for user_data in demo_users:
        if not User.query.filter_by(email=user_data['email']).first():
            user = User(
                email=user_data['email'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                phone=user_data['phone'],
                role=user_data['role']
            )
            user.set_password(user_data['password'])
            db.session.add(user)
    
    # Create default patient
    patient = Patient(
        id='PATIENT_001',
        name='Default Patient',
        age=75,
        room_number='101',
        phone='+1234567890',
        email='patient@example.com'
    )
    
    # Create default caregiver
    caregiver = Caregiver(
        patient_id='PATIENT_001',
        name='Family Member',
        phone='+1987654321',
        email='caregiver@example.com',
        relationship='Family',
        priority=1
    )
    
    db.session.add(patient)
    db.session.add(caregiver)
    db.session.commit()
    
    return jsonify({'message': 'System initialized successfully'}), 201


# ============ ERROR HANDLERS ============

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500


# ============ MAIN ==========

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅ Database initialized")
    
    print("\n" + "="*60)
    print("Elderly Bed Fall Detection System - Backend Server")
    print("="*60)
    print("Starting Flask API server...")
    print("API Address: http://localhost:5000")
    print("Initialize system: POST /api/init")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
