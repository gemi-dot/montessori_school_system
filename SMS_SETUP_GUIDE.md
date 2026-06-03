# SMS Notifications Setup Guide

## Overview
This guide walks you through setting up automatic SMS notifications to parents when students scan QR codes for attendance. The system supports multiple SMS gateway providers.

---

## Quick Start - Android HTTP Gateway (Easiest)

Since you mentioned using an **Android SMS Gateway**, here's the fastest setup:

### 1. Install SMS Gateway App on Android Device
Download one of these Android SMS Gateway apps:
- **SMS Gateway HTTP Server** (Play Store)
- **Android SMS Gateway** (Play Store)
- **SMS Relay** (Play Store)

### 2. Get the Gateway URL
After installing the app, it will provide a URL like:
```
http://192.168.1.100:8080/send-sms
http://your_device_ip:9090/api/send
```

### 3. Add to Django Settings
Edit `/Users/macbookpro/montessori_school_system/config/settings.py`:

```python
# SMS Configuration
SMS_ENABLED = True  # Set to True to enable SMS
SMS_PROVIDER = 'http_gateway'  # Using Android SMS Gateway

# HTTP Gateway Configuration
HTTP_GATEWAY_URL = 'http://192.168.1.100:8080/send-sms'  # Replace with your Android device IP
HTTP_GATEWAY_AUTH_KEY = 'your_gateway_password'  # If the app requires authentication
HTTP_GATEWAY_TIMEOUT = 10  # Timeout in seconds
HTTP_GATEWAY_VERIFY_SSL = False  # Set to False for local networks

# Optional: Custom parameters for your specific gateway app
HTTP_GATEWAY_CUSTOM_PARAMS = {
    # Add any extra parameters your gateway app requires
    # Example: 'api_key': 'your_api_key'
}

# School name for SMS messages
SCHOOL_NAME = 'Montessori School'
```

### 4. Test Your Setup
Run this command to test SMS sending:

```bash
python manage.py shell

from core.sms_service import sms_service

# Test sending
result = sms_service.send_attendance_notification(
    student_name="John Doe",
    parents_phone_numbers=["+254712345678"],
    action_type="time_in",
    time_str="08:15",
    classroom="Class A"
)

print(result)
```

---

## Advanced Setup - Cloud SMS Providers

### Option A: Twilio (Recommended for Production)

#### 1. Create Twilio Account
- Go to https://www.twilio.com
- Sign up and get your credentials:
  - Account SID
  - Auth Token
  - Twilio Phone Number (e.g., +1234567890)

#### 2. Install Twilio SDK
```bash
# Activate virtual environment first
source venv/bin/activate

pip install twilio
```

#### 3. Configure Django Settings
```python
# SMS Configuration
SMS_ENABLED = True
SMS_PROVIDER = 'twilio'

# Twilio Configuration
TWILIO_ACCOUNT_SID = 'your_account_sid'
TWILIO_AUTH_TOKEN = 'your_auth_token'
TWILIO_PHONE_NUMBER = '+1234567890'

SCHOOL_NAME = 'Montessori School'
```

#### 4. Set Environment Variables (Recommended)
```bash
export TWILIO_ACCOUNT_SID='your_account_sid'
export TWILIO_AUTH_TOKEN='your_auth_token'
export TWILIO_PHONE_NUMBER='+1234567890'
```

Then update settings.py:
```python
import os

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER')
```

---

### Option B: Africa's Talking (Best for Africa)

#### 1. Create Account
- Go to https://africastalking.com
- Sign up and get API credentials

#### 2. Install SDK
```bash
source venv/activate
pip install africastalking
```

#### 3. Configure Settings
```python
# SMS Configuration
SMS_ENABLED = True
SMS_PROVIDER = 'africastalking'

# Africa's Talking Configuration
AFRICASTALKING_USERNAME = 'your_username'
AFRICASTALKING_API_KEY = 'your_api_key'

SCHOOL_NAME = 'Montessori School'
```

---

### Option C: Nexmo/Vonage

#### 1. Create Account
- Go to https://dashboard.nexmo.com
- Get API Key and API Secret

#### 2. Install SDK
```bash
source venv/activate
pip install vonage
```

#### 3. Configure Settings
```python
# SMS Configuration
SMS_ENABLED = True
SMS_PROVIDER = 'nexmo'

# Nexmo Configuration
NEXMO_API_KEY = 'your_api_key'
NEXMO_API_SECRET = 'your_api_secret'
NEXMO_FROM_NAME = 'School'  # Display name in SMS

SCHOOL_NAME = 'Montessori School'
```

---

## Disable SMS for Testing

To disable SMS notifications without code changes:

```python
# In settings.py
SMS_ENABLED = False  # SMS won't be sent, but code will run without errors
```

---

## Complete Example Settings.py

```python
# ... existing settings ...

# ============= SMS NOTIFICATION SETTINGS =============
SMS_ENABLED = True  # Toggle SMS on/off
SCHOOL_NAME = 'Montessori Academy'

# Choose provider: 'dummy', 'twilio', 'africastalking', 'nexmo', 'http_gateway'
SMS_PROVIDER = 'http_gateway'

# --- HTTP GATEWAY (Android SMS Gateway) ---
HTTP_GATEWAY_URL = 'http://192.168.1.100:8080/send-sms'
HTTP_GATEWAY_AUTH_KEY = 'optional_password'
HTTP_GATEWAY_TIMEOUT = 10
HTTP_GATEWAY_VERIFY_SSL = False
HTTP_GATEWAY_CUSTOM_PARAMS = {}

# --- TWILIO ---
TWILIO_ACCOUNT_SID = None
TWILIO_AUTH_TOKEN = None
TWILIO_PHONE_NUMBER = None

# --- AFRICA'S TALKING ---
AFRICASTALKING_USERNAME = None
AFRICASTALKING_API_KEY = None

# --- NEXMO/VONAGE ---
NEXMO_API_KEY = None
NEXMO_API_SECRET = None
NEXMO_FROM_NAME = 'School'

# ====================================================
```

---

## How It Works

### Data Flow
1. **Student scans QR code** → Scanner page processes the QR code
2. **Backend receives request** → `/attendance/scan/?student_id=...`
3. **Attendance recorded** → Time-in/Time-out saved to database
4. **Parents fetched** → System gets all active parents linked to the student
5. **Phone numbers extracted** → Gets phone numbers from parent profiles
6. **SMS formatted** → Creates message like "Hi! John Doe has checked in at Montessori School at 08:15 (Class: A)"
7. **SMS sent** → Via configured provider (Android gateway, Twilio, etc.)
8. **Response returned** → Scanner page shows SMS status to user

### SMS Message Format
- **Check-in:** "Hi! John Doe has checked in at Montessori School at 08:15 (Class: A)"
- **Check-out:** "Hi! John Doe has checked out from Montessori School at 14:30 (Class: A)"

---

## Troubleshooting

### SMS Not Sending
1. Check if SMS is enabled: `SMS_ENABLED = True` in settings
2. Check if parents have phone numbers in the system
3. Check Django logs: `tail -f /path/to/logs/django.log`
4. Test connection to your gateway

### Android Gateway Not Reachable
```bash
# Test from terminal
curl "http://192.168.1.100:8080/send-sms?phone=%2B254712345678&message=Test"

# From Python
import requests
response = requests.get("http://192.168.1.100:8080/send-sms", 
    params={'phone': '+254712345678', 'message': 'Test'})
print(response.status_code)
```

### Check Logs
```bash
# In Django shell
from django.core.management import call_command
from core.sms_service import sms_service

# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Test
result = sms_service.send_attendance_notification(
    student_name="Test Student",
    parents_phone_numbers=["+254712345678"],
    action_type="time_in"
)
print(result)
```

---

## Managing Parent Phone Numbers

### Adding Parent Phone Numbers (via Admin)
1. Go to Django Admin: `/admin/core/parent/`
2. Edit a parent record
3. Add phone number in format: `+254712345678` or `0712345678`
4. Save

### Validating Phone Numbers
You can add phone number validation in the Parent model:

```python
# In models.py - Parent class
import re

def clean(self):
    if self.phone and not re.match(r'^(\+\d{1,3})?[\d\s\-]{9,}$', self.phone):
        raise ValidationError("Invalid phone number format")
```

---

## Optional: Background Task Queue

For production, consider using Celery to send SMS asynchronously:

```python
# Install Celery
source venv/activate
pip install celery

# Update views.py
from celery import shared_task

@shared_task
def send_sms_async(student_name, phone_numbers, action_type, time_str, classroom):
    return sms_service.send_attendance_notification(
        student_name, phone_numbers, action_type, time_str, classroom
    )

# In mark_attendance view
send_sms_async.delay(
    student.full_name, parent_phones, action, time_str, enrollment.classroom.name
)
```

---

## Security Best Practices

1. **Never commit credentials to git**
   ```bash
   # Use environment variables
   export SMS_PROVIDER=twilio
   export TWILIO_ACCOUNT_SID=your_sid
   export TWILIO_AUTH_TOKEN=your_token
   ```

2. **Keep phone numbers private**
   - Ensure only authorized staff can edit parent info
   - Don't expose phone numbers in API responses

3. **Rate limit SMS sending**
   - Add delays between repeated scans
   - Implement limits per student per day

4. **Use HTTPS** when possible
   - For cloud providers (Twilio, Africa's Talking)
   - For Android gateway on production (VPN/SSL tunnel)

---

## Support

For issues with specific providers:
- **Twilio**: https://www.twilio.com/docs/sms
- **Africa's Talking**: https://africastalking.com/sms/api
- **Nexmo**: https://developer.vonage.com/messaging/sms/overview

For help with your Android SMS Gateway app, check the app's documentation or settings.
