# Android SMS Gateway Setup - Quick Reference

## Getting Your Android Gateway URL

### Step 1: Install SMS Gateway App
Install one of these apps on your Android device:
1. **SMS Gateway HTTP Server** 
   - Free, simple, lightweight
   - No ads
   - Works with https://sms.tydom.de/ interface

2. **Android SMS Gateway**
   - Alternative option
   - Check Play Store reviews

3. **SMS Relay**
   - Another option on Play Store

---

## Step 2: Find Your Device IP Address

### Method A: From Android Device Settings
1. Go to **Settings** → **About Phone** → **Status**
2. Look for **IPv4 Address** or **IP Address**
3. Note down the IP (e.g., `192.168.1.100`)

### Method B: From Your Computer
**On Windows:**
```cmd
arp -a
```
Look for your device name and find its IP address

**On Mac/Linux:**
```bash
arp -a
# or
nmap -sn 192.168.1.0/24
```

### Method C: Check Your Router
1. Open router admin panel (usually 192.168.1.1 or 192.168.0.1)
2. Look for "Connected Devices"
3. Find your Android phone and copy its IP

---

## Step 3: Start SMS Gateway App and Get URL

1. Open the SMS Gateway app on your Android device
2. Tap **Start** or **Enable** button
3. The app will show the gateway URL, like:
   ```
   http://192.168.1.100:8080
   ```
   or
   ```
   http://192.168.1.100:9090
   ```

4. Note the full address

---

## Step 4: Test the Connection

### From Your Computer (Terminal/Command Prompt)

**Test Basic Connection:**
```bash
# Replace IP with your device's IP
curl http://192.168.1.100:8080/

# Should return some response from the app
```

**Test Sending SMS:**
```bash
# Test sending an SMS
curl "http://192.168.1.100:8080/send-sms?phone=%2B254712345678&message=Test"

# %2B is URL-encoded +
# Make sure:
# 1. Phone number starts with country code (+254 for Kenya)
# 2. Your Android device has SMS credit or connection
```

### From Python Shell

```bash
cd /Users/macbookpro/montessori_school_system
source venv/bin/activate
python manage.py shell
```

Then in Python:
```python
import requests

# Replace IP with your device IP
device_ip = "192.168.1.100"
device_port = "8080"

# Create test URL
url = f"http://{device_ip}:{device_port}/send-sms"

# Test parameters
params = {
    'phone': '+254712345678',  # Replace with a test number
    'message': 'Test SMS from Montessori School'
}

# Send test
response = requests.get(url, params=params, timeout=10)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
```

---

## Step 5: Configure Django

1. Edit `/Users/macbookpro/montessori_school_system/config/settings.py`

2. Find the SMS configuration section or add:

```python
# SMS Configuration
SMS_ENABLED = True
SMS_PROVIDER = 'http_gateway'

# HTTP Gateway (Android SMS Gateway)
HTTP_GATEWAY_URL = 'http://192.168.1.100:8080/send-sms'  # Use YOUR device IP
HTTP_GATEWAY_AUTH_KEY = ''  # Leave empty unless your app requires it
HTTP_GATEWAY_TIMEOUT = 10
HTTP_GATEWAY_VERIFY_SSL = False
```

3. Save the file

---

## Step 6: Test Full Integration

Run the test management command:

```bash
cd /Users/macbookpro/montessori_school_system
source venv/bin/activate

python manage.py test_sms_gateway \
    --phone "+254712345678" \
    --message "Test from Montessori School"
```

Or use Django shell:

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

print("\n=== SMS Test Result ===")
print(f"Status: {result.get('status')}")
print(f"Sent: {result.get('sent', 0)}")
print(f"Failed: {result.get('failed', 0)}")
if result.get('details'):
    for detail in result['details']:
        print(f"  - {detail.get('phone')}: {detail.get('message')}")
```

---

## Troubleshooting

### "Connection refused" error
- Check if SMS Gateway app is running on your Android device
- Check if the IP address is correct
- Try ping: `ping 192.168.1.100` (replace IP)

### "Timeout" error
- Device may be out of range or WiFi disconnected
- Check Android device WiFi connection
- Increase timeout in settings: `HTTP_GATEWAY_TIMEOUT = 20`

### SMS not received (but API returns success)
- Check if your Android device has SMS credit
- Check if the recipient phone number is correct (must include country code)
- Check Android device SMS logs

### Wrong IP Address
- The IP might change when device reboots
- Set a static IP on your Android device if possible
- Check connected devices list on your router frequently

---

## Enable Automatic Testing

Add this to your management command:

**Create `/Users/macbookpro/montessori_school_system/core/management/commands/test_sms.py`:**

```python
from django.core.management.base import BaseCommand, CommandError
from core.sms_service import sms_service

class Command(BaseCommand):
    help = 'Test SMS gateway connectivity'

    def add_arguments(self, parser):
        parser.add_argument('--phone', type=str, help='Phone number to test')
        parser.add_argument('--message', type=str, help='Message to send')

    def handle(self, *args, **options):
        phone = options.get('phone') or '+254712345678'
        message = options.get('message') or 'Test SMS from Montessori School'
        
        self.stdout.write(f"Testing SMS to {phone}...")
        self.stdout.write(f"Message: {message}")
        
        result = sms_service.send_attendance_notification(
            student_name="Test Student",
            parents_phone_numbers=[phone],
            action_type="time_in",
            time_str="Test Time",
            classroom="Test Class"
        )
        
        if result['status'] == 'success':
            self.stdout.write(self.style.SUCCESS('✓ SMS sent successfully!'))
        else:
            self.stdout.write(self.style.ERROR('✗ SMS failed'))
        
        self.stdout.write(str(result))
```

Then run:
```bash
python manage.py test_sms --phone "+254712345678"
```

---

## Important Notes

1. **WiFi Network**: Your Django app and Android device must be on the same WiFi network
2. **Firewall**: Your router might block incoming connections - check firewall settings
3. **Static IP**: Consider setting a static IP for the Android device
4. **SMS Credits**: Ensure your Android device has SMS credits or data plan
5. **Phone Number Format**: Always include country code (+254, +1, etc.)

---

## Need Help?

Check this checklist:
- [ ] SMS Gateway app running on Android?
- [ ] Android device on same WiFi as development computer?
- [ ] Correct IP address in settings?
- [ ] Can you ping the Android device from computer?
- [ ] Phone number has country code (+254...)?
- [ ] Django settings.py has correct configuration?
- [ ] Check logs: `tail -f django.log`
