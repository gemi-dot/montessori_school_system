# SMS Notifications Implementation - Installation & Usage Guide

## 📋 What Was Added

Your Montessori School system now supports **automatic SMS notifications to parents** when students scan QR codes for attendance tracking.

### Files Created/Modified:
- ✅ `core/sms_service.py` - SMS service with support for multiple providers
- ✅ `core/views.py` - Updated to send SMS on attendance scan
- ✅ `core/management/commands/test_sms.py` - Testing command
- ✅ `SMS_SETUP_GUIDE.md` - Complete setup guide
- ✅ `SMS_SETTINGS_TEMPLATE.py` - Settings configuration template
- ✅ `ANDROID_GATEWAY_SETUP.md` - Android setup guide (recommended for your use case)

---

## 🚀 Quick Start (Android SMS Gateway)

Since you're using an Android SMS gateway, here's the fastest way to get started:

### 1. Install SMS Gateway App
Download from Google Play Store:
- **SMS Gateway HTTP Server** (recommended - free & simple)
- Or: Android SMS Gateway, SMS Relay

### 2. Get Gateway URL
1. Open the app on your Android device
2. Click "Start" or "Enable"  
3. Note the URL shown (e.g., `http://192.168.1.100:8080`)

### 3. Find Your Android Device IP
- Go to Android Settings → Wi-Fi → Connected Network → IP Address
- Or run on your computer: `arp -a` (Windows) or `arp -a` (Mac/Linux)
- Or check your router's connected devices

### 4. Configure Django
Edit `config/settings.py` and add:

```python
# SMS Configuration
SMS_ENABLED = True
SMS_PROVIDER = 'http_gateway'

# Android SMS Gateway Settings (Your Device IP)
HTTP_GATEWAY_URL = 'http://192.168.1.100:8080/send-sms'  # ← CHANGE THIS IP
HTTP_GATEWAY_AUTH_KEY = ''
HTTP_GATEWAY_TIMEOUT = 10
HTTP_GATEWAY_VERIFY_SSL = False
HTTP_GATEWAY_CUSTOM_PARAMS = {}

# School info for messages
SCHOOL_NAME = 'Montessori School'
```

### 5. Test It
```bash
cd /Users/macbookpro/montessori_school_system
source venv/bin/activate

# Run the test command
python manage.py test_sms

# Or test with a specific number
python manage.py test_sms --phone "+254712345678"
```

### 6. Done! 🎉
SMS will now be sent automatically when students scan QR codes!

---

## 📱 Supported SMS Providers

The system supports these SMS gateways:

| Provider | Setup | Cost | Best For |
|----------|-------|------|----------|
| **HTTP Gateway (Android)** | Easy ⭐ | Free | Local networks, testing |
| **Twilio** | Medium | Pay-as-you-go | Production, global |
| **Africa's Talking** | Medium | Pay-as-you-go | Africa |
| **Nexmo/Vonage** | Medium | Pay-as-you-go | Global |

---

## 🔧 How It Works

### Attendance Scanning Flow
```
1. Student scans QR code
                ↓
2. QR scanner app processes code
                ↓
3. Backend receives: /attendance/scan/?student_id=ABC123
                ↓
4. System records attendance (time in/out)
                ↓
5. Gets parent phone numbers from database
                ↓
6. Sends SMS: "Hi! John Doe checked in at Montessori School at 08:15 (Class A)"
                ↓
7. Response shown on scanner page
```

### SMS Message Format
**Check-in:** "Hi! John Doe has checked in at Montessori School at 08:15 (Class A)"
**Check-out:** "Hi! John Doe has checked out from Montessori School at 14:30 (Class A)"

---

## 📝 Managing Parent Phone Numbers

Parents need phone numbers in the database for SMS to work:

### Via Django Admin
1. Go to http://yourdomain/admin/core/parent/
2. Click on a parent to edit
3. Add phone number: `+254712345678` or `0712345678`
4. Save

### Via Student Detail  
1. Go to student detail page
2. Click "Edit Parents"
3. Add phone numbers

---

## 🧪 Testing

### Test SMS Service Directly
```bash
python manage.py shell
```

```python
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
# Output: {'status': 'success', 'sent': 1, 'failed': 0, 'total': 1, ...}
```

### Test with Real Parents
```bash
python manage.py test_sms --with-parents
```

### Test with Custom Numbers
```bash
python manage.py test_sms --phone "+254712345678" --phone "+254722222222"
```

---

## ⚙️ Configuration Reference

### Environment Variables (Preferred)
```bash
# For Twilio
export SMS_PROVIDER=twilio
export TWILIO_ACCOUNT_SID='AC...'
export TWILIO_AUTH_TOKEN='token...'
export TWILIO_PHONE_NUMBER='+1234567890'

# For Africa's Talking
export SMS_PROVIDER=africastalking
export AFRICASTALKING_USERNAME='username'
export AFRICASTALKING_API_KEY='key...'
```

Then in `settings.py`:
```python
import os
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
```

### Disable SMS for Testing
```python
SMS_ENABLED = False  # SMS code still runs, but no messages sent
```

### Dummy Provider (Testing Only)
```python
SMS_PROVIDER = 'dummy'  # Messages logged but not sent
SMS_ENABLED = True
```

---

## 🐛 Troubleshooting

### SMS Not Sending?

1. **Check if SMS is enabled**
   ```python
   # In Django shell
   from django.conf import settings
   print(settings.SMS_ENABLED)  # Should be True
   ```

2. **Check if parents have phone numbers**
   ```bash
   python manage.py shell
   ```
   ```python
   from core.models import Parent, Student
   student = Student.objects.first()
   for parent in student.parents.all():
       print(parent.first_name, parent.phone)
   ```

3. **Check Android Gateway Connection**
   ```bash
   # From terminal
   ping 192.168.1.100  # Your device IP
   
   # Test HTTP request
   curl "http://192.168.1.100:8080/send-sms?phone=%2B254712345678&message=Test"
   ```

4. **Check Logs**
   ```bash
   # Watch Django logs
   tail -f logs/django.log
   
   # Or check console output during development
   ```

5. **Verify Phone Number Format**
   - Must include country code: `+254...` not `0...`
   - Test number: `+254712345678`

### Android Gateway URL Not Found?

1. Ensure WiFi is connected on Android device
2. Check Android device IP: Settings → Network → IP Address
3. Ensure SMS Gateway app is running (should show green status)
4. Check firewall isn't blocking port (usually 8080)

### Twilio Not Working?

1. Verify credentials in settings
2. Check Twilio account balance
3. Check from phone number is correctly registered
4. Test in Twilio console first

---

## 📚 Full Setup Guides

For detailed setup with each provider:
- **Android Gateway**: See `ANDROID_GATEWAY_SETUP.md`
- **All Providers**: See `SMS_SETUP_GUIDE.md`
- **Settings Template**: See `SMS_SETTINGS_TEMPLATE.py`

---

## 🔒 Security Best Practices

1. **Never commit credentials**
   ```bash
   # Use environment variables instead of hardcoding
   export TWILIO_ACCOUNT_SID='ACxxxxxxx'
   ```

2. **Keep phone numbers private**
   - Only authorized staff should edit parent info
   - Don't expose in API responses

3. **Use HTTPS when possible**
   - For cloud SMS providers (Twilio, Africa's Talking)
   - For Android gateway on production (use VPN tunnel)

4. **Restrict SMS sending**
   - Limit SMS per student per day (prevents spam)
   - Add delays between rapid scans
   - Log all SMS attempts

---

## 🚦 Status Page

Check SMS status in Django admin:
1. Go to `/admin/`
2. Look for "SMS Configuration" (if added)
3. Or manually check: Settings → SMS_ENABLED

---

## 🤝 Getting Help

### Check Documentation
- `SMS_SETUP_GUIDE.md` - Comprehensive setup guide
- `ANDROID_GATEWAY_SETUP.md` - Android-specific setup
- `SMS_SETTINGS_TEMPLATE.py` - Settings examples

### Common Issues
1. **"Connection refused"** → Android gateway not running or wrong IP
2. **"Timeout"** → Android device out of WiFi range
3. **SMS not received** → Check country code in phone number
4. **"Credentials not configured"** → Check settings.py has required values

### Test Command Help
```bash
python manage.py test_sms --help
```

---

## 📦 Optional: Advanced Features

### Enable Logging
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

### Background Task Queue (Celery - Optional)
For large scale, consider async SMS sending:
```bash
pip install celery redis
```

---

## 📞 Next Steps

1. ✅ Install SMS Gateway app on Android (if using Android gateway)
2. ✅ Get your Android device IP and gateway URL
3. ✅ Update `config/settings.py` with SMS configuration
4. ✅ Run `python manage.py test_sms` to verify
5. ✅ Add parent phone numbers to database
6. ✅ Test scanning a QR code - SMS should be sent!

---

## ✨ That's It!

Your attendance system now automatically notifies parents via SMS when students scan in/out. 

For support, check the documentation files or review the SMS service code in `core/sms_service.py`.

Happy implementing! 🎉
