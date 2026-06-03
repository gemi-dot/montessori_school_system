# SMS Notifications - Getting Started (5 Minutes)

## What You Just Got
Your Django Montessori system now automatically sends SMS to parents when students scan QR codes at check-in/check-out.

---

## 3-Step Setup for Android Gateway

### 1️⃣ Install Android SMS Gateway App
- Download "SMS Gateway HTTP Server" from Play Store on your Android device
- Open and tap "Start"
- Note the URL shown: `http://192.168.1.XXX:8080`
- (Find device IP: Settings → Wi-Fi → IP Address)

### 2️⃣ Update Django Settings
Edit `/Users/macbookpro/montessori_school_system/config/settings.py`:

```python
SMS_ENABLED = True
SMS_PROVIDER = 'http_gateway'
HTTP_GATEWAY_URL = 'http://192.168.1.XXX:8080/send-sms'  # Use YOUR device IP
HTTP_GATEWAY_TIMEOUT = 10
HTTP_GATEWAY_VERIFY_SSL = False
SCHOOL_NAME = 'Your School Name'
```

### 3️⃣ Test It Works
```bash
cd /Users/macbookpro/montessori_school_system
source venv/bin/activate
python manage.py test_sms
```

Expected output: `✓ SUCCESS: SMS sent`

---

## Done! 🎉

That's it. SMS notifications are now active. When students scan QR codes:

**Check-in SMS:** 
> "Hi! John Doe has checked in at Your School at 08:15 (Class A)"

**Check-out SMS:** 
> "Hi! John Doe has checked out from Your School at 14:30 (Class A)"

---

## If You Have Questions

| Question | Answer | Where |
|----------|--------|-------|
| How do I add parent phone numbers? | Go to `/admin/core/parent/` and edit parent records | Django Admin |
| What if SMS doesn't send? | Run `python manage.py test_sms` to diagnose | Command Line |
| Which SMS providers are supported? | Twilio, Africa's Talking, Nexmo, HTTP Gateway | SMS_SETUP_GUIDE.md |
| Can I test without sending real SMS? | Yes, set `SMS_ENABLED = False` | Django Settings |
| How do I get logs of SMS sent? | Check Django logs or SMS test command output | Django Logs |
| What if my Android device IP changes? | Set static IP on device or update settings with new IP | Android Settings |

---

## Key Files

- 📝 `SMS_IMPLEMENTATION_GUIDE.md` - Full overview
- 📱 `ANDROID_GATEWAY_SETUP.md` - Android-specific guide  
- 🔧 `SMS_SETUP_GUIDE.md` - All providers setup
- ✅ `SMS_SETUP_CHECKLIST.md` - Step-by-step checklist
- 🐍 `core/sms_service.py` - SMS service code
- ⚙️ `SMS_SETTINGS_TEMPLATE.py` - Settings examples

---

## Quick Test Commands

```bash
# Test SMS service
python manage.py test_sms

# Test with specific number
python manage.py test_sms --phone "+254712345678"

# Test with real parents from database
python manage.py test_sms --with-parents

# Manual test in Django shell
python manage.py shell
```

```python
from core.sms_service import sms_service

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

## Phone Number Format

Use **international format with country code**:
- ✅ Correct: `+254712345678` or `+1234567890`
- ❌ Wrong: `0712345678` or `(254) 712-345678`

---

## Troubleshooting Quick Links

1. **Can't find Android device IP?**
   → See `ANDROID_GATEWAY_SETUP.md` → "Step 2: Find Your Device IP"

2. **SMS test fails with "Connection refused"?**
   → See `SMS_IMPLEMENTATION_GUIDE.md` → "Troubleshooting"

3. **Want to use Twilio instead of Android?**
   → See `SMS_SETUP_GUIDE.md` → "Option A: Twilio"

4. **Parents not receiving SMS?**
   → Check phone numbers in `/admin/core/parent/`
   → Check format includes country code (+254...)
   → Run `python manage.py test_sms` to diagnose

---

## What Happens During QR Scan

```
Student scans QR code
    ↓
System records time-in or time-out
    ↓
Gets all parents linked to student
    ↓
Extracts phone numbers from database
    ↓
Sends formatted SMS via Android gateway
    ↓
SMS delivered to parents' phones
    ↓
Scanner page shows success/failure
```

---

## Common Settings by Provider

### Android Gateway (You're Here)
```python
SMS_PROVIDER = 'http_gateway'
HTTP_GATEWAY_URL = 'http://192.168.1.XXX:8080/send-sms'
```

### Twilio
```python
SMS_PROVIDER = 'twilio'
TWILIO_ACCOUNT_SID = 'AC...'
TWILIO_AUTH_TOKEN = 'token...'
TWILIO_PHONE_NUMBER = '+1234567890'
```

### Africa's Talking
```python
SMS_PROVIDER = 'africastalking'
AFRICASTALKING_USERNAME = 'username'
AFRICASTALKING_API_KEY = 'key...'
```

### Disable SMS (Testing)
```python
SMS_ENABLED = False
SMS_PROVIDER = 'dummy'
```

---

## Need Help?

1. **Check the checklist:** `SMS_SETUP_CHECKLIST.md`
2. **Read the guide:** `SMS_SETUP_GUIDE.md`
3. **Run the test:** `python manage.py test_sms`
4. **Check logs:** Review Django log output
5. **Verify settings:** Check `config/settings.py` has correct URL

---

## What's Next?

- ✅ Add parent phone numbers (if not done)
- ✅ Test with a real student QR scan
- ✅ Train staff on system
- ✅ Monitor for a few days
- ✅ Adjust message format if needed (edit `core/sms_service.py`)

---

**You're all set! SMS notifications are ready to use.** 

When a student scans their QR code, parents will automatically receive an SMS notification. 🎉

---

*Last updated: May 15, 2026*
