# test_full_integration.py
import os
import django

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecomm.settings')

# Setup Django
django.setup()

from django.conf import settings
import razorpay

print("🚀 Testing Full Integration...")
print("=" * 40)

print(f"Key from settings: {settings.RAZORPAY_KEY_ID}")
print(f"Secret from settings: {'*' * len(settings.RAZORPAY_KEY_SECRET) if settings.RAZORPAY_KEY_SECRET else 'MISSING'}")

if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
    print("❌ Keys missing in settings!")
    exit()

try:
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    
    # Test 1: Simple API call
    payments = client.payment.all({'count': 1})
    print("✅ Test 1 passed: Authentication working")
    
    # Test 2: Create a test order (₹10)
    order = client.order.create({
        "amount": 1000,  # 1000 paise = ₹10
        "currency": "INR",
        "receipt": "test_receipt_001",
        "payment_capture": 1
    })
    print("✅ Test 2 passed: Order creation working")
    print(f"Order ID: {order['id']}")
    
except Exception as e:
    print(f"❌ Integration failed: {e}")