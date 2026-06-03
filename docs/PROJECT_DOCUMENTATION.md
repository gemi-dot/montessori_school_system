# Montessori School System - Project Documentation

## 1. Project Overview

The Montessori School System is a Django-based web application for managing:
- Students and parent records
- Teachers and classrooms
- School year enrollment
- QR-based attendance scanning
- Activity/observation logs
- Reporting dashboards

Primary module: `core`
Framework: Django 6.x
Database: SQLite (`db.sqlite3`)

## 2. Core Features

- Student management and profile views
- Teacher and classroom listing
- School year activation (single active school year at a time)
- Student enrollment per school year
- Attendance monitoring and filtering
- QR attendance scan endpoint
- Activity tracking per enrolled student
- Report dashboard with classroom and attendance summaries
- Admin panel for full data management

## 3. High-Level Architecture

```mermaid
flowchart LR
    U[User Browser] --> R[URL Router]
    R --> V[core.views]
    V --> M[core.models]
    M --> D[(SQLite db.sqlite3)]
    V --> T[Templates]
    T --> U

    A[Admin Site] --> M

    S[Student post_save signal] --> Q[QR Generator utility]
    Q --> F[media/qr_codes]
```

## 4. Data Model Summary

### Main Entities

- `SchoolYear`
: Academic cycle with date range and `is_active` flag.

- `Parent`
: Guardian information, linked to students through many-to-many relation.

- `Teacher`
: Teacher profile and employee identifiers.

- `ClassRoom`
: Level-based class with optional teacher assignment and capacity.

- `Student`
: Student profile, unique student ID, and generated QR code image.

- `Enrollment`
: Links one student to one classroom in one school year.

- `Attendance`
: Daily attendance record per enrollment, with time in/out and status.

- `ActivityCategory` and `Activity`
: Montessori observations tied to enrollment and teacher.

- `StudentPromotion`
: Promotion history between enrollments.

### Key Constraints and Rules

- Only one active school year allowed.
- School year date ranges cannot overlap.
- Enrollment date must be inside selected school year.
- One enrollment per student per school year.
- One attendance record per enrollment per day.
- QR image auto-generated for each student (signal + utility).

## 5. Entity Relationship Diagram

```mermaid
erDiagram
    SCHOOLYEAR ||--o{ ENROLLMENT : has
    STUDENT ||--o{ ENROLLMENT : has
    CLASSROOM ||--o{ ENROLLMENT : groups
    ENROLLMENT ||--o{ ATTENDANCE : records
    ENROLLMENT ||--o{ ACTIVITY : has
    ACTIVITYCATEGORY ||--o{ ACTIVITY : classifies
    TEACHER ||--o{ CLASSROOM : assigned_to
    TEACHER ||--o{ ACTIVITY : recorded_by
    TEACHER ||--o{ ATTENDANCE : scanned_by
    PARENT }o--o{ STUDENT : guardianship
    STUDENT ||--o{ STUDENTPROMOTION : promoted
    ENROLLMENT ||--o{ STUDENTPROMOTION : from_enrollment
    ENROLLMENT ||--o{ STUDENTPROMOTION : to_enrollment
```

## 6. URL and Page Map

Base routing:
- `/admin/` -> Django admin
- `/` -> Core app routes

Core pages and endpoints:
- `/` -> Home dashboard
- `/students/` -> Student list
- `/students/<student_id>/` -> Student detail
- `/teachers/` -> Teacher list
- `/classes/` -> Class list
- `/portal/students/` -> Student portal
- `/activities/` -> Activity list
- `/reports/` -> Reports dashboard
- `/scanner/` -> Scanner page
- `/attendance/scan/` -> Attendance scan endpoint (JSON)
- `/attendance/monitor/` -> Attendance monitor and filters

## 7. Attendance Scan Flow

```mermaid
flowchart TD
    A[Scanner sends student_id] --> B{student_id provided?}
    B -- No --> E1[Return 400 JSON error]
    B -- Yes --> C{Student exists and active?}
    C -- No --> E2[Return 404 JSON error]
    C -- Yes --> D{Exactly one active school year?}
    D -- No --> E3[Return 400 JSON error]
    D -- Yes --> F{Active enrollment exists?}
    F -- No --> E4[Return 404 JSON error]
    F -- Yes --> G{Attendance exists today?}
    G -- No --> H[Create attendance with time_in]
    G -- Yes --> I{time_out empty?}
    I -- Yes --> J[Set time_out]
    I -- No --> K[Already completed]
    H --> Z[Return success JSON]
    J --> Z
    K --> Z
```

## 8. Templates Used

Main templates in `templates/core/`:
- `index.html`
- `student_list.html`
- `student_detail.html`
- `teacher_list.html`
- `class_list.html`
- `student_portal.html`
- `activity_list.html`
- `attendance_monitor.html`
- `report_dashboard.html`
- `scanner.html`

## 9. Environment and Runtime

### Local Run (recommended)

```bash
cd /path/to/montessori_school_system
python3 -m venv venv
source venv/bin/activate
pip install django qrcode pillow
python manage.py migrate
python manage.py runserver
```

### Demo Run Script

Use the provided script:

```bash
bash run_demo.sh
```

Behavior:
- checks virtual environment
- optionally runs backup script
- runs Django system check
- applies migrations
- collects static files
- starts server

## 10. Backup and Restore

### Backup

```bash
bash backup_db.sh
```

Outputs in `DemoReady/db_backups/`:
- SQLite snapshot (`db_backup_*.sqlite3`)
- JSON data fixture (`data_backup_*.json`) when venv Python is available

### Restore (SQLite snapshot)

```bash
cp DemoReady/db_backups/db_backup_YYYYMMDD_HHMMSS.sqlite3 db.sqlite3
```

### Restore (JSON fixture)

```bash
python manage.py loaddata DemoReady/db_backups/data_backup_YYYYMMDD_HHMMSS.json
```

## 11. On-Site Deployment Checklist

### Pre-deployment

- Set production `SECRET_KEY`
- Set `DEBUG = False`
- Configure `ALLOWED_HOSTS`
- Use production database (PostgreSQL recommended)
- Configure media/static serving
- Install dependencies in virtual environment
- Run migrations
- Create admin user

### Security and Ops

- Restrict admin access and enforce strong passwords
- Place app behind reverse proxy (Nginx/Apache)
- Use HTTPS certificates
- Schedule regular backups (`backup_db.sh` or server-side alternative)
- Monitor logs and disk usage for media/backups

### Functional Validation On Site

- Open home dashboard and verify counts load
- Test student, teacher, class, and activity pages
- Validate scanner flow with valid and invalid student IDs
- Confirm attendance monitor filters work by date/status/class
- Confirm report dashboard tables and summaries populate

## 12. Suggested Documentation Add-ons

For full handover, consider adding these files next:
- `docs/API_REFERENCE.md` for endpoint request/response examples
- `docs/USER_GUIDE.md` for school staff operation steps
- `docs/TROUBLESHOOTING.md` for common setup and runtime issues
- `docs/CHANGELOG.md` for versioned release notes

## 13. Known Current State Notes

- Project currently uses SQLite and development-oriented settings.
- No pinned dependency file is currently present (`requirements.txt` not found).
- Backups are already integrated via helper scripts.

---

Prepared for project handover and on-site deployment planning.
