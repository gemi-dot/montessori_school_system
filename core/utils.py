# core/utils.py
from io import BytesIO

import qrcode
from django.core.files.base import ContentFile


def generate_student_qr_code(student):
    """
    Generate a QR image for a student using the student_id.
    Saves the image to student.qr_code without immediately triggering
    another save loop.
    """
    qr_data = student.student_id

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    buffer = BytesIO()
    img.save(buffer, format="PNG")
    file_name = f"student_{student.student_id}.png"

    student.qr_code.save(
        file_name,
        ContentFile(buffer.getvalue()),
        save=False,
    )