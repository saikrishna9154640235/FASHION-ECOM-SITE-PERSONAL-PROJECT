# test_razorpay_keys.py
import razorpay

print("🔑 Testing Razorpay Keys Directly...")
print("=" * 40)

# Your actual keys (copy exactly from .env)
KEY_ID = 'rzp_test_RA1gtJ4ilxXm59'
KEY_SECRET = 'gcHm2tTYKQqd7YgrKk9ORCal'

print(f"Testing Key: {KEY_ID}")
print(f"Testing Secret: {KEY_SECRET}")

try:
    client = razorpay.Client(auth=(KEY_ID, KEY_SECRET))
    # Simple test API call
    result = client.payment.all({'count': 1})
    print("✅ SUCCESS: Razorpay authentication working!")
    print(f"API Response: {result['count']} payments found")
except Exception as e:
    print(f"❌ FAILED: {e}")
    print("\n🔧 Possible solutions:")
    print("1. Check keys are copied exactly from Razorpay dashboard")
    print("2. Regenerate new keys in Razorpay")
    print("3. Check internet connection")
    print("4. Verify Razorpay account is active")