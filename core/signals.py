# core/signals.py
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Enrollment, EnrollmentBilling, FeeStructure, Payment, Student
from .utils import generate_student_qr_code


@receiver(post_save, sender=Student)
def create_student_qr_code(sender, instance, created, **kwargs):
    """
    Auto-generate QR code when a student is first created.
    Also regenerate if student exists but qr_code is missing.
    """
    should_generate = created or not instance.qr_code

    if should_generate:
        generate_student_qr_code(instance)
        Student.objects.filter(pk=instance.pk).update(qr_code=instance.qr_code.name)


@receiver(post_save, sender=Enrollment)
def create_enrollment_billing(sender, instance, created, **kwargs):
    if not created:
        return

    fee_structure = (
        FeeStructure.objects.filter(is_active=True, school_year=instance.school_year, classroom=instance.classroom)
        .order_by("-created_at")
        .first()
    )

    if not fee_structure:
        fee_structure = (
            FeeStructure.objects.filter(is_active=True, school_year=instance.school_year, classroom__isnull=True)
            .order_by("-created_at")
            .first()
        )

    billing = EnrollmentBilling.objects.create(enrollment=instance, fee_structure=fee_structure)
    billing.recalculate_status(save=True)


@receiver(post_save, sender=Payment)
@receiver(post_delete, sender=Payment)
def refresh_billing_status(sender, instance, **kwargs):
    billing = getattr(instance, "billing", None)
    if billing:
        billing.recalculate_status(save=True)