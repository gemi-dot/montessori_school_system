

from decimal import Decimal

from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class ActiveQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)


class SchoolYear(TimeStampedModel):
    name = models.CharField(max_length=20, unique=True, help_text="Example: 2025-2026")
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["-start_date", "-created_at"]

    def __str__(self):
        return self.name

    def clean(self):
        if self.start_date >= self.end_date:
            raise ValidationError("School year start_date must be earlier than end_date.")

        overlapping_years = SchoolYear.objects.exclude(pk=self.pk).filter(
            start_date__lte=self.end_date,
            end_date__gte=self.start_date,
        )
        if overlapping_years.exists():
            raise ValidationError("School year dates overlap with another existing school year.")

        if self.is_active:
            active_qs = SchoolYear.objects.exclude(pk=self.pk).filter(is_active=True)
            if active_qs.exists():
                raise ValidationError("Only one school year can be active at a time.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class Parent(TimeStampedModel):
    RELATIONSHIP_CHOICES = [
        ("mother", "Mother"),
        ("father", "Father"),
        ("guardian", "Guardian"),
        ("other", "Other"),
    ]

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    relationship_type = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES, default="guardian")
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=30)
    address = models.TextField(blank=True)
    occupation = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["last_name", "first_name"]
        indexes = [
            models.Index(fields=["last_name", "first_name"]),
            models.Index(fields=["phone"]),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Teacher(TimeStampedModel):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    employee_id = models.CharField(max_length=50, unique=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    hire_date = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["last_name", "first_name"]
        indexes = [
            models.Index(fields=["employee_id"]),
            models.Index(fields=["last_name", "first_name"]),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class ClassRoom(TimeStampedModel):
    name = models.CharField(max_length=100)
    level = models.PositiveIntegerField(help_text="Numeric level used for promotion, e.g. 1, 2, 3")
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="classrooms",
    )
    capacity = models.PositiveIntegerField(default=25)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["level", "name"]
        unique_together = [("name", "level")]
        indexes = [
            models.Index(fields=["level"]),
            models.Index(fields=["name"]),
        ]

    def __str__(self):
        return f"{self.name} (Level {self.level})"


class Student(TimeStampedModel):
    GENDER_CHOICES = [
        ("male", "Male"),
        ("female", "Female"),
        ("other", "Other"),
    ]

    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    student_id = models.CharField(max_length=50, unique=True)
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=True)
    address = models.TextField(blank=True)
    admission_date = models.DateField(default=timezone.now)
    qr_code = models.ImageField(upload_to="qr_codes/", blank=True, null=True)
    parents = models.ManyToManyField(Parent, related_name="students", blank=True)
    is_active = models.BooleanField(default=True)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["last_name", "first_name"]
        indexes = [
            models.Index(fields=["student_id"]),
            models.Index(fields=["last_name", "first_name"]),
        ]

    def __str__(self):
        return f"{self.student_id} - {self.first_name} {self.last_name}"

    @property
    def full_name(self):
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"


class Enrollment(TimeStampedModel):
    STATUS_CHOICES = [
        ("enrolled", "Enrolled"),
        ("promoted", "Promoted"),
        ("transferred", "Transferred"),
        ("withdrawn", "Withdrawn"),
        ("graduated", "Graduated"),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="enrollments")
    classroom = models.ForeignKey(ClassRoom, on_delete=models.PROTECT, related_name="enrollments")
    school_year = models.ForeignKey(SchoolYear, on_delete=models.PROTECT, related_name="enrollments")
    roll_number = models.CharField(max_length=30, blank=True)
    date_enrolled = models.DateField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="enrolled")
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["-school_year__start_date", "classroom__level", "student__last_name"]
        constraints = [
            models.UniqueConstraint(fields=["student", "school_year"], name="unique_student_per_school_year"),
        ]
        indexes = [
            models.Index(fields=["school_year", "classroom"]),
            models.Index(fields=["student", "school_year"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.student.full_name} - {self.classroom.name} - {self.school_year.name}"

    def clean(self):
        if self.school_year and self.date_enrolled:
            if self.date_enrolled < self.school_year.start_date or self.date_enrolled > self.school_year.end_date:
                raise ValidationError("Enrollment date must be within the selected school year.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class FeeStructure(TimeStampedModel):
    school_year = models.ForeignKey(SchoolYear, on_delete=models.PROTECT, related_name="fee_structures")
    classroom = models.ForeignKey(
        ClassRoom,
        on_delete=models.PROTECT,
        related_name="fee_structures",
        blank=True,
        null=True,
    )
    name = models.CharField(max_length=150)
    tuition_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    registration_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    materials_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    activity_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    meals_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    transport_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    miscellaneous_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["school_year__start_date", "classroom__level", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["school_year", "classroom", "name"],
                name="unique_fee_structure_per_school_year_classroom_name",
            )
        ]

    def __str__(self):
        classroom_name = self.classroom.name if self.classroom else "General"
        return f"{self.name} - {classroom_name} - {self.school_year.name}"

    @property
    def total_amount(self):
        return sum(
            [
                self.tuition_fee,
                self.registration_fee,
                self.materials_fee,
                self.activity_fee,
                self.meals_fee,
                self.transport_fee,
                self.miscellaneous_fee,
            ],
            Decimal("0.00"),
        )


class EnrollmentBilling(TimeStampedModel):
    PAYMENT_STATUS_CHOICES = [
        ("not_assessed", "Not Assessed"),
        ("pending", "Pending Payment"),
        ("partial", "Partially Paid"),
        ("paid", "Paid and Validated"),
    ]

    enrollment = models.OneToOneField(Enrollment, on_delete=models.CASCADE, related_name="billing")
    fee_structure = models.ForeignKey(
        FeeStructure,
        on_delete=models.SET_NULL,
        related_name="billings",
        blank=True,
        null=True,
    )
    invoice_number = models.CharField(max_length=40, unique=True, blank=True)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default="not_assessed")
    validated_at = models.DateTimeField(blank=True, null=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["invoice_number"]),
            models.Index(fields=["payment_status"]),
        ]

    def __str__(self):
        return f"{self.enrollment.student.full_name} - {self.invoice_number or 'Billing'}"

    @property
    def has_fee_schedule(self):
        return self.fee_structure_id is not None

    @property
    def total_due(self):
        if not self.fee_structure:
            return Decimal("0.00")
        return self.fee_structure.total_amount

    @property
    def total_paid(self):
        paid = self.payments.aggregate(total=Sum("amount")).get("total")
        return paid or Decimal("0.00")

    @property
    def balance_due(self):
        balance = self.total_due - self.total_paid
        return balance if balance > 0 else Decimal("0.00")

    @property
    def is_validated(self):
        return self.payment_status == "paid" and self.validated_at is not None

    def recalculate_status(self, save=True):
        if not self.has_fee_schedule:
            self.payment_status = "not_assessed"
            self.validated_at = None
        elif self.total_due <= Decimal("0.00"):
            self.payment_status = "paid"
            self.validated_at = self.validated_at or timezone.now()
        elif self.total_paid <= Decimal("0.00"):
            self.payment_status = "pending"
            self.validated_at = None
        elif self.total_paid < self.total_due:
            self.payment_status = "partial"
            self.validated_at = None
        else:
            self.payment_status = "paid"
            self.validated_at = self.validated_at or timezone.now()

        if save:
            self.save(update_fields=["payment_status", "validated_at", "updated_at"])

    def save(self, *args, **kwargs):
        if not self.invoice_number and self.enrollment_id:
            school_year_token = self.enrollment.school_year.name.replace("/", "").replace("-", "")
            self.invoice_number = f"INV-{self.enrollment.student.student_id}-{school_year_token}"
        return super().save(*args, **kwargs)


class Payment(TimeStampedModel):
    PAYMENT_METHOD_CHOICES = [
        ("cash", "Cash"),
        ("bank_transfer", "Bank Transfer"),
        ("mobile_wallet", "Mobile Wallet"),
        ("check", "Check"),
        ("other", "Other"),
    ]

    billing = models.ForeignKey(EnrollmentBilling, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(default=timezone.localdate)
    method = models.CharField(max_length=30, choices=PAYMENT_METHOD_CHOICES, default="cash")
    reference = models.CharField(max_length=100, blank=True)
    received_by = models.CharField(max_length=150, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-payment_date", "-created_at"]
        indexes = [
            models.Index(fields=["payment_date"]),
            models.Index(fields=["method"]),
        ]

    def __str__(self):
        return f"{self.billing.invoice_number} - {self.amount}"


class ExpenseCategory(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class RecurringExpenseProfile(TimeStampedModel):
    school_year = models.ForeignKey(
        SchoolYear,
        on_delete=models.PROTECT,
        related_name="recurring_expense_profiles",
        blank=True,
        null=True,
    )
    category = models.ForeignKey(ExpenseCategory, on_delete=models.PROTECT, related_name="recurring_profiles")
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    expense_type = models.CharField(max_length=20, choices=[
        ("operating", "Operating Expense"),
        ("capital", "Capital Expenditure"),
    ], default="operating")
    method = models.CharField(max_length=30, choices=[
        ("cash", "Cash"),
        ("bank_transfer", "Bank Transfer"),
        ("mobile_wallet", "Mobile Wallet"),
        ("check", "Check"),
        ("other", "Other"),
    ], default="bank_transfer")
    vendor = models.CharField(max_length=150, blank=True)
    paid_by = models.CharField(max_length=150, blank=True)
    day_of_month = models.PositiveSmallIntegerField(default=1)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["category__name", "description"]
        indexes = [
            models.Index(fields=["is_active"]),
            models.Index(fields=["day_of_month"]),
            models.Index(fields=["category"]),
        ]

    def __str__(self):
        return f"{self.description} ({self.amount})"

    def clean(self):
        if self.day_of_month < 1 or self.day_of_month > 31:
            raise ValidationError("day_of_month must be between 1 and 31.")
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationError("start_date must be earlier than or equal to end_date.")


class ExpenseTransaction(TimeStampedModel):
    EXPENSE_TYPE_CHOICES = [
        ("operating", "Operating Expense"),
        ("capital", "Capital Expenditure"),
    ]

    PAYMENT_METHOD_CHOICES = [
        ("cash", "Cash"),
        ("bank_transfer", "Bank Transfer"),
        ("mobile_wallet", "Mobile Wallet"),
        ("check", "Check"),
        ("other", "Other"),
    ]

    school_year = models.ForeignKey(
        SchoolYear,
        on_delete=models.PROTECT,
        related_name="expenses",
        blank=True,
        null=True,
    )
    recurring_profile = models.ForeignKey(
        RecurringExpenseProfile,
        on_delete=models.SET_NULL,
        related_name="generated_transactions",
        blank=True,
        null=True,
    )
    recurring_year = models.PositiveSmallIntegerField(blank=True, null=True)
    recurring_month = models.PositiveSmallIntegerField(blank=True, null=True)
    category = models.ForeignKey(ExpenseCategory, on_delete=models.PROTECT, related_name="expenses")
    expense_date = models.DateField(default=timezone.localdate)
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    expense_type = models.CharField(max_length=20, choices=EXPENSE_TYPE_CHOICES, default="operating")
    method = models.CharField(max_length=30, choices=PAYMENT_METHOD_CHOICES, default="cash")
    reference = models.CharField(max_length=120, blank=True)
    vendor = models.CharField(max_length=150, blank=True)
    paid_by = models.CharField(max_length=150, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-expense_date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["recurring_profile", "recurring_year", "recurring_month"],
                name="unique_recurring_profile_per_month",
            ),
        ]
        indexes = [
            models.Index(fields=["expense_date"]),
            models.Index(fields=["expense_type"]),
            models.Index(fields=["method"]),
            models.Index(fields=["category"]),
        ]

    def __str__(self):
        return f"{self.expense_date} - {self.description} - {self.amount}"


class Attendance(TimeStampedModel):
    STATUS_CHOICES = [
        ("present", "Present"),
        ("late", "Late"),
        ("absent", "Absent"),
        ("excused", "Excused"),
    ]

    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="attendance_records")
    attendance_date = models.DateField(default=timezone.localdate)
    time_in = models.TimeField(blank=True, null=True)
    time_out = models.TimeField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="present")
    notes = models.TextField(blank=True)
    scanned_by = models.ForeignKey(
        Teacher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="scanned_attendance_records",
    )

    class Meta:
        ordering = ["-attendance_date", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["enrollment", "attendance_date"],
                name="unique_attendance_per_enrollment_per_day",
            )
        ]
        indexes = [
            models.Index(fields=["attendance_date"]),
            models.Index(fields=["status"]),
            models.Index(fields=["enrollment", "attendance_date"]),
        ]

    def __str__(self):
        return f"{self.enrollment.student.full_name} - {self.attendance_date} - {self.status}"


class ActivityCategory(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class Activity(TimeStampedModel):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="activities")
    category = models.ForeignKey(ActivityCategory, on_delete=models.PROTECT, related_name="activities")
    title = models.CharField(max_length=150)
    observation = models.TextField(help_text="Teacher observation or Montessori progress note")
    activity_date = models.DateField(default=timezone.localdate)
    recorded_by = models.ForeignKey(
        Teacher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_activities",
    )

    class Meta:
        ordering = ["-activity_date", "-created_at"]
        indexes = [
            models.Index(fields=["activity_date"]),
            models.Index(fields=["category"]),
            models.Index(fields=["enrollment"]),
        ]

    def __str__(self):
        return f"{self.enrollment.student.full_name} - {self.title}"


class StudentPromotion(TimeStampedModel):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="promotions")
    from_enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.PROTECT,
        related_name="promotions_from",
    )
    to_enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.PROTECT,
        related_name="promotions_to",
    )
    promoted_on = models.DateField(default=timezone.localdate)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ["-promoted_on", "-created_at"]
        indexes = [
            models.Index(fields=["student"]),
            models.Index(fields=["promoted_on"]),
        ]

    def __str__(self):
        return f"{self.student.full_name} promoted on {self.promoted_on}"