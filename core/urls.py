# core/urls.py
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
################Student URLs################
    path("students/", views.student_list, name="student_list"),
    path("students/<str:student_id>/", views.student_detail, name="student_detail"),

################Teacher URLs################
    path("teachers/", views.teacher_list, name="teacher_list"),

################Class URLs################
    path("classes/", views.class_list, name="class_list"),

################Portal URLs################
    path("portal/students/", views.student_portal, name="student_portal"),

################Activity URLs################
    path("activities/", views.activity_list, name="activity_list"),

################Report URLs################
    path("reports/", views.report_dashboard, name="report_dashboard"),

################Billing URLs################
    path("billing/", views.billing_dashboard, name="billing_dashboard"),
    path("billing/<int:billing_id>/", views.billing_detail, name="billing_detail"),
    path("billing/<int:billing_id>/invoice/", views.billing_invoice_print, name="billing_invoice_print"),
    path("billing/payments/<int:payment_id>/receipt/", views.payment_receipt_print, name="payment_receipt_print"),

################Accounting URLs################
    path("accounting/", views.accounting_dashboard, name="accounting_dashboard"),
    path("accounting/receivables/", views.accounting_receivables, name="accounting_receivables"),
    path("accounting/collections/", views.accounting_collections, name="accounting_collections"),
    path("accounting/expenses/", views.accounting_expenses, name="accounting_expenses"),
    path("accounting/expenses/new/", views.accounting_expense_create, name="accounting_expense_create"),
    path("accounting/expenses/print/", views.accounting_expenses_print, name="accounting_expenses_print"),
    path("accounting/expenses/<int:expense_id>/voucher/", views.expense_voucher_print, name="expense_voucher_print"),
    path("accounting/expenses/recurring/", views.accounting_recurring_expenses, name="accounting_recurring_expenses"),
    path("accounting/expenses/recurring/new/", views.accounting_recurring_expense_create, name="accounting_recurring_expense_create"),
    path("accounting/expenses/recurring/run/", views.accounting_recurring_expenses_run, name="accounting_recurring_expenses_run"),
    path("accounting/profit-loss/", views.accounting_profit_loss, name="accounting_profit_loss"),

################Scanner URLs################
    path("scanner/", views.scanner_page, name="scanner_page"),
    
################Attendance URLs################   
    path("attendance/scan/", views.mark_attendance, name="mark_attendance"),
    path("attendance/monitor/", views.attendance_monitor, name="attendance_monitor"),


]