import requests
from datetime import datetime

BASE_URL = 'http://localhost:5000/api'

# Add multiple alert notifications for the patient
alerts_to_add = [
    {
        'alert_type': 'EMAIL',
        'status': 'SENT',
        'message': 'Patient out of bed alert sent to primary caregiver - John Smith detected out of bed'
    },
    {
        'alert_type': 'SMS',
        'status': 'SENT',
        'message': 'URGENT: Room 205 - Patient out of bed detected'
    },
    {
        'alert_type': 'IN_HOUSE_ALARM',
        'status': 'SENT',
        'message': 'System alarm activated - Bed occupancy alert triggered'
    }
]

print('Adding sample alerts for PATIENT_002...')
for alert in alerts_to_add:
    try:
        resp = requests.post(f'{BASE_URL}/alerts/PATIENT_002', json=alert)
        print(f'✓ {alert["alert_type"]}: {resp.status_code}')
    except Exception as e:
        print(f'✗ Error: {str(e)}')

print('\nSample data ready!')
print('=====================================')
print('Patient: John Smith (Room 205)')
print('Status: ⚠️ OUT OF BED (blinking red)')
print('Alerts: 3 notifications sent')
print('=====================================')
