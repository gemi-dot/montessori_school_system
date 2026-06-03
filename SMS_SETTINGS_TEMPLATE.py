# Add this to your config/settings.py file

# ============================================================================
# SMS NOTIFICATION SETTINGS
# ============================================================================
# Configure SMS notifications for student attendance (QR code scanning)

# Enable/Disable SMS notifications
SMS_ENABLED = True

# School name displayed in SMS messages
SCHOOL_NAME = 'Montessori School'

# SMS Provider: 'dummy', 'http_gateway', 'twilio', 'africastalking', 'nexmo'
SMS_PROVIDER = 'http_gateway'


# --- HTTP GATEWAY (Android SMS Gateway) ---
# Use this if you have an Android device running an SMS Gateway app
# Popular apps: SMS Gateway HTTP Server, Android SMS Gateway, SMS Relay
#
# Configuration:
# 1. Install SMS Gateway app on Android device
# 2. Start the app to get the gateway URL (e.g., http://192.168.1.100:8080/send-sms)
# 3. Set HTTP_GATEWAY_URL below with your device's IP address

HTTP_GATEWAY_URL = 'http://192.168.1.100:8080/send-sms'  # Change to your Android device IP
HTTP_GATEWAY_AUTH_KEY = ''  # Leave empty or add if your app requires authentication
HTTP_GATEWAY_TIMEOUT = 10  # Timeout in seconds
HTTP_GATEWAY_VERIFY_SSL = False  # Set to False for local network
HTTP_GATEWAY_CUSTOM_PARAMS = {
    # Add any custom parameters your specific gateway app requires
    # Examples:
    # 'api_key': 'your_api_key',
    # 'sender_id': 'School',
}


# --- TWILIO CLOUD SMS SERVICE ---
# For production/cloud setup
# Get credentials from https://www.twilio.com
# 
# BEST PRACTICE: Use environment variables
# export TWILIO_ACCOUNT_SID='your_account_sid'
# export TWILIO_AUTH_TOKEN='your_auth_token'  
# export TWILIO_PHONE_NUMBER='+1234567890'

import os

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', None)
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', None)
TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER', None)

# Uncomment below to hardcode credentials (NOT RECOMMENDED):
# TWILIO_ACCOUNT_SID = 'ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'
# TWILIO_AUTH_TOKEN = 'your_auth_token_here'
# TWILIO_PHONE_NUMBER = '+1234567890'


# --- AFRICA'S TALKING SMS SERVICE ---
# For Africa-based deployments
# Get credentials from https://africastalking.com

AFRICASTALKING_USERNAME = os.getenv('AFRICASTALKING_USERNAME', None)
AFRICASTALKING_API_KEY = os.getenv('AFRICASTALKING_API_KEY', None)

# Uncomment to hardcode:
# AFRICASTALKING_USERNAME = 'you@example.com'
# AFRICASTALKING_API_KEY = 'your_api_key_here'


# --- NEXMO/VONAGE SMS SERVICE ---
# For Nexmo/Vonage provide SMS services
# Get credentials from https://dashboard.nexmo.com

NEXMO_API_KEY = os.getenv('NEXMO_API_KEY', None)
NEXMO_API_SECRET = os.getenv('NEXMO_API_SECRET', None)
NEXMO_FROM_NAME = 'School'  # Display name in SMS

# Uncomment to hardcode:
# NEXMO_API_KEY = 'your_api_key'
# NEXMO_API_SECRET = 'your_api_secret'


# ============================================================================
# TESTING
# ============================================================================
# To test SMS without sending real messages:
# 1. Set SMS_ENABLED = False
# 2. Set SMS_PROVIDER = 'dummy'
# Messages will be logged but not sent

# ============================================================================
