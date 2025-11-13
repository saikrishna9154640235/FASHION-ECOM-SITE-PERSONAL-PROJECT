# test_razorpay.py
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'your_project_name.settings')
django.setup()

import razorpay
from django.conf import settings

print("🔑 Testing Razorpay API Keys...")
print("=" * 50)

# Check if keys are loaded from environment
print(f"RAZORPAY_KEY_ID from env: {os.environ.get('RAZORPAY_KEY_ID')}")
print(f"RAZORPAY_KEY_SECRET from env: {os.environ.get('RAZORPAY_KEY_SECRET')}")

# Check if keys are in settings
print(f"RAZORPAY_KEY_ID from settings: {settings.RAZORPAY_KEY_ID}")
print(f"RAZORPAY_KEY_SECRET from settings: {settings.RAZORPAY_KEY_SECRET}")

# Test authentication
try:
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    # Make a simple API call to test authentication
    payments = client.payment.all({'count': 1})
    print("✅ SUCCESS: Razorpay authentication working!")
    print(f"Payment count: {payments['count']}")
except Exception as e:
    print(f"❌ ERROR: Authentication failed - {e}")
    print("Please check:")
    print("1. Your .env file format")
    print("2. Key values in Razorpay dashboard")
    print("3. python-dotenv installation")