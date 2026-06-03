from django.contrib import admin
from .models import (
    SchoolYear,
    Parent,
    Teacher,
    ClassRoom,
    Student,
    Enrollment,
    FeeStructure,
    EnrollmentBilling,
    Payment,
    ExpenseCategory,
    ExpenseTransaction,
    RecurringExpenseProfile,
    Attendance,
    ActivityCategory,
    Activity,
    StudentPromotion,
)

admin.site.register(SchoolYear)
admin.site.register(Parent)
admin.site.register(Teacher)
admin.site.register(ClassRoom)


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ("name", "school_year", "classroom", "is_active", "total_amount")
    list_filter = ("school_year", "classroom", "is_active")
    search_fields = ("name", "school_year__name", "classroom__name")


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    fields = ("amount", "payment_date", "method", "reference", "received_by")


@admin.register(EnrollmentBilling)
class EnrollmentBillingAdmin(admin.ModelAdmin):
    list_display = ("invoice_number", "student_name", "school_year_name", "classroom_name", "payment_status", "balance_due_display", "validated_at")
    list_filter = ("payment_status", "fee_structure__school_year", "fee_structure__classroom")
    search_fields = ("invoice_number", "enrollment__student__first_name", "enrollment__student__last_name", "enrollment__student__student_id")
    inlines = [PaymentInline]

    def student_name(self, obj):
        return obj.enrollment.student.full_name

    student_name.short_description = "Student"

    def school_year_name(self, obj):
        return obj.enrollment.school_year.name

    school_year_name.short_description = "School Year"

    def classroom_name(self, obj):
        return obj.enrollment.classroom.name

    classroom_name.short_description = "Classroom"

    def balance_due_display(self, obj):
        return f"{obj.balance_due:.2f}"

    balance_due_display.short_description = "Balance Due"


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("billing", "amount", "payment_date", "method", "reference")
    list_filter = ("method", "payment_date")
    search_fields = ("billing__invoice_number", "billing__enrollment__student__student_id", "reference")


@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(ExpenseTransaction)
class ExpenseTransactionAdmin(admin.ModelAdmin):
    list_display = ("expense_date", "description", "category", "expense_type", "method", "amount", "school_year")
    list_filter = ("expense_type", "method", "category", "school_year")
    search_fields = ("description", "reference", "vendor", "paid_by")
    date_hierarchy = "expense_date"


@admin.register(RecurringExpenseProfile)
class RecurringExpenseProfileAdmin(admin.ModelAdmin):
    list_display = ("description", "category", "amount", "day_of_month", "method", "is_active")
    list_filter = ("is_active", "expense_type", "method", "category", "school_year")
    search_fields = ("description", "vendor", "paid_by")

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'first_name', 'last_name', 'is_active')

admin.site.register(Enrollment)
admin.site.register(Attendance)
admin.site.register(ActivityCategory)
admin.site.register(Activity)
admin.site.register(StudentPromotion)