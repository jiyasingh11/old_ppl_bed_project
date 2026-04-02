"""
Test Suite for Elderly Bed Monitoring System

Run with: python test_system.py
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:5000/api"

class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_test(name):
    print(f"\n{Colors.BOLD}{Colors.OKBLUE}🧪 Testing: {name}{Colors.ENDC}")

def print_pass(msg):
    print(f"{Colors.OKGREEN}✓ {msg}{Colors.ENDC}")

def print_fail(msg):
    print(f"{Colors.FAIL}✗ {msg}{Colors.ENDC}")

def print_info(msg):
    print(f"{Colors.OKCYAN}ℹ {msg}{Colors.ENDC}")

def test_health_check():
    """Test API health check"""
    print_test("API Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print_pass(f"Health check passed: {response.json()['status']}")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Could not connect to backend: {str(e)}")
        print_info("Make sure backend is running: python app.py")
        return False

def test_system_init():
    """Initialize system"""
    print_test("System Initialization")
    try:
        response = requests.post(f"{BASE_URL}/init", timeout=5)
        if response.status_code in [200, 201]:
            print_pass("System initialized successfully")
            return True
        else:
            print_info(f"Status: {response.status_code} (may already be initialized)")
            return True
    except Exception as e:
        print_fail(f"Error: {str(e)}")
        return False

def test_get_patients():
    """Get all patients"""
    print_test("Get Patients")
    try:
        response = requests.get(f"{BASE_URL}/patients", timeout=5)
        if response.status_code == 200:
            patients = response.json()
            print_pass(f"Retrieved {len(patients)} patient(s)")
            for patient in patients:
                print_info(f"  - {patient['name']} (ID: {patient['id']})")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Error: {str(e)}")
        return False

def test_create_patient():
    """Create new patient"""
    print_test("Create Patient")
    patient_data = {
        "id": f"TEST_PATIENT_{int(time.time())}",
        "name": "Test Patient",
        "age": 75,
        "room_number": "999",
        "phone": "+1234567890",
        "email": "test@example.com"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/patients", json=patient_data, timeout=5)
        if response.status_code == 201:
            print_pass(f"Patient created: {patient_data['id']}")
            return patient_data['id']
        elif response.status_code == 409:
            print_info("Patient already exists (will reuse)")
            return patient_data['id']
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return None
    except Exception as e:
        print_fail(f"Error: {str(e)}")
        return None

def test_send_alert(patient_id):
    """Send test alert"""
    print_test("Send Bed Alert")
    alert_data = {
        "patient_id": patient_id,
        "event_type": "OUT_OF_BED",
        "pressure_value": 250,
        "signal_strength": -65
    }
    
    try:
        response = requests.post(f"{BASE_URL}/alert", json=alert_data, timeout=5)
        if response.status_code == 200:
            result = response.json()
            print_pass(f"Alert processed: {result.get('message')}")
            print_info(f"  Actions: {result.get('actions_taken', [])}")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Error: {str(e)}")
        return False

def test_get_events(patient_id):
    """Get patient events"""
    print_test("Get Patient Events")
    try:
        response = requests.get(f"{BASE_URL}/events/{patient_id}", timeout=5)
        if response.status_code == 200:
            events = response.json()
            print_pass(f"Retrieved {len(events)} event(s)")
            for event in events[:3]:  # Show first 3
                print_info(f"  - {event['event_type']} at {event['timestamp']}")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Error: {str(e)}")
        return False

def test_get_summary(patient_id):
    """Get event summary"""
    print_test("Get Event Summary")
    try:
        response = requests.get(f"{BASE_URL}/events/{patient_id}/summary?hours=24", timeout=5)
        if response.status_code == 200:
            summary = response.json()
            print_pass("Summary retrieved:")
            print_info(f"  Total events: {summary['total_events']}")
            print_info(f"  Out of bed: {summary['out_of_bed_count']}")
            print_info(f"  Back in bed: {summary['back_in_bed_count']}")
            print_info(f"  Alerts sent: {summary['alert_sent_count']}")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Error: {str(e)}")
        return False

def test_add_caregiver(patient_id):
    """Add caregiver"""
    print_test("Add Caregiver")
    caregiver_data = {
        "name": "Test Caregiver",
        "phone": "+1555555555",
        "email": "caregiver@example.com",
        "relationship": "Family",
        "priority": 1
    }
    
    try:
        response = requests.post(f"{BASE_URL}/caregivers/{patient_id}", json=caregiver_data, timeout=5)
        if response.status_code == 201:
            print_pass(f"Caregiver added: {caregiver_data['name']}")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Error: {str(e)}")
        return False

def test_get_caregivers(patient_id):
    """Get patient caregivers"""
    print_test("Get Caregivers")
    try:
        response = requests.get(f"{BASE_URL}/caregivers/{patient_id}", timeout=5)
        if response.status_code == 200:
            caregivers = response.json()
            print_pass(f"Retrieved {len(caregivers)} caregiver(s)")
            for cg in caregivers:
                print_info(f"  - {cg['name']} ({cg['relationship']})")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Error: {str(e)}")
        return False

def test_get_alerts(patient_id):
    """Get alert history"""
    print_test("Get Alert History")
    try:
        response = requests.get(f"{BASE_URL}/alerts/{patient_id}", timeout=5)
        if response.status_code == 200:
            alerts = response.json()
            print_pass(f"Retrieved {len(alerts)} alert(s)")
            if alerts:
                for alert in alerts[:2]:  # Show first 2
                    print_info(f"  - {alert['alert_type']} ({alert['status']})")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Error: {str(e)}")
        return False

def run_all_tests():
    """Run complete test suite"""
    print(f"\n{Colors.BOLD}{Colors.HEADER}")
    print("╔══════════════════════════════════════════════════════╗")
    print("║   Elderly Bed Monitoring System - Test Suite        ║")
    print("╚══════════════════════════════════════════════════════╝")
    print(f"{Colors.ENDC}")
    
    print_info(f"Backend URL: {BASE_URL}")
    print_info(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Connectivity test
    if not test_health_check():
        print(f"\n{Colors.FAIL}{Colors.BOLD}❌ Backend is not running. Stopping tests.{Colors.ENDC}")
        return
    
    # Initialize
    test_system_init()
    
    # Patient tests
    test_get_patients()
    patient_id = test_create_patient()
    
    if not patient_id:
        print(f"\n{Colors.FAIL}Failed to create patient. Stopping tests.{Colors.ENDC}")
        return
    
    # Alert tests
    test_send_alert(patient_id)
    time.sleep(1)  # Wait for processing
    test_get_events(patient_id)
    test_get_summary(patient_id)
    
    # Caregiver tests
    test_add_caregiver(patient_id)
    test_get_caregivers(patient_id)
    
    # Alert history
    test_get_alerts(patient_id)
    
    # Summary
    print(f"\n{Colors.BOLD}{Colors.OKGREEN}")
    print("═" * 55)
    print("✅ All tests completed!")
    print("═" * 55)
    print(f"{Colors.ENDC}")
    
    print(f"\n{Colors.OKCYAN}Next steps:{Colors.ENDC}")
    print(f"1. Open frontend: http://localhost:8000")
    print(f"2. View patient: {patient_id}")
    print(f"3. Send more alerts to test")
    print(f"4. Configure notifications in .env")

if __name__ == "__main__":
    run_all_tests()
