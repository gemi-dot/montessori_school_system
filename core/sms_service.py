"""
SMS Service for sending notifications to parents when students scan QR codes.
Supports multiple SMS gateway providers.
"""

import requests
import logging
from django.conf import settings
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class SMSService:
    """Main SMS service class with support for multiple providers."""
    
    def __init__(self):
        """Initialize SMS service with configured provider."""
        self.provider = getattr(settings, 'SMS_PROVIDER', 'dummy')
        self.enabled = getattr(settings, 'SMS_ENABLED', False)
        
    def send_attendance_notification(
        self, 
        student_name: str, 
        parents_phone_numbers: List[str],
        action_type: str = "time_in",
        time_str: str = "",
        classroom: str = ""
    ) -> Dict:
        """
        Send SMS notification to parents about student attendance.
        
        Args:
            student_name: Full name of the student
            parents_phone_numbers: List of parent phone numbers
            action_type: "time_in" or "time_out"
            time_str: Time of the action in HH:MM:SS format
            classroom: Classroom name
            
        Returns:
            Dict with status and details
        """
        if not self.enabled:
            logger.info("SMS notifications are disabled")
            return {"status": "disabled", "message": "SMS notifications are disabled"}
        
        if not parents_phone_numbers:
            logger.warning(f"No phone numbers found for student: {student_name}")
            return {"status": "error", "message": "No parent phone numbers available"}
        
        try:
            message = self._format_message(
                student_name=student_name,
                action_type=action_type,
                time_str=time_str,
                classroom=classroom
            )
            
            results = []
            for phone_number in parents_phone_numbers:
                if phone_number and phone_number.strip():
                    result = self._send_sms(phone_number.strip(), message)
                    results.append(result)
            
            success_count = sum(1 for r in results if r.get("status") == "success")
            failed_count = len(results) - success_count
            
            return {
                "status": "success" if success_count > 0 else "error",
                "sent": success_count,
                "failed": failed_count,
                "total": len(results),
                "details": results
            }
            
        except Exception as e:
            logger.error(f"Error sending SMS notification: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def _format_message(
        self, 
        student_name: str, 
        action_type: str = "time_in",
        time_str: str = "",
        classroom: str = ""
    ) -> str:
        """Format the SMS message content."""
        school_name = getattr(settings, 'SCHOOL_NAME', 'Montessori School')
        
        if action_type == "time_in":
            message = f"Hi! {student_name} has checked in at {school_name}"
        elif action_type == "time_out":
            message = f"Hi! {student_name} has checked out from {school_name}"
        else:
            message = f"{student_name} attendance recorded at {school_name}"
        
        if time_str:
            message += f" at {time_str}"
        if classroom:
            message += f" (Class: {classroom})"
        
        # Keep message under 160 characters for single SMS
        if len(message) > 160:
            message = message[:157] + "..."
        
        return message
    
    def _send_sms(self, phone_number: str, message: str) -> Dict:
        """Send SMS using configured provider."""
        if self.provider == "twilio":
            return self._send_twilio(phone_number, message)
        elif self.provider == "africastalking":
            return self._send_africastalking(phone_number, message)
        elif self.provider == "nexmo":
            return self._send_nexmo(phone_number, message)
        elif self.provider == "http_gateway":
            return self._send_http_gateway(phone_number, message)
        else:
            # Dummy provider for testing
            return {"status": "success", "message": "SMS sent (dummy mode)", "phone": phone_number}
    
    def _send_twilio(self, phone_number: str, message: str) -> Dict:
        """Send SMS via Twilio."""
        try:
            from twilio.rest import Client
            
            account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
            auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)
            from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', None)
            
            if not all([account_sid, auth_token, from_number]):
                return {"status": "error", "message": "Twilio credentials not configured", "phone": phone_number}
            
            client = Client(account_sid, auth_token)
            msg = client.messages.create(
                body=message,
                from_=from_number,
                to=phone_number
            )
            
            logger.info(f"SMS sent via Twilio to {phone_number}: {msg.sid}")
            return {
                "status": "success",
                "message": "SMS sent successfully",
                "phone": phone_number,
                "message_id": msg.sid,
                "provider": "twilio"
            }
            
        except Exception as e:
            logger.error(f"Twilio error: {str(e)}")
            return {"status": "error", "message": str(e), "phone": phone_number, "provider": "twilio"}
    
    def _send_africastalking(self, phone_number: str, message: str) -> Dict:
        """Send SMS via Africa's Talking."""
        try:
            import africastalking
            
            api_key = getattr(settings, 'AFRICASTALKING_API_KEY', None)
            username = getattr(settings, 'AFRICASTALKING_USERNAME', None)
            
            if not all([api_key, username]):
                return {"status": "error", "message": "Africa's Talking credentials not configured", "phone": phone_number}
            
            africastalking.initialize(username, api_key)
            sms = africastalking.SMS
            
            response = sms.send(message, [phone_number])
            
            logger.info(f"SMS sent via Africa's Talking to {phone_number}")
            return {
                "status": "success",
                "message": "SMS sent successfully",
                "phone": phone_number,
                "response": response,
                "provider": "africastalking"
            }
            
        except Exception as e:
            logger.error(f"Africa's Talking error: {str(e)}")
            return {"status": "error", "message": str(e), "phone": phone_number, "provider": "africastalking"}
    
    def _send_nexmo(self, phone_number: str, message: str) -> Dict:
        """Send SMS via Nexmo/Vonage."""
        try:
            from vonage import Client
            from vonage import MessageFailedException
            
            api_key = getattr(settings, 'NEXMO_API_KEY', None)
            api_secret = getattr(settings, 'NEXMO_API_SECRET', None)
            from_name = getattr(settings, 'NEXMO_FROM_NAME', 'School')
            
            if not all([api_key, api_secret]):
                return {"status": "error", "message": "Nexmo credentials not configured", "phone": phone_number}
            
            client = Client(key=api_key, secret=api_secret)
            
            response_data = client.sms.send_message(
                {
                    "to": phone_number,
                    "from": from_name,
                    "text": message,
                }
            )
            
            if response_data["messages"][0]["status"] == "0":
                logger.info(f"SMS sent via Nexmo to {phone_number}")
                return {
                    "status": "success",
                    "message": "SMS sent successfully",
                    "phone": phone_number,
                    "message_id": response_data["messages"][0]["message-id"],
                    "provider": "nexmo"
                }
            else:
                return {
                    "status": "error",
                    "message": f"Nexmo error: {response_data['messages'][0]['error-text']}",
                    "phone": phone_number,
                    "provider": "nexmo"
                }
            
        except Exception as e:
            logger.error(f"Nexmo error: {str(e)}")
            return {"status": "error", "message": str(e), "phone": phone_number, "provider": "nexmo"}
    
    def _send_http_gateway(self, phone_number: str, message: str) -> Dict:
        """
        Send SMS via HTTP Gateway (Android SMS Gateway or similar).
        
        This is useful for Android devices running an SMS gateway app
        that exposes an HTTP API.
        """
        try:
            gateway_url = getattr(settings, 'HTTP_GATEWAY_URL', None)
            gateway_method = str(getattr(settings, 'HTTP_GATEWAY_METHOD', 'POST')).upper()
            
            if not gateway_url:
                return {
                    "status": "error",
                    "message": "HTTP Gateway URL not configured",
                    "phone": phone_number
                }
            
            # Common payload keys used by Android SMS gateway apps.
            payload = {
                'phone': phone_number,
                'message': message,
            }

            auth_key = getattr(settings, 'HTTP_GATEWAY_AUTH_KEY', '')
            if auth_key:
                payload['key'] = auth_key
            
            # Add any additional custom parameters from settings
            custom_params = getattr(settings, 'HTTP_GATEWAY_CUSTOM_PARAMS', {})
            payload.update(custom_params)
            
            timeout = getattr(settings, 'HTTP_GATEWAY_TIMEOUT', 10)

            verify_ssl = getattr(settings, 'HTTP_GATEWAY_VERIFY_SSL', True)
            if gateway_method == 'GET':
                response = requests.get(
                    gateway_url,
                    params=payload,
                    timeout=timeout,
                    verify=verify_ssl,
                )
            else:
                response = requests.post(
                    gateway_url,
                    json=payload,
                    timeout=timeout,
                    verify=verify_ssl,
                )
            
            if response.status_code == 200:
                response_data = {}
                try:
                    response_data = response.json()
                except ValueError:
                    response_data = {"raw": response.text}

                if isinstance(response_data, dict) and response_data.get("success") is False:
                    error_text = response_data.get("error") or response_data.get("message") or "Gateway rejected request"
                    logger.error(f"HTTP Gateway rejected SMS for {phone_number}: {error_text}")
                    return {
                        "status": "error",
                        "message": str(error_text),
                        "phone": phone_number,
                        "provider": "http_gateway",
                        "response_code": response.status_code,
                        "response": response_data,
                    }

                logger.info(f"SMS sent via HTTP Gateway to {phone_number}")
                return {
                    "status": "success",
                    "message": (response_data.get("message") if isinstance(response_data, dict) else None) or "SMS sent successfully",
                    "phone": phone_number,
                    "provider": "http_gateway",
                    "response_code": response.status_code,
                    "response": response_data,
                }
            else:
                logger.error(f"HTTP Gateway returned status {response.status_code}: {response.text}")
                return {
                    "status": "error",
                    "message": f"HTTP Gateway error: {response.status_code}",
                    "phone": phone_number,
                    "provider": "http_gateway",
                    "response_code": response.status_code
                }
            
        except requests.exceptions.Timeout:
            logger.error(f"HTTP Gateway timeout for {phone_number}")
            return {
                "status": "error",
                "message": "HTTP Gateway timeout",
                "phone": phone_number,
                "provider": "http_gateway"
            }
        except requests.exceptions.ConnectionError as e:
            logger.error(f"HTTP Gateway connection error: {str(e)}")
            return {
                "status": "error",
                "message": f"Connection error: {str(e)}",
                "phone": phone_number,
                "provider": "http_gateway"
            }
        except Exception as e:
            logger.error(f"HTTP Gateway error: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "phone": phone_number,
                "provider": "http_gateway"
            }


# Initialize SMS service
sms_service = SMSService()
