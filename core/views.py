# core/views.py
import calendar
from decimal import Decimal
from datetime import date

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET
from django.db.models import Q, Count, Sum
from django.db.models.functions import ExtractMonth

from .forms import ExpenseTransactionForm, PaymentEntryForm, RecurringExpenseProfileForm
from .models import Activity, ActivityCategory, Attendance, Enrollment, EnrollmentBilling, ExpenseCategory, ExpenseTransaction, Payment, RecurringExpenseProfile, SchoolYear, Student, ClassRoom
from .models import Teacher
from .sms_service import sms_service


def _applicable_recurring_profiles(year, month):
    month_start = date(year, month, 1)
    month_end = date(year, month, calendar.monthrange(year, month)[1])
    return RecurringExpenseProfile.objects.filter(is_active=True).filter(
        Q(start_date__isnull=True) | Q(start_date__lte=month_end),
        Q(end_date__isnull=True) | Q(end_date__gte=month_start),
    )


def _recurring_generation_status(year, month):
    profiles = _applicable_recurring_profiles(year, month)
    due_count = profiles.count()
    generated_count = (
        ExpenseTransaction.objects.filter(
            recurring_profile__in=profiles,
            recurring_year=year,
            recurring_month=month,
        )
        .values("recurring_profile_id")
        .distinct()
        .count()
    )
    pending_count = due_count - generated_count
    return {
        "recurring_due_count": due_count,
        "recurring_generated_count": generated_count,
        "recurring_pending_count": pending_count if pending_count > 0 else 0,
    }


def _filtered_expenses_queryset(request):
    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()
    category_id = request.GET.get("category", "").strip()
    expense_type = request.GET.get("expense_type", "").strip()
    method = request.GET.get("method", "").strip()

    expenses = ExpenseTransaction.objects.select_related("category", "school_year").order_by("-expense_date", "-created_at")

    if date_from:
        expenses = expenses.filter(expense_date__gte=date_from)
    if date_to:
        expenses = expenses.filter(expense_date__lte=date_to)
    if category_id:
        expenses = expenses.filter(category_id=category_id)
    if expense_type:
        expenses = expenses.filter(expense_type=expense_type)
    if method:
        expenses = expenses.filter(method=method)

    return {
        "expenses": expenses,
        "date_from": date_from,
        "date_to": date_to,
        "category_id": category_id,
        "expense_type": expense_type,
        "method": method,
    }


def home(request):
    active_school_year = SchoolYear.objects.filter(is_active=True).first()
    today = timezone.localdate()

    context = {
        "student_count": Student.objects.filter(is_active=True).count(),
        "teacher_count": Teacher.objects.filter(is_active=True).count(),
        "classroom_count": ClassRoom.objects.filter(is_active=True).count(),
        "active_school_year": active_school_year,
        "enrollment_count": Enrollment.objects.count(),
        "billing_count": EnrollmentBilling.objects.count(),
        "today_attendance_count": Attendance.objects.filter(attendance_date=today).count(),
    }
    return render(request, "core/index.html", context)

def scanner_page(request):
    return render(request, "core/scanner.html")


def student_list(request):
    query = request.GET.get("q", "").strip()
    students = Student.objects.filter(is_active=True)

    if query:
        students = students.filter(
            Q(student_id__icontains=query)
            | Q(first_name__icontains=query)
            | Q(middle_name__icontains=query)
            | Q(last_name__icontains=query)
        )

    students = students.order_by("last_name", "first_name")
    return render(request, "core/student_list.html", {"students": students, "query": query})


def teacher_list(request):
    query = request.GET.get("q", "").strip()
    teachers = Teacher.objects.filter(is_active=True)

    if query:
        teachers = teachers.filter(
            Q(employee_id__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(email__icontains=query)
        )

    teachers = teachers.order_by("last_name", "first_name")
    return render(request, "core/teacher_list.html", {"teachers": teachers, "query": query})


def class_list(request):
    query = request.GET.get("q", "").strip()
    classrooms = (
        ClassRoom.objects
        .filter(is_active=True)
        .select_related("teacher")
        .annotate(enrollment_count=Count("enrollments", distinct=True))
    )

    if query:
        filters = (
            Q(name__icontains=query)
            | Q(teacher__first_name__icontains=query)
            | Q(teacher__last_name__icontains=query)
        )
        if query.isdigit():
            filters |= Q(level=int(query))
        classrooms = classrooms.filter(filters)

    classrooms = classrooms.order_by("level", "name")
    return render(request, "core/class_list.html", {"classrooms": classrooms, "query": query})


def student_portal(request):
    today = timezone.localdate()
    active_school_year = SchoolYear.objects.filter(is_active=True).first()

    recent_students = (
        Student.objects
        .filter(is_active=True)
        .order_by("-created_at")[:8]
    )

    recent_attendance = (
        Attendance.objects
        .select_related("enrollment__student", "enrollment__classroom")
        .order_by("-attendance_date", "-created_at")[:10]
    )

    context = {
        "active_school_year": active_school_year,
        "student_count": Student.objects.filter(is_active=True).count(),
        "classroom_count": ClassRoom.objects.filter(is_active=True).count(),
        "today_attendance_count": Attendance.objects.filter(attendance_date=today).count(),
        "recent_students": recent_students,
        "recent_attendance": recent_attendance,
    }
    return render(request, "core/student_portal.html", context)


def activity_list(request):
    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "").strip()

    activities = (
        Activity.objects
        .select_related(
            "category",
            "recorded_by",
            "enrollment__student",
            "enrollment__classroom",
            "enrollment__school_year",
        )
        .order_by("-activity_date", "-created_at")
    )

    if query:
        activities = activities.filter(
            Q(title__icontains=query)
            | Q(observation__icontains=query)
            | Q(category__name__icontains=query)
            | Q(enrollment__student__first_name__icontains=query)
            | Q(enrollment__student__middle_name__icontains=query)
            | Q(enrollment__student__last_name__icontains=query)
            | Q(enrollment__student__student_id__icontains=query)
            | Q(enrollment__classroom__name__icontains=query)
        )

    if category_id:
        activities = activities.filter(category_id=category_id)

    categories = ActivityCategory.objects.filter(is_active=True).order_by("sort_order", "name")
    context = {
        "activities": activities,
        "categories": categories,
        "query": query,
        "category_id": category_id,
    }
    return render(request, "core/activity_list.html", context)


def report_dashboard(request):
    today = timezone.localdate()
    active_school_year = SchoolYear.objects.filter(is_active=True).first()

    attendance_records = Attendance.objects.select_related(
        "enrollment__student",
        "enrollment__classroom",
        "enrollment__school_year",
    )
    recent_attendance = attendance_records.order_by("-attendance_date", "-created_at")[:10]

    classroom_summary = (
        ClassRoom.objects
        .filter(is_active=True)
        .annotate(enrollment_total=Count("enrollments", distinct=True))
        .order_by("level", "name")[:8]
    )

    context = {
        "active_school_year": active_school_year,
        "student_count": Student.objects.filter(is_active=True).count(),
        "teacher_count": Teacher.objects.filter(is_active=True).count(),
        "classroom_count": ClassRoom.objects.filter(is_active=True).count(),
        "enrollment_count": Enrollment.objects.count(),
        "attendance_total": attendance_records.count(),
        "today_attendance_count": attendance_records.filter(attendance_date=today).count(),
        "present_count": attendance_records.filter(status="present").count(),
        "late_count": attendance_records.filter(status="late").count(),
        "absent_count": attendance_records.filter(status="absent").count(),
        "excused_count": attendance_records.filter(status="excused").count(),
        "recent_attendance": recent_attendance,
        "classroom_summary": classroom_summary,
    }
    return render(request, "core/report_dashboard.html", context)


def billing_dashboard(request):
    query = request.GET.get("q", "").strip()
    status_filter = request.GET.get("status", "").strip()

    billings = (
        EnrollmentBilling.objects
        .select_related("enrollment__student", "enrollment__classroom", "enrollment__school_year", "fee_structure")
        .order_by("-created_at")
    )

    if query:
        billings = billings.filter(
            Q(invoice_number__icontains=query)
            | Q(enrollment__student__first_name__icontains=query)
            | Q(enrollment__student__middle_name__icontains=query)
            | Q(enrollment__student__last_name__icontains=query)
            | Q(enrollment__student__student_id__icontains=query)
            | Q(enrollment__classroom__name__icontains=query)
        )

    if status_filter:
        billings = billings.filter(payment_status=status_filter)

    context = {
        "billings": billings,
        "query": query,
        "status_filter": status_filter,
        "status_choices": EnrollmentBilling.PAYMENT_STATUS_CHOICES,
        "billing_count": billings.count(),
        "validated_count": billings.filter(payment_status="paid").count(),
        "partial_count": billings.filter(payment_status="partial").count(),
        "pending_count": billings.filter(payment_status="pending").count(),
        "not_assessed_count": billings.filter(payment_status="not_assessed").count(),
    }
    return render(request, "core/billing_dashboard.html", context)


def accounting_dashboard(request):
    today = timezone.localdate()
    billings = EnrollmentBilling.objects.select_related("enrollment__student", "enrollment__school_year")
    payments = Payment.objects.all()
    expenses = ExpenseTransaction.objects.all()

    total_due = sum((billing.total_due for billing in billings), Decimal("0.00"))
    total_paid = sum((billing.total_paid for billing in billings), Decimal("0.00"))
    total_balance = sum((billing.balance_due for billing in billings), Decimal("0.00"))

    month_expenses = expenses.filter(
        expense_date__year=today.year,
        expense_date__month=today.month,
    ).aggregate(total=Sum("amount")).get("total") or Decimal("0.00")
    total_expenses = expenses.aggregate(total=Sum("amount")).get("total") or Decimal("0.00")
    recurring_status = _recurring_generation_status(today.year, today.month)

    context = {
        "today": today,
        "billing_total": billings.count(),
        "validated_total": billings.filter(payment_status="paid").count(),
        "pending_total": billings.filter(payment_status__in=["pending", "partial"]).count(),
        "not_assessed_total": billings.filter(payment_status="not_assessed").count(),
        "total_due": total_due,
        "total_paid": total_paid,
        "total_balance": total_balance,
        "today_collection": payments.filter(payment_date=today).aggregate(total=Sum("amount")).get("total") or 0,
        "month_collection": payments.filter(
            payment_date__year=today.year,
            payment_date__month=today.month,
        ).aggregate(total=Sum("amount")).get("total") or 0,
        "recent_payments": payments.select_related("billing__enrollment__student").order_by("-payment_date", "-created_at")[:10],
        "expense_total": total_expenses,
        "month_expense_total": month_expenses,
        "net_cashflow_month": (payments.filter(
            payment_date__year=today.year,
            payment_date__month=today.month,
        ).aggregate(total=Sum("amount")).get("total") or Decimal("0.00")) - month_expenses,
        "recent_expenses": expenses.select_related("category").order_by("-expense_date", "-created_at")[:10],
        "recurring_month_label": today.strftime("%B %Y"),
        **recurring_status,
    }
    return render(request, "core/accounting_dashboard.html", context)


def accounting_expenses(request):
    today = timezone.localdate()
    filters = _filtered_expenses_queryset(request)
    expenses = filters["expenses"]

    type_totals = (
        expenses.values("expense_type")
        .annotate(total=Sum("amount"), count=Count("id"))
        .order_by("expense_type")
    )
    recurring_status = _recurring_generation_status(today.year, today.month)

    context = {
        "expenses": expenses,
        "categories": ExpenseCategory.objects.filter(is_active=True).order_by("name"),
        "expense_type_choices": ExpenseTransaction.EXPENSE_TYPE_CHOICES,
        "method_choices": ExpenseTransaction.PAYMENT_METHOD_CHOICES,
        "grand_total": expenses.aggregate(total=Sum("amount")).get("total") or Decimal("0.00"),
        "type_totals": type_totals,
        "recurring_month_label": today.strftime("%B %Y"),
        **filters,
        **recurring_status,
    }
    return render(request, "core/accounting_expenses.html", context)


def accounting_recurring_expenses(request):
    profiles = RecurringExpenseProfile.objects.select_related("category", "school_year").order_by("category__name", "description")
    today = timezone.localdate()
    year = request.GET.get("year", str(today.year)).strip()
    month = request.GET.get("month", str(today.month)).strip()

    try:
        year_int = int(year)
    except ValueError:
        year_int = today.year
    try:
        month_int = int(month)
    except ValueError:
        month_int = today.month
    if month_int < 1 or month_int > 12:
        month_int = today.month

    recurring_status = _recurring_generation_status(year_int, month_int)

    context = {
        "profiles": profiles,
        "year": year_int,
        "month": month_int,
        "recurring_month_label": date(year_int, month_int, 1).strftime("%B %Y"),
        **recurring_status,
    }
    return render(request, "core/accounting_recurring_expenses.html", context)


def accounting_recurring_expense_create(request):
    if request.method == "POST":
        form = RecurringExpenseProfileForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Recurring expense profile saved.")
            return redirect("accounting_recurring_expenses")
    else:
        form = RecurringExpenseProfileForm(initial={"day_of_month": 1, "is_active": True})

    context = {
        "form": form,
    }
    return render(request, "core/accounting_recurring_expense_form.html", context)


def accounting_recurring_expenses_run(request):
    if request.method != "POST":
        return redirect("accounting_recurring_expenses")

    today = timezone.localdate()
    year_raw = request.POST.get("year", str(today.year)).strip()
    month_raw = request.POST.get("month", str(today.month)).strip()

    try:
        year = int(year_raw)
        month = int(month_raw)
    except ValueError:
        messages.error(request, "Invalid year or month.")
        return redirect("accounting_recurring_expenses")

    if month < 1 or month > 12:
        messages.error(request, "Month must be between 1 and 12.")
        return redirect("accounting_recurring_expenses")

    created_count = 0
    skipped_count = 0
    active_profiles = _applicable_recurring_profiles(year, month).select_related("category", "school_year")
    days_in_month = calendar.monthrange(year, month)[1]

    for profile in active_profiles:
        run_day = min(profile.day_of_month, days_in_month)
        expense_date = date(year, month, run_day)

        if profile.start_date and expense_date < profile.start_date:
            skipped_count += 1
            continue
        if profile.end_date and expense_date > profile.end_date:
            skipped_count += 1
            continue

        _, created = ExpenseTransaction.objects.get_or_create(
            recurring_profile=profile,
            recurring_year=year,
            recurring_month=month,
            defaults={
                "school_year": profile.school_year,
                "category": profile.category,
                "expense_date": expense_date,
                "description": profile.description,
                "amount": profile.amount,
                "expense_type": profile.expense_type,
                "method": profile.method,
                "vendor": profile.vendor,
                "paid_by": profile.paid_by,
                "reference": f"REC-{year}-{month:02d}-{profile.id}",
                "notes": profile.notes,
            },
        )
        if created:
            created_count += 1
        else:
            skipped_count += 1

    messages.success(
        request,
        f"Recurring run completed for {year}-{month:02d}: {created_count} created, {skipped_count} skipped.",
    )
    return redirect(f"/accounting/expenses/recurring/?year={year}&month={month}")


def accounting_expense_create(request):
    if request.method == "POST":
        form = ExpenseTransactionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Expense transaction recorded successfully.")
            return redirect("accounting_expenses")
    else:
        form = ExpenseTransactionForm(initial={"expense_date": timezone.localdate()})

    context = {
        "form": form,
    }
    return render(request, "core/accounting_expense_form.html", context)


def accounting_expenses_print(request):
    filters = _filtered_expenses_queryset(request)
    expenses = filters["expenses"]

    context = {
        "expenses": expenses,
        "grand_total": expenses.aggregate(total=Sum("amount")).get("total") or Decimal("0.00"),
        "printed_on": timezone.localtime(),
        **filters,
    }
    return render(request, "core/accounting_expenses_print.html", context)


def expense_voucher_print(request, expense_id):
    expense = get_object_or_404(
        ExpenseTransaction.objects.select_related("category", "school_year", "recurring_profile"),
        pk=expense_id,
    )

    context = {
        "expense": expense,
        "printed_on": timezone.localtime(),
    }
    return render(request, "core/expense_voucher_print.html", context)


def accounting_profit_loss(request):
    today = timezone.localdate()
    school_year_id = request.GET.get("school_year", "").strip()
    year_raw = request.GET.get("year", str(today.year)).strip()

    try:
        year = int(year_raw)
    except ValueError:
        year = today.year

    payments = Payment.objects.select_related("billing__enrollment__school_year")
    expenses = ExpenseTransaction.objects.select_related("school_year")

    if school_year_id:
        payments = payments.filter(billing__enrollment__school_year_id=school_year_id)
        expenses = expenses.filter(school_year_id=school_year_id)

    payments_year = payments.filter(payment_date__year=year)
    expenses_year = expenses.filter(expense_date__year=year)

    collections_by_month = dict(
        payments_year.annotate(month=ExtractMonth("payment_date"))
        .values_list("month")
        .annotate(total=Sum("amount"))
    )
    expenses_by_month = dict(
        expenses_year.annotate(month=ExtractMonth("expense_date"))
        .values_list("month")
        .annotate(total=Sum("amount"))
    )

    monthly_rows = []
    for month in range(1, 13):
        collected = collections_by_month.get(month) or Decimal("0.00")
        spent = expenses_by_month.get(month) or Decimal("0.00")
        monthly_rows.append(
            {
                "month": month,
                "month_label": calendar.month_name[month],
                "collected": collected,
                "expenses": spent,
                "net": collected - spent,
            }
        )

    total_collected = sum((row["collected"] for row in monthly_rows), Decimal("0.00"))
    total_expenses = sum((row["expenses"] for row in monthly_rows), Decimal("0.00"))

    school_year_rows = []
    for item in SchoolYear.objects.order_by("-start_date"):
        year_collected = (
            Payment.objects.filter(billing__enrollment__school_year=item)
            .aggregate(total=Sum("amount"))
            .get("total")
            or Decimal("0.00")
        )
        year_expenses = (
            ExpenseTransaction.objects.filter(school_year=item)
            .aggregate(total=Sum("amount"))
            .get("total")
            or Decimal("0.00")
        )
        school_year_rows.append(
            {
                "school_year": item,
                "collected": year_collected,
                "expenses": year_expenses,
                "net": year_collected - year_expenses,
            }
        )

    selected_school_year = None
    if school_year_id:
        selected_school_year = SchoolYear.objects.filter(pk=school_year_id).first()

    context = {
        "today": today,
        "year": year,
        "school_year_id": school_year_id,
        "selected_school_year": selected_school_year,
        "school_years": SchoolYear.objects.order_by("-start_date"),
        "monthly_rows": monthly_rows,
        "total_collected": total_collected,
        "total_expenses": total_expenses,
        "net_total": total_collected - total_expenses,
        "school_year_rows": school_year_rows,
    }
    return render(request, "core/accounting_profit_loss.html", context)


def accounting_receivables(request):
    query = request.GET.get("q", "").strip()
    status_filter = request.GET.get("status", "").strip()

    receivables = (
        EnrollmentBilling.objects
        .select_related("enrollment__student", "enrollment__classroom", "enrollment__school_year")
        .exclude(payment_status="paid")
        .order_by("enrollment__classroom__level", "enrollment__student__last_name")
    )

    if query:
        receivables = receivables.filter(
            Q(invoice_number__icontains=query)
            | Q(enrollment__student__first_name__icontains=query)
            | Q(enrollment__student__middle_name__icontains=query)
            | Q(enrollment__student__last_name__icontains=query)
            | Q(enrollment__student__student_id__icontains=query)
            | Q(enrollment__classroom__name__icontains=query)
        )

    if status_filter:
        receivables = receivables.filter(payment_status=status_filter)

    total_balance = sum((billing.balance_due for billing in receivables), 0)

    context = {
        "receivables": receivables,
        "query": query,
        "status_filter": status_filter,
        "status_choices": [
            ("pending", "Pending Payment"),
            ("partial", "Partially Paid"),
            ("not_assessed", "Not Assessed"),
        ],
        "total_balance": total_balance,
    }
    return render(request, "core/accounting_receivables.html", context)


def accounting_collections(request):
    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()
    method = request.GET.get("method", "").strip()

    payments = Payment.objects.select_related("billing__enrollment__student").order_by("-payment_date", "-created_at")

    if date_from:
        payments = payments.filter(payment_date__gte=date_from)
    if date_to:
        payments = payments.filter(payment_date__lte=date_to)
    if method:
        payments = payments.filter(method=method)

    method_totals = (
        payments.values("method")
        .annotate(total=Sum("amount"), count=Count("id"))
        .order_by("method")
    )

    context = {
        "payments": payments,
        "date_from": date_from,
        "date_to": date_to,
        "method": method,
        "method_choices": Payment.PAYMENT_METHOD_CHOICES,
        "grand_total": payments.aggregate(total=Sum("amount")).get("total") or 0,
        "method_totals": method_totals,
    }
    return render(request, "core/accounting_collections.html", context)


def billing_detail(request, billing_id):
    billing = get_object_or_404(
        EnrollmentBilling.objects.select_related(
            "enrollment__student",
            "enrollment__classroom",
            "enrollment__school_year",
            "fee_structure",
        ),
        pk=billing_id,
    )
    payments = billing.payments.all()

    if request.method == "POST":
        form = PaymentEntryForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.billing = billing
            payment.save()
            messages.success(request, "Payment recorded successfully.")
            return redirect("billing_detail", billing_id=billing.id)
    else:
        form = PaymentEntryForm()

    context = {
        "billing": billing,
        "payments": payments,
        "form": form,
    }
    return render(request, "core/billing_detail.html", context)


def billing_invoice_print(request, billing_id):
    billing = get_object_or_404(
        EnrollmentBilling.objects.select_related(
            "enrollment__student",
            "enrollment__classroom",
            "enrollment__school_year",
            "fee_structure",
        ),
        pk=billing_id,
    )

    context = {
        "billing": billing,
        "payments": billing.payments.all(),
        "printed_on": timezone.localtime(),
    }
    return render(request, "core/billing_invoice_print.html", context)


def payment_receipt_print(request, payment_id):
    payment = get_object_or_404(
        Payment.objects.select_related(
            "billing__enrollment__student",
            "billing__enrollment__classroom",
            "billing__enrollment__school_year",
            "billing__fee_structure",
        ),
        pk=payment_id,
    )

    context = {
        "payment": payment,
        "billing": payment.billing,
        "printed_on": timezone.localtime(),
    }
    return render(request, "core/payment_receipt_print.html", context)


def student_detail(request, student_id):
    student = get_object_or_404(Student, student_id=student_id, is_active=True)
    enrollments = (
        student.enrollments
        .select_related("classroom", "school_year", "billing__fee_structure")
        .order_by("-school_year__start_date")
    )
    recent_attendance = (
        Attendance.objects
        .filter(enrollment__student=student)
        .select_related("enrollment__classroom", "enrollment__school_year")
        .order_by("-attendance_date")[:10]
    )
    parents = student.parents.all()
    context = {
        "student": student,
        "enrollments": enrollments,
        "recent_attendance": recent_attendance,
        "parents": parents,
    }
    return render(request, "core/student_detail.html", context)


@require_GET
def mark_attendance(request):
    student_id = request.GET.get("student_id", "").strip()

    if not student_id:
        return JsonResponse(
            {"status": "error", "message": "Missing student_id."},
            status=400,
        )

    try:
        student = Student.objects.get(student_id=student_id, is_active=True)
    except Student.DoesNotExist:
        return JsonResponse(
            {"status": "error", "message": "Student not found."},
            status=404,
        )

    try:
        school_year = SchoolYear.objects.get(is_active=True)
    except SchoolYear.DoesNotExist:
        return JsonResponse(
            {"status": "error", "message": "No active school year found."},
            status=400,
        )
    except SchoolYear.MultipleObjectsReturned:
        return JsonResponse(
            {"status": "error", "message": "Multiple active school years found."},
            status=400,
        )

    try:
        enrollment = Enrollment.objects.get(
            student=student,
            school_year=school_year,
            status="enrolled",
        )
    except Enrollment.DoesNotExist:
        return JsonResponse(
            {"status": "error", "message": "No active enrollment found for this student."},
            status=404,
        )
    except Enrollment.MultipleObjectsReturned:
        return JsonResponse(
            {"status": "error", "message": "Multiple enrollments found for this student."},
            status=400,
        )

    billing = getattr(enrollment, "billing", None)
    if billing and billing.has_fee_schedule and billing.balance_due > 0:
        return JsonResponse(
            {
                "status": "error",
                "message": f"Enrollment payment is pending validation. Balance due: {billing.balance_due:.2f}.",
            },
            status=403,
        )

    today = timezone.localdate()
    now = timezone.localtime()

    current_time = now.time().replace(microsecond=0)

    attendance, created = Attendance.objects.get_or_create(
        enrollment=enrollment,
        attendance_date=today,
        defaults={
            "time_in": current_time,
            "status": "present",
        },
    )

    if created:
        action = "time_in"
        message = "Time in recorded successfully."
    else:
        if attendance.time_out is None:
            attendance.time_out = current_time
            attendance.save(update_fields=["time_out"])
            action = "time_out"
            message = "Time out recorded successfully."
        else:
            action = "already_completed"
            message = "Attendance already completed for today."

    # Send SMS notification to parents
    sms_result = None
    try:
        parents = student.parents.filter(is_active=True)
        parent_phones = [parent.phone for parent in parents if parent.phone]
        
        if parent_phones:
            time_str = current_time.strftime("%H:%M")
            sms_result = sms_service.send_attendance_notification(
                student_name=student.full_name,
                parents_phone_numbers=parent_phones,
                action_type=action,
                time_str=time_str,
                classroom=enrollment.classroom.name
            )
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error sending SMS notification: {str(e)}")
        sms_result = {"status": "error", "message": str(e)}

    return JsonResponse(
        {
            "status": "success",
            "message": message,
            "student": {
                "id": student.student_id,
                "name": student.full_name,
                "classroom": enrollment.classroom.name,
                "school_year": school_year.name,
            },
            "attendance": {
                "date": str(attendance.attendance_date),
                "time_in": attendance.time_in.strftime("%I:%M %p") if attendance.time_in else None,
                "time_out": attendance.time_out.strftime("%I:%M %p") if attendance.time_out else None,
                "created": created,
                "action": action,
            },
            "sms_notification": sms_result,
        }
    )


def attendance_monitor(request):
    today = timezone.localdate()

    # --- filter params ---
    date_from_str = request.GET.get("date_from", "").strip()
    date_to_str   = request.GET.get("date_to",   "").strip()
    classroom_id  = request.GET.get("classroom",  "").strip()
    status_filter = request.GET.get("status",     "").strip()

    date_from = None
    date_to   = None

    try:
        if date_from_str:
            from datetime import date as _date
            date_from = _date.fromisoformat(date_from_str)
    except ValueError:
        pass

    try:
        if date_to_str:
            from datetime import date as _date
            date_to = _date.fromisoformat(date_to_str)
    except ValueError:
        pass

    # default: show today
    if not date_from and not date_to:
        date_from = today
        date_to   = today

    records = (
        Attendance.objects
        .select_related(
            "enrollment__student",
            "enrollment__classroom",
            "enrollment__school_year",
        )
        .order_by("-attendance_date", "enrollment__student__last_name")
    )

    if date_from:
        records = records.filter(attendance_date__gte=date_from)
    if date_to:
        records = records.filter(attendance_date__lte=date_to)
    if classroom_id:
        records = records.filter(enrollment__classroom_id=classroom_id)
    if status_filter:
        records = records.filter(status=status_filter)

    # summary counts for the filtered result
    total     = records.count()
    present   = records.filter(status="present").count()
    late      = records.filter(status="late").count()
    absent    = records.filter(status="absent").count()
    excused   = records.filter(status="excused").count()

    classrooms = ClassRoom.objects.filter(is_active=True).order_by("level", "name")

    context = {
        "records":       records,
        "classrooms":    classrooms,
        "date_from":     date_from,
        "date_to":       date_to,
        "classroom_id":  classroom_id,
        "status_filter": status_filter,
        "total":         total,
        "present":       present,
        "late":          late,
        "absent":        absent,
        "excused":       excused,
        "STATUS_CHOICES": Attendance.STATUS_CHOICES,
    }
    return render(request, "core/attendance_monitor.html", context)
