# test_django_settings.py
import os
import django

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecomm.settings')

# Setup Django
django.setup()

from django.conf import settings

print("⚙️ Testing Django Settings...")
print("=" * 40)

print(f"RAZORPAY_KEY_ID from settings: {settings.RAZORPAY_KEY_ID}")
print(f"RAZORPAY_KEY_SECRET from settings: {settings.RAZORPAY_KEY_SECRET}")

if settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_SECRET:
    print("✅ Django settings are loading keys correctly!")
else:
    print("❌ Keys not found in Django settings!")
    print("Check your settings.py file")