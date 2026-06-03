# SMS Implementation Checklist

## Pre-Implementation ✓
- [x] SMS service created with multi-provider support
- [x] Views updated to send SMS on attendance scan
- [x] Test management command created
- [x] Documentation complete

## Your Setup Checklist

### Phase 1: Android Gateway Setup (30-45 minutes)

#### Step 1: Install App on Android Device
- [ ] Download "SMS Gateway HTTP Server" app from Play Store
- [ ] Open the app
- [ ] Click "Start" or "Enable Server"
- [ ] Note the URL shown (e.g., http://192.168.1.100:8080)

#### Step 2: Find Device IP
- [ ] On Android: Settings → Wi-Fi → Connected Network → IP Address
  - [ ] Write down IP: ________________
  
OR

- [ ] On computer terminal:
  ```bash
  # Windows: ipconfig /all
  # Mac/Linux: arp -a
  ```
  - [ ] Find your Android device IP: ________________

#### Step 3: Test Connection
- [ ] Open browser on computer: `http://[YOUR_IP]:8080`
  - [ ] Does the SMS app page load? Yes / No
- [ ] If no connection:
  - [ ] Check if devices are on same WiFi
  - [ ] Check if SMS app is running
  - [ ] Try different port (8080, 9090, 5000)

#### Step 4: Test SMS Sending
```bash
# In terminal:
curl "http://192.168.1.100:8080/send-sms?phone=%2B254712345678&message=Test"
```
- [ ] Did you get a response? Yes / No
- [ ] If yes, check your phone - did you receive SMS? Yes / No

### Phase 2: Django Configuration (15-20 minutes)

#### Step 5: Update Django Settings
- [ ] Open: `config/settings.py`
- [ ] Add SMS configuration:
  ```python
  SMS_ENABLED = True
  SMS_PROVIDER = 'http_gateway'
  HTTP_GATEWAY_URL = 'http://YOUR_IP:8080/send-sms'
  HTTP_GATEWAY_AUTH_KEY = ''
  HTTP_GATEWAY_TIMEOUT = 10
  HTTP_GATEWAY_VERIFY_SSL = False
  SCHOOL_NAME = 'Your School Name'
  ```
- [ ] Save file
- [ ] Double-check IP address is correct

#### Step 6: Verify Parent Phone Numbers
- [ ] Go to Django Admin: `/admin/core/parent/`
- [ ] Click on each parent
- [ ] Check phone numbers are filled in
  - [ ] Format: +254712345678 (with country code)
  - [ ] Or: 0712345678 (local format - will convert)
- [ ] Save any changes
- [ ] Note: Need at least 1 parent with phone for testing

### Phase 3: Testing (10-15 minutes)

#### Step 7: Run Test Command
```bash
cd /Users/macbookpro/montessori_school_system
source venv/bin/activate
python manage.py test_sms
```
- [ ] Command ran without errors? Yes / No
- [ ] Did you see: "✓ SUCCESS: SMS sent"? Yes / No
- [ ] If no:
  - [ ] Check settings.py configuration
  - [ ] Check Android device IP
  - [ ] Check SMS app is running
  - [ ] Check parent phone numbers exist

#### Step 8: Test with Real Parent Numbers
```bash
python manage.py test_sms --with-parents
```
- [ ] Command ran successfully? Yes / No
- [ ] Real parents' phones received test SMS? Yes / No

### Phase 4: Test with QR Code Scanner (20-30 minutes)

#### Step 9: Generate QR Codes
- [ ] Go to Student list: `/student/`
- [ ] For each student:
  - [ ] Click on student
  - [ ] Check/generate QR code
  - [ ] Print or display QR code

#### Step 10: Test Attendance Scanning
- [ ] Go to Scanner page: `/scanner/`
- [ ] Have a parent/phone nearby
- [ ] Scan a student QR code
  - [ ] Does scanner show "Time in recorded"? Yes / No
  - [ ] Does scanner show SMS result? Yes / No
  - [ ] Did parent receive SMS? Yes / No
- [ ] Scan same student again
  - [ ] Does scanner show "Time out recorded"? Yes / No
  - [ ] Did parent receive second SMS? Yes / No

#### Step 11: Test with Multiple Parents
- [ ] Find a student with 2+ parents
- [ ] Scan their QR code
  - [ ] Did all parents receive SMS? Yes / No
  - [ ] Check SMS format - is it correct? Yes / No

### Phase 5: Production Setup (if needed)

#### Step 12: Enable in Production
- [ ] Set `SMS_ENABLED = True` (should already be)
- [ ] Test in production environment
- [ ] Monitor logs for errors
- [ ] Have backup SMS provider? (Optional)

#### Step 13: Documentation
- [ ] Document your device IP: ________________
- [ ] Document Android app version: ________________
- [ ] Save these instructions somewhere
- [ ] Train staff on system

---

## Troubleshooting

### Issue: "SMS not sending"
- [ ] Check `SMS_ENABLED = True` in settings
- [ ] Check phone numbers have country code
- [ ] Check Android device is on same WiFi
- [ ] Try: `python manage.py test_sms`

### Issue: "Connection timeout"
- [ ] Check Android device IP is correct
- [ ] Check SMS Gateway app is running
- [ ] Try pinging: `ping 192.168.1.100`
- [ ] Try different port (8080 vs 9090)

### Issue: "Android Device Disconnects"
- [ ] Set static IP on Android device (optional)
- [ ] Check WiFi signal strength
- [ ] Restart Android device
- [ ] Update HTTP_GATEWAY_URL in settings

### Issue: "Parents not receiving SMS"
- [ ] Check phone number format (+254...)
- [ ] Check recipient has SMS credit/plan
- [ ] Check Android device has SMS capability
- [ ] Try sending test directly via Android SMS app

---

## Quick Reference

**Start SMS Gateway (Android):**
1. Open SMS Gateway app
2. Click "Start" or "Enable"
3. Note the URL

**Test SMS:**
```bash
python manage.py test_sms
```

**View Logs:**
```bash
tail -f django.log
```

**Check Settings:**
```bash
python manage.py shell
from django.conf import settings
print(settings.SMS_ENABLED)
print(settings.SMS_PROVIDER)
print(settings.HTTP_GATEWAY_URL)
```

---

## Support Resources

📖 **Documentation:**
- `SMS_IMPLEMENTATION_GUIDE.md` - Overview and quick start
- `SMS_SETUP_GUIDE.md` - Detailed setup for all providers
- `ANDROID_GATEWAY_SETUP.md` - Android-specific guide
- `SMS_SETTINGS_TEMPLATE.py` - Settings examples

🔧 **Code:**
- `core/sms_service.py` - SMS service implementation
- `core/management/commands/test_sms.py` - Testing command
- `core/views.py` - Attendance scanning with SMS

---

## Completion Checklist

### Finished Successfully? ✓
- [ ] Android SMS Gateway app installed
- [ ] Device IP found and tested
- [ ] Django settings updated
- [ ] Parent phone numbers added
- [ ] Test command runs successfully
- [ ] SMS test sends successfully
- [ ] Real QR code scanning works
- [ ] Parents receive SMS notifications
- [ ] Documentation saved
- [ ] Staff trained

**Congratulations! 🎉 SMS notifications are now active!**

---

## Next Steps

1. **Train Staff** on the new SMS feature
2. **Monitor Logs** for a few days to ensure everything works
3. **Collect Feedback** from parents about SMS notifications
4. **Adjust Messages** in `core/sms_service.py` if desired
5. **Scale Up** to all students once confident
6. **Consider Backup** SMS provider if critical

---

## Emergency Contacts

If SMS stops working:
1. Check Android device is still running
2. Check WiFi connection
3. Check Django logs: `tail -f django.log`
4. Restart SMS Gateway app
5. Restart Django development server

---

**Created:** May 15, 2026
**Last Updated:** [Today's Date]
**Implemented By:** [Your Name]
**Contact:** [Your Email/Phone]
