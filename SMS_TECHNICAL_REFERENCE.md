# SMS Integration - Technical Reference

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                   QR CODE SCANNER (Frontend)                    │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ 1. Camera captures QR code                               │   │
│  │ 2. Extracts student_id (e.g., "STU001")                 │   │
│  │ 3. Calls: GET /attendance/scan/?student_id=STU001       │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ↓
┌─────────────────────────────────────────────────────────────────┐
│                   DJANGO BACKEND (views.py)                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ mark_attendance() function:                             │   │
│  │ 1. Validates student exists                             │   │
│  │ 2. Gets active school year                              │   │
│  │ 3. Gets student's enrollment                            │   │
│  │ 4. Creates/updates Attendance record                    │   │
│  │ 5. Gets parent phone numbers                            │   │
│  │ 6. Calls SMS service                                    │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ↓
┌─────────────────────────────────────────────────────────────────┐
│              SMS SERVICE (core/sms_service.py)                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ send_attendance_notification():                         │   │
│  │ 1. Format SMS message                                   │   │
│  │ 2. Determine SMS provider                               │   │
│  │ 3. Send via provider API/gateway                        │   │
│  │ 4. Return delivery status                               │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                 ┌────────────────┼────────────────┐
                 ↓                ↓                ↓
        ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
        │  TWILIO      │ │ HTTP GATEWAY │ │ AFRICA'S     │
        │  (Cloud)     │ │ (Android)    │ │ TALKING      │
        │              │ │              │ │              │
        │ API Call     │ │ HTTP GET     │ │ API Call     │
        └──────────────┘ └──────────────┘ └──────────────┘
                 │                ↓                │
                 │       ┌─────────────────┐      │
                 └──────→│  Android Device │←─────┘
                         │  SMS Gateway    │
                         │  + Modem        │
                         └────────┬────────┘
                                  ↓
                    ┌──────────────────────────┐
                    │ Parent's Mobile Phone    │
                    │ ✓ SMS Received           │
                    │ ┌────────────────────┐   │
                    │ │ Hi! John Doe has   │   │
                    │ │ checked in at      │   │
                    │ │ Montessori School  │   │
                    │ │ at 08:15 (Class A) │   │
                    │ └────────────────────┘   │
                    └──────────────────────────┘
```

---

## Data Flow

### Request Path
```
GET /attendance/scan/?student_id=STU001
  └─ Router (urls.py)
    └─ views.mark_attendance(request)
      ├─ Get student by student_id
      ├─ Get active school year
      ├─ Get enrollment for student
      ├─ Create/update attendance record
      ├─ Get parents with phone numbers
      ├─ Call sms_service.send_attendance_notification()
      │  ├─ Format message
      │  ├─ Get SMS provider from settings
      │  ├─ Call provider-specific method
      │  │  └─ _send_http_gateway() for Android
      │  └─ Return result
      └─ Return JSON response
```

### Response Format
```json
{
  "status": "success",
  "message": "Time in recorded successfully.",
  "student": {
    "id": "STU001",
    "name": "John Doe",
    "classroom": "Class A",
    "school_year": "2025-2026"
  },
  "attendance": {
    "date": "2026-05-15",
    "time_in": "08:15:32",
    "time_out": null,
    "created": true,
    "action": "time_in"
  },
  "sms_notification": {
    "status": "success",
    "sent": 2,
    "failed": 0,
    "total": 2,
    "details": [
      {
        "status": "success",
        "message": "SMS sent successfully",
        "phone": "+254712345678",
        "provider": "http_gateway"
      },
      {
        "status": "success",
        "message": "SMS sent successfully",
        "phone": "+254722222222",
        "provider": "http_gateway"
      }
    ]
  }
}
```

---

## Code Examples

### 1. SMS Service Usage (Core Implementation)

```python
# In core/views.py - mark_attendance() function
from .sms_service import sms_service

# Get parents linked to student
parents = student.parents.filter(is_active=True)
parent_phones = [parent.phone for parent in parents if parent.phone]

# Send SMS notification
time_str = current_time.strftime("%H:%M")
sms_result = sms_service.send_attendance_notification(
    student_name=student.full_name,
    parents_phone_numbers=parent_phones,
    action_type=action,  # "time_in" or "time_out"
    time_str=time_str,
    classroom=enrollment.classroom.name
)

# Include SMS result in response
return JsonResponse({
    "status": "success",
    "message": message,
    "sms_notification": sms_result,
    # ... other fields
})
```

### 2. Test SMS Service

```python
# In management command or Django shell
from core.sms_service import sms_service

# Simple test
result = sms_service.send_attendance_notification(
    student_name="John Doe",
    parents_phone_numbers=["+254712345678"],
    action_type="time_in",
    time_str="08:15",
    classroom="Class A"
)

print(result)
# Output: {
#   'status': 'success',
#   'sent': 1,
#   'failed': 0,
#   'total': 1,
#   'details': [...]
# }
```

### 3. Direct HTTP Gateway Call

```python
# Example of what SMS service does internally for Android gateway
import requests

gateway_url = 'http://192.168.1.100:8080/send-sms'
phone = '+254712345678'
message = 'Hi! John Doe has checked in at Montessori School at 08:15 (Class A)'

response = requests.get(
    gateway_url,
    params={'phone': phone, 'message': message},
    timeout=10
)

if response.status_code == 200:
    print("SMS sent successfully!")
else:
    print(f"Error: {response.status_code} - {response.text}")
```

### 4. Settings Configuration Examples

#### Android Gateway
```python
# config/settings.py
SMS_ENABLED = True
SMS_PROVIDER = 'http_gateway'
HTTP_GATEWAY_URL = 'http://192.168.1.100:8080/send-sms'
HTTP_GATEWAY_AUTH_KEY = ''
HTTP_GATEWAY_TIMEOUT = 10
HTTP_GATEWAY_VERIFY_SSL = False
SCHOOL_NAME = 'Montessori School'
```

#### Twilio
```python
# config/settings.py
import os

SMS_ENABLED = True
SMS_PROVIDER = 'twilio'
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', 'AC...')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', 'token...')
TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER', '+1234567890')
SCHOOL_NAME = 'Montessori School'
```

#### Africa's Talking
```python
# config/settings.py
import os

SMS_ENABLED = True
SMS_PROVIDER = 'africastalking'
AFRICASTALKING_USERNAME = os.getenv('AFRICASTALKING_USERNAME', 'username')
AFRICASTALKING_API_KEY = os.getenv('AFRICASTALKING_API_KEY', 'key...')
SCHOOL_NAME = 'Montessori School'
```

---

## Database Relationships

```
Student (one-to-many) ← Parent
  |
  └─ parents (ManyToMany)

Student (one-to-many) → Enrollment
  |
  ├─ student_id
  ├─ classroom
  ├─ school_year
  └─ status: "enrolled"

Enrollment (one-to-many) → Attendance
  |
  ├─ enrollment
  ├─ attendance_date
  ├─ time_in
  ├─ time_out
  ├─ status
  └─ scanned_by (Teacher)

Parent
  ├─ first_name
  ├─ last_name
  ├─ phone ← Used for SMS
  ├─ email
  ├─ is_active
  └─ relationship_type
```

### Query Examples

```python
# Get all active parents for a student
student = Student.objects.get(student_id="STU001")
parents = student.parents.filter(is_active=True)

# Get only parents with phone numbers
parent_phones = [
    parent.phone 
    for parent in parents 
    if parent.phone
]

# Get student's current enrollment
enrollment = Enrollment.objects.get(
    student=student,
    school_year__is_active=True,
    status="enrolled"
)

# Get or create attendance record
attendance, created = Attendance.objects.get_or_create(
    enrollment=enrollment,
    attendance_date=today,
    defaults={'time_in': current_time, 'status': 'present'}
)
```

---

## Provider-Specific Implementation Details

### HTTP Gateway (Android)

**Request Format:**
```
GET http://192.168.1.100:8080/send-sms
  ?phone=+254712345678
  &message=Hi!+John+Doe+has+checked+in
```

**Response:** 
- HTTP 200 if successful
- HTTP 4xx/5xx on error

**Code:**
```python
def _send_http_gateway(self, phone_number: str, message: str) -> Dict:
    gateway_url = getattr(settings, 'HTTP_GATEWAY_URL', None)
    params = {
        'phone': phone_number,
        'message': message,
        'key': getattr(settings, 'HTTP_GATEWAY_AUTH_KEY', ''),
    }
    
    response = requests.get(
        gateway_url,
        params=params,
        timeout=getattr(settings, 'HTTP_GATEWAY_TIMEOUT', 10),
        verify=getattr(settings, 'HTTP_GATEWAY_VERIFY_SSL', True)
    )
    
    if response.status_code == 200:
        return {"status": "success", "message": "SMS sent successfully"}
    else:
        return {"status": "error", "message": f"HTTP {response.status_code}"}
```

### Twilio

**Request Format:**
```python
from twilio.rest import Client

client = Client(account_sid, auth_token)
msg = client.messages.create(
    body="Hi! Message text here",
    from_=twilio_phone_number,
    to="+254712345678"
)
```

**Code:**
```python
def _send_twilio(self, phone_number: str, message: str) -> Dict:
    from twilio.rest import Client
    
    account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
    auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)
    from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', None)
    
    if not all([account_sid, auth_token, from_number]):
        return {"status": "error", "message": "Twilio credentials not configured"}
    
    client = Client(account_sid, auth_token)
    msg = client.messages.create(
        body=message,
        from_=from_number,
        to=phone_number
    )
    
    return {
        "status": "success",
        "message": "SMS sent successfully",
        "message_id": msg.sid
    }
```

---

## Error Handling

### Common Errors and Recovery

```python
# 1. Student not found
try:
    student = Student.objects.get(student_id=student_id, is_active=True)
except Student.DoesNotExist:
    return JsonResponse({"status": "error", "message": "Student not found"}, status=404)

# 2. No active school year
try:
    school_year = SchoolYear.objects.get(is_active=True)
except SchoolYear.DoesNotExist:
    return JsonResponse({"status": "error", "message": "No active school year"}, status=400)

# 3. No enrollment
try:
    enrollment = Enrollment.objects.get(
        student=student,
        school_year=school_year,
        status="enrolled"
    )
except Enrollment.DoesNotExist:
    return JsonResponse({"status": "error", "message": "No active enrollment"}, status=404)

# 4. SMS gateway connection error
try:
    response = requests.get(gateway_url, params=params, timeout=10)
except requests.exceptions.Timeout:
    return {"status": "error", "message": "Gateway timeout"}
except requests.exceptions.ConnectionError:
    return {"status": "error", "message": "Connection error"}
```

---

## Testing Strategy

### Unit Tests

```python
# tests.py
from django.test import TestCase
from core.sms_service import sms_service

class SMSServiceTest(TestCase):
    
    def test_send_notification_dummy_provider(self):
        result = sms_service.send_attendance_notification(
            student_name="Test Student",
            parents_phone_numbers=["+254712345678"],
            action_type="time_in",
            time_str="08:15",
            classroom="Class A"
        )
        self.assertEqual(result['status'], 'success')
    
    def test_send_with_multiple_parents(self):
        result = sms_service.send_attendance_notification(
            student_name="Test Student",
            parents_phone_numbers=[
                "+254712345678",
                "+254722222222"
            ],
            action_type="time_in"
        )
        self.assertEqual(result['total'], 2)
```

### Integration Tests

```bash
# Test real Android gateway
python manage.py test_sms --phone "+254712345678"

# Test with real parents
python manage.py test_sms --with-parents

# Full QR code scanning test
# 1. Go to scanner page
# 2. Scan actual QR code
# 3. Verify SMS received on parent phone
```

---

## Logging and Monitoring

### Enable SMS Logging

```python
# In settings.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'sms.log',
        },
    },
    'loggers': {
        'core.sms_service': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
```

### Check Logs

```bash
# View SMS logs
tail -f sms.log

# Search for errors
grep "error\|ERROR\|Exception" sms.log

# Monitor in real-time
watch tail -f sms.log
```

### Log Output Examples

```
[2026-05-15 08:15:32] SMS sent via HTTP Gateway to +254712345678
[2026-05-15 08:15:33] SMS sent via HTTP Gateway to +254722222222
[2026-05-15 08:20:45] SMS failed: Connection timeout
[2026-05-15 08:21:00] Twilio error: Authentication failed
```

---

## Performance Considerations

### Optimization Tips

1. **Batch Parent Queries**
   ```python
   # Good - single query
   parents = student.parents.filter(is_active=True)
   
   # Bad - multiple queries
   for parent in student.parents.all():
       if parent.is_active:
           # ...
   ```

2. **Cache Parent Phone Numbers**
   ```python
   from django.views.decorators.cache import cache_page
   
   # Cache for 1 minute
   @cache_page(60)
   def mark_attendance(request):
       # ...
   ```

3. **Async SMS Sending (Optional)**
   ```python
   # Using Celery for background processing
   from celery import shared_task
   
   @shared_task
   def send_sms_async(student_name, phone_numbers, action):
       return sms_service.send_attendance_notification(
           student_name, phone_numbers, action
       )
   
   # In view:
   send_sms_async.delay(student.full_name, parent_phones, action)
   ```

---

## Security Best Practices

1. **Store Credentials in Environment**
   ```python
   import os
   TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
   TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
   ```

2. **Validate Phone Numbers**
   ```python
   import re
   def validate_phone(phone):
       pattern = r'^(\+\d{1,3})?[\d\s\-]{9,}$'
       return bool(re.match(pattern, phone))
   ```

3. **Rate Limiting**
   ```python
   from django.views.decorators.cache import cache_key_prefix
   from django_ratelimit.decorators import ratelimit
   
   @ratelimit(key='user', rate='30/m')
   def mark_attendance(request):
       # Max 30 scans per minute per user
       pass
   ```

4. **Log Sensitive Data Carefully**
   ```python
   # DON'T log full phone numbers in production
   logger.info(f"SMS sent to {phone_number[-4:]}")  # Only last 4 digits
   
   # DON'T log credentials
   # logger.info(TWILIO_AUTH_TOKEN)  # NEVER!
   ```

---

## Troubleshooting Guide

### Debug Checklist

```python
# In Django shell - diagnose SMS issues

from django.conf import settings
from core.models import Student, Parent
from core.sms_service import sms_service

# 1. Check settings
print("SMS_ENABLED:", settings.SMS_ENABLED)
print("SMS_PROVIDER:", settings.SMS_PROVIDER)
print("HTTP_GATEWAY_URL:", settings.HTTP_GATEWAY_URL)

# 2. Check students and parents
student = Student.objects.first()
print("Student:", student)

parents = student.parents.filter(is_active=True)
print("Parents:", parents.count())

for parent in parents:
    print(f"  - {parent.first_name} {parent.last_name}: {parent.phone}")

# 3. Test SMS service
result = sms_service.send_attendance_notification(
    student_name=student.full_name,
    parents_phone_numbers=[p.phone for p in parents if p.phone],
    action_type="time_in",
    time_str="08:15"
)

print("Result:", result)
```

---

## Future Enhancements

Potential improvements to the SMS system:

1. **Message Templates** - Customizable SMS messages
2. **Multi-language** - SMS in different languages
3. **Retry Logic** - Automatic retries for failed SMS
4. **Analytics** - Track SMS delivery rates and statistics
5. **Two-way SMS** - Parents reply to confirm check-in
6. **Bulk SMS** - Send SMS for entire class at once
7. **SMS Archive** - Store history of all SMS sent
8. **WhatsApp** - Send notifications via WhatsApp instead
9. **Email Fallback** - Send email if SMS fails
10. **Notification Preferences** - Let parents choose notification method

---

**End of Technical Reference**

For more information, see:
- `SMS_IMPLEMENTATION_GUIDE.md`
- `SMS_SETUP_GUIDE.md`
- `core/sms_service.py` (source code)
- `core/views.py` (implementation)
