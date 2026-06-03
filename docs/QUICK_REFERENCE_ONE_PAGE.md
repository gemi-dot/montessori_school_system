# Montessori School System - One-Page Quick Reference

Use this page for daily front-desk and attendance operations.

## Start of Day

1. Open the system home page.
2. Check dashboard counts load correctly.
3. Open Scanner page before student arrival.
4. Confirm camera/scanner is working.

## Core Pages

- Home: `/`
- Scanner: `/scanner/`
- Attendance Monitor: `/attendance/monitor/`
- Reports: `/reports/`
- Students: `/students/`
- Classes: `/classes/`

## Attendance Scanning (Most Important)

1. Scan student QR at arrival -> records **Time In**.
2. Scan same student QR at dismissal -> records **Time Out**.
3. Third scan same day -> "Attendance already completed for today".

## If Scanner Shows Error

- "Student not found"
: Check QR/student ID and try again.

- "No active school year found"
: Ask admin to set one active school year.

- "No active enrollment found for this student"
: Ask admin to update enrollment for current school year.

## End of Day Checklist

1. Open Attendance Monitor.
2. Filter by today.
3. Check for missing attendance.
4. Confirm totals (present/late/absent/excused).
5. Run backup:

```bash
bash backup_db.sh
```

## Quick Troubleshooting

- Page not loading:
: Refresh browser and check network.

- Many scan errors:
: Verify active school year and student enrollments.

- QR not working for one student:
: Ask admin to open and re-save the student profile.

## Escalate to Admin/IT When

- Server is down.
- Scanner/camera fails repeatedly.
- Reports show obviously incorrect totals.
- Backup fails.

## Emergency Contacts (Fill On Site)

- School Admin: ____________________
- IT Support: ______________________
- Vendor/Developer: ________________

---

Print tip: Use browser print with portrait orientation and default margins.
