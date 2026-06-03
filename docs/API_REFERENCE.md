# API Reference - Montessori School System

## 1. Scope

This project is mostly server-rendered pages. The primary JSON endpoint is the attendance scan endpoint.

## 2. Endpoint: Scan Attendance

- Method: `GET`
- URL: `/attendance/scan/`
- Query parameter: `student_id` (required)

Example request:

```http
GET /attendance/scan/?student_id=STU-001
```

## 3. Success Response

HTTP 200

```json
{
  "status": "success",
  "message": "Time in recorded successfully.",
  "student": {
    "id": "STU-001",
    "name": "Juan Dela Cruz",
    "classroom": "Casa 1",
    "school_year": "2025-2026"
  },
  "attendance": {
    "date": "2026-05-13",
    "time_in": "08:12:10",
    "time_out": null,
    "created": true,
    "action": "time_in"
  }
}
```

Possible `attendance.action` values:
- `time_in` (first scan of the day)
- `time_out` (second scan of the day)
- `already_completed` (time out already recorded)

## 4. Error Responses

### Missing student ID

HTTP 400

```json
{
  "status": "error",
  "message": "Missing student_id."
}
```

### Student not found

HTTP 404

```json
{
  "status": "error",
  "message": "Student not found."
}
```

### No active school year

HTTP 400

```json
{
  "status": "error",
  "message": "No active school year found."
}
```

### Multiple active school years

HTTP 400

```json
{
  "status": "error",
  "message": "Multiple active school years found."
}
```

### No active enrollment for current school year

HTTP 404

```json
{
  "status": "error",
  "message": "No active enrollment found for this student."
}
```

## 5. Rendered Page Routes

These are server-rendered HTML routes used by staff:

- `/`
- `/students/`
- `/students/<student_id>/`
- `/teachers/`
- `/classes/`
- `/portal/students/`
- `/activities/`
- `/reports/`
- `/scanner/`
- `/attendance/monitor/`

## 6. Integration Notes

- Endpoint currently uses `GET` for scanner convenience.
- Authentication/authorization restrictions should be added for production API hardening.
- Ensure exactly one active school year exists for correct scanner operation.
