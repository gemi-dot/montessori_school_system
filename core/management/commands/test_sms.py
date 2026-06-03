"""
Management command to test SMS gateway connectivity and sending.

Usage:
    python manage.py test_sms
    python manage.py test_sms --phone "+254712345678"
    python manage.py test_sms --student "John Doe" --phone "+254712345678"
"""

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from core.sms_service import sms_service
from core.models import Student, Parent


class Command(BaseCommand):
    help = 'Test SMS gateway connectivity and sending'

    def add_arguments(self, parser):
        parser.add_argument(
            '--phone',
            type=str,
            help='Phone number to test (e.g., +254712345678)',
            default=None
        )
        parser.add_argument(
            '--student',
            type=str,
            help='Student ID or name to use for test',
            default='Test Student'
        )
        parser.add_argument(
            '--classroom',
            type=str,
            help='Classroom name',
            default='Test Class'
        )
        parser.add_argument(
            '--action',
            type=str,
            choices=['time_in', 'time_out'],
            help='Action type',
            default='time_in'
        )
        parser.add_argument(
            '--with-parents',
            action='store_true',
            help='Use real parent phone numbers from database'
        )

    def handle(self, *args, **options):
        self.stdout.write('\n' + '='*70)
        self.stdout.write('SMS GATEWAY TEST')
        self.stdout.write('='*70 + '\n')

        # Get SMS service status
        from django.conf import settings
        sms_enabled = getattr(settings, 'SMS_ENABLED', False)
        sms_provider = getattr(settings, 'SMS_PROVIDER', 'dummy')

        self.stdout.write(f"SMS Service Status:")
        self.stdout.write(f"  Enabled: {self.color_bool(sms_enabled)}")
        self.stdout.write(f"  Provider: {sms_provider}")
        
        if not sms_enabled:
            self.stdout.write(
                self.style.WARNING(
                    '\n⚠️  SMS is disabled. Set SMS_ENABLED = True in settings.py'
                )
            )
            return

        # Get phone numbers
        phone_numbers = []
        
        if options.get('with_parents'):
            try:
                parents = Parent.objects.filter(is_active=True).exclude(phone__isnull=True).exclude(phone='')
                phone_numbers = [p.phone for p in parents[:3]]
                
                if phone_numbers:
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ Using {len(phone_numbers)} real parent phone numbers')
                    )
                    for pn in phone_numbers:
                        self.stdout.write(f'  - {pn}')
                else:
                    self.stdout.write(
                        self.style.WARNING('⚠️  No parent phone numbers found in database')
                    )
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ Error retrieving parents: {e}'))
                return
        
        if not phone_numbers:
            if options.get('phone'):
                phone_numbers = [options['phone']]
            else:
                phone_numbers = ['+254712345678']  # Default test number
        
        # Prepare test data
        student_name = options.get('student', 'Test Student')
        classroom = options.get('classroom', 'Test Class')
        action_type = options.get('action', 'time_in')
        time_str = timezone.localtime().strftime("%H:%M")

        self.stdout.write(f"\nTest Parameters:")
        self.stdout.write(f"  Student: {student_name}")
        self.stdout.write(f"  Classroom: {classroom}")
        self.stdout.write(f"  Action: {action_type}")
        self.stdout.write(f"  Time: {time_str}")
        self.stdout.write(f"  Recipients: {len(phone_numbers)}")
        
        # Send test SMS
        self.stdout.write(f"\nSending SMS...")
        
        try:
            result = sms_service.send_attendance_notification(
                student_name=student_name,
                parents_phone_numbers=phone_numbers,
                action_type=action_type,
                time_str=time_str,
                classroom=classroom
            )

            # Display results
            self.stdout.write(f"\n{'='*70}")
            if result.get('status') == 'success':
                self.stdout.write(self.style.SUCCESS('✓ SUCCESS: SMS sent'))
            elif result.get('status') == 'disabled':
                self.stdout.write(self.style.WARNING('⚠️  SMS is disabled in settings'))
            else:
                self.stdout.write(self.style.ERROR(f'✗ FAILED: {result.get("message")}'))

            self.stdout.write(f"{'='*70}\n")
            
            self.stdout.write("Details:")
            self.stdout.write(f"  Total Recipients: {result.get('total', 0)}")
            self.stdout.write(f"  Successfully Sent: {result.get('sent', 0)}")
            self.stdout.write(f"  Failed: {result.get('failed', 0)}")

            if result.get('details'):
                self.stdout.write(f"\n  Results per recipient:")
                for detail in result['details']:
                    status_str = "✓" if detail.get('status') == 'success' else "✗"
                    phone = detail.get('phone', 'unknown')
                    message = detail.get('message', 'Unknown')
                    self.stdout.write(f"    {status_str} {phone}: {message}")

            if result.get('message'):
                self.stdout.write(f"\nMessage: {result.get('message')}")

            self.stdout.write(f"\n{'='*70}\n")

            # Recommendations
            if result.get('status') == 'success':
                self.stdout.write(
                    self.style.SUCCESS(
                        '✓ SMS gateway is working correctly!\n'
                        'You can now enable SMS notifications for students.'
                    )
                )
            else:
                self.stdout.write(
                    self.style.ERROR(
                        '✗ SMS gateway test failed.\n'
                        'Check your configuration and try again.'
                    )
                )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(
                    f'✗ Unexpected error: {str(e)}\n'
                    'Please check the error message above.'
                )
            )

    def color_bool(self, value):
        """Colorize boolean value."""
        if value:
            return self.style.SUCCESS('True ✓')
        else:
            return self.style.ERROR('False ✗')
