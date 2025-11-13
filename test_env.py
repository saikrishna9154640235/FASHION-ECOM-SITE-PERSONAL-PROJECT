# test_env.py
import os
from dotenv import load_dotenv

print("🔍 Testing .env file loading...")
print("=" * 40)

# Load environment variables
load_dotenv()

# Check Razorpay keys
key_id = os.environ.get('RAZORPAY_KEY_ID')
key_secret = os.environ.get('RAZORPAY_KEY_SECRET')

print(f"RAZORPAY_KEY_ID: {key_id}")
print(f"RAZORPAY_KEY_SECRET: {key_secret}")

if key_id and key_secret:
    print("✅ .env file is loading correctly!")
else:
    print("❌ .env file NOT loading or keys missing!")
    print("Check:")
    print("1. .env file exists in project root")
    print("2. File content: RAZORPAY_KEY_ID=rzp_test_...")
    print("3. No quotes or spaces around values")