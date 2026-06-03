# Montessori School System - Printable Handover Document

Document Version: 1.0  
Prepared Date: 2026-05-13

---

## 1. Executive Summary

The Montessori School System is a Django web application for school operations covering student records, class organization, attendance scanning, activity tracking, and reporting.

This handover document is formatted for printing or PDF export and is intended for:
- School management
- On-site IT support
- Project handover reviewers

---

## 2. System Scope

Included modules:
- Student management
- Teacher and classroom management
- School year and enrollment management
- Attendance monitoring and QR scan workflow
- Activity/observation tracking
- Reports dashboard

Out of scope in current build:
- Mobile app
- External parent portal authentication
- Multi-campus separation

---

## 3. Functional Route Summary

- `/` Home dashboard
- `/students/` Student list
- `/students/<student_id>/` Student detail
- `/teachers/` Teacher list
- `/classes/` Class list
- `/activities/` Activity list
- `/reports/` Reports dashboard
- `/scanner/` Scanner page
- `/attendance/monitor/` Attendance monitor
- `/attendance/scan/` Attendance scan JSON endpoint
- `/admin/` Django admin

---

## 4. Data and Rules Summary

Core entities:
- SchoolYear
- Parent
- Teacher
- ClassRoom
- Student
- Enrollment
- Attendance
- ActivityCategory
- Activity
- StudentPromotion

Key business rules:
- Only one active school year is allowed.
- School year date ranges cannot overlap.
- One enrollment per student per school year.
- One attendance record per enrollment per day.
- Student QR code is auto-generated after student creation.

---

## 5. Attendance Flow (Printable)

```mermaid
flowchart TD
    A[Input student_id] --> B{Student exists and active?}
    B -- No --> E1[Error response]
    B -- Yes --> C{Single active school year?}
    C -- No --> E2[Error response]
    C -- Yes --> D{Active enrollment found?}
    D -- No --> E3[Error response]
    D -- Yes --> F{Attendance exists today?}
    F -- No --> G[Create record and set time_in]
    F -- Yes --> H{time_out empty?}
    H -- Yes --> I[Set time_out]
    H -- No --> J[Already completed]
    G --> Z[Return success JSON]
    I --> Z
    J --> Z
```

---

## 6. Deployment Readiness Checklist

### Configuration

- Production secret key configured
- Debug mode disabled
- Allowed hosts configured
- Static and media paths configured

### Application

- Migrations applied
- Admin user created
- Core pages tested
- Scanner tested with sample QR

### Security and Operations

- HTTPS enabled (reverse proxy)
- Admin access restricted
- Daily backup procedure confirmed
- Restore procedure tested

---

## 7. Backup and Recovery

Backup command:

```bash
bash backup_db.sh
```

Restore from SQLite snapshot:

```bash
cp DemoReady/db_backups/db_backup_YYYYMMDD_HHMMSS.sqlite3 db.sqlite3
```

Restore from JSON fixture:

```bash
python manage.py loaddata DemoReady/db_backups/data_backup_YYYYMMDD_HHMMSS.json
```

---

## 8. On-Site Acceptance Tests

1. Open Home dashboard and verify counts are visible.
2. Open Students, Teachers, and Classes pages.
3. Open Reports and verify classroom and attendance summaries.
4. Open Scanner and perform valid QR scan.
5. Confirm Time In / Time Out behavior.
6. Open Attendance Monitor and validate filtering.
7. Execute backup script and confirm new backup file.

---

## 9. Reference Documents

- PROJECT_DOCUMENTATION.md
- ONSITE_RUNBOOK.md
- API_REFERENCE.md
- USER_MANUAL.md

---

## 10. Sign-Off Section

Project Name: Montessori School System  
Site: ________________________________  
Date: ________________________________

Prepared By: _________________________  
Reviewed By: _________________________  
Approved By: _________________________

Remarks:

____________________________________________________________

____________________________________________________________

____________________________________________________________
