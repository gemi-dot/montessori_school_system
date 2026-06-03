# On-Site Runbook - Montessori School System

## 1. Purpose

This runbook is for on-site setup, daily operation, and emergency recovery.

## 2. Quick Start

```bash
cd /path/to/montessori_school_system
source venv/bin/activate
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

Or use:

```bash
bash run_demo.sh
```

## 3. Daily Operator Steps

1. Confirm server is running and reachable.
2. Open home dashboard and check student/class/attendance counts.
3. Test scanner page with one sample student QR.
4. Verify attendance monitor shows current day records.
5. Run backup at end of day.

End-of-day backup command:

```bash
bash backup_db.sh
```

## 4. Daily Health Checks

- `SchoolYear` has exactly one active record.
- Attendance scan endpoint responds successfully.
- `media/qr_codes/` is writable.
- Backup files are being generated under `DemoReady/db_backups/`.

## 5. Common Issues and Fixes

### Issue: Scanner returns "No active school year found"

Fix:
1. Open Django admin.
2. Activate one school year only.
3. Deactivate any extra active years.

### Issue: Scanner returns "No active enrollment found"

Fix:
1. Check student enrollment for active school year.
2. Ensure enrollment status is `enrolled`.

### Issue: QR image missing for student

Fix:
1. Open student in admin and save record.
2. Confirm `media/qr_codes/` permissions.

### Issue: Server starts but pages fail

Fix:
1. Run `python manage.py check`.
2. Run `python manage.py migrate`.
3. Inspect terminal tracebacks.

## 6. Recovery Procedure

### Restore from SQLite backup

```bash
cp DemoReady/db_backups/db_backup_YYYYMMDD_HHMMSS.sqlite3 db.sqlite3
```

### Restore from JSON fixture

```bash
python manage.py loaddata DemoReady/db_backups/data_backup_YYYYMMDD_HHMMSS.json
```

## 7. Pre-Go-Live Checklist

- `DEBUG = False`
- `ALLOWED_HOSTS` configured
- Production `SECRET_KEY` configured
- HTTPS configured at reverse proxy
- Admin account secured
- Backup schedule tested
- Basic smoke tests completed

## 8. Smoke Test Script (Manual)

1. Visit `/`
2. Visit `/students/`
3. Visit `/teachers/`
4. Visit `/classes/`
5. Visit `/activities/`
6. Visit `/reports/`
7. Visit `/attendance/monitor/`
8. Visit `/scanner/` and perform scan

All pages should load without errors, and scan flow should produce JSON success for a valid student.
