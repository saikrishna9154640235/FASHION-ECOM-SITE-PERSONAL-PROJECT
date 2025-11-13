from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseRedirect, HttpResponse
from django.contrib import messages
from django.db.models import Count
from django.conf import settings
from django.urls import reverse
from razorpay import Client

from .models import Product, Cart, Cartitems, Coupon


def get_product(request, slug):
    product = get_object_or_404(Product, slug=slug)
    total_items = Cartitems.objects.filter(product=product).aggregate(
        total_items=Count('product')
    )['total_items'] or 0
    context = {
        "product": product,
        "total_items": total_items,
    }
    return render(request, 'products/product.html', context)


def add_cart(request, product_uid):
    if not request.user.is_authenticated:
        messages.error(request, "⚠️ Please log in to add items to your cart.")
        return redirect(reverse('login'))

    product = get_object_or_404(Product, uid=product_uid)
    cart, _ = Cart.objects.get_or_create(user=request.user, is_paid=False)
    cart_item = Cartitems.objects.filter(cart=cart, product=product).first()
    if cart_item:
        cart_item.quantity += 1
        cart_item.save()
    else:
        Cartitems.objects.create(cart=cart, product=product, quantity=1)

    messages.success(request, f"✅ {product.product_name} added to your cart 🛒")
    return redirect('products:cart_items')


# def cart_items(request):
#     if not request.user.is_authenticated:
#         messages.error(request, "🔑 Please log in to view your cart.")
#         return redirect(reverse('login'))

#     cart = Cart.objects.filter(user=request.user, is_paid=False).first()
#     if not cart:
#         return render(request, 'cart_item/cart.html', {
#             "cart": None,
#             "cart_items": [],
#             "total_price": 0
#         })

#     cart_items = cart.cart_items.all()
#     total_price = cart.get_cart_total() or 0

#     if request.method == 'POST':
#         coupon_code = request.POST.get('coupon', '').strip()
#         coupon_qs = Coupon.objects.filter(coupon_code__iexact=coupon_code)

#         if not coupon_qs.exists():
#             messages.warning(request, "❌ Invalid coupon code.")
#             return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

#         coupon_obj = coupon_qs.first()
#         if cart.coupon:
#             messages.warning(request, "⚠️ A coupon is already applied.")
#             return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

#         if total_price < coupon_obj.minimum_amount:
#             messages.warning(request, "💰 Coupon not applicable for this total amount.")
#             return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

#         cart.coupon = coupon_obj
#         cart.save()
#         messages.success(request, f"🎉 Coupon '{coupon_obj.coupon_code}' applied!")

#     client = Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
#     payment = client.order.create({
#     'amount': int(total_price * 100),
#     'currency': 'INR',
#     'payment_capture': 1,
#     })

#     cart.razor_pay_order_id = payment['id']
#     cart.save()

#     context = {
#         "cart": cart,
#         "cart_items": cart_items,
#         "total_price": total_price,
#         "payment": payment,
#     }
#     return render(request, 'cart_item/cart.html', context)
















from django.shortcuts import render, redirect
from django.contrib import messages
from django.urls import reverse
from django.http import HttpResponseRedirect
import razorpay
from django.conf import settings
from .models import Cart, Coupon
import time

def cart_items(request):
    if not request.user.is_authenticated:
        messages.error(request, "🔑 Please log in to view your cart.")
        return redirect(reverse('login'))

    cart = Cart.objects.filter(user=request.user, is_paid=False).first()
    if not cart:
        return render(request, 'cart_item/cart.html', {
            "cart": None,
            "cart_items": [],
            "total_price": 0,
            "razorpay_available": False
        })

    cart_items = cart.cart_items.all()
    total_price = cart.get_cart_total() or 0  

    # Debug prints
    print(f"Cart total: ₹{total_price}")
    print(f"Cart items count: {cart_items.count()}")

    if request.method == 'POST':
        coupon_code = request.POST.get('coupon', '').strip()
        coupon_qs = Coupon.objects.filter(coupon_code__iexact=coupon_code)

        if not coupon_qs.exists():
            messages.warning(request, "❌ Invalid coupon code.")
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

        coupon_obj = coupon_qs.first()

        if cart.coupon:
            messages.warning(request, "⚠️ A coupon is already applied.")
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

        if total_price < coupon_obj.minimum_amount:
            messages.warning(request, "💰 Coupon not applicable for this total amount.")
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

        cart.coupon = coupon_obj
        cart.save()
        messages.success(request, f"🎉 Coupon '{coupon_obj.coupon_code}' applied!")
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
    
    # Recalculate total price after potential coupon changes
    total_price = cart.get_cart_total() or 0
    print(f"Final total price: ₹{total_price}")

    # Initialize Razorpay variables
    payment = None
    razorpay_available = False
    razorpay_error = None

    # Only create Razorpay order if total price is greater than 0
    if total_price > 0:
        try:
            print("Razorpay Keys:", settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
            
            # Check if keys are set
            if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
                razorpay_error = "Razorpay keys not configured"
                messages.warning(request, "⚠️ Payment gateway is not configured properly.")
            else:
                client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
                
                order_amount = int(total_price * 100)  # in paise
                print(f"Order amount in paise: {order_amount}")
                
                # Razorpay minimum amount is 100 paise (₹1) for test mode
                if order_amount < 100:
                    messages.info(request, "ℹ️ Add more items to proceed with payment (minimum ₹1 required).")
                    order_amount = 100  # Set to minimum for testing
                
                order_currency = "INR"
                
                # FIXED: Shorter receipt ID (max 40 characters)
                order_receipt = f"cart_{cart.pk}_{int(time.time())}"[:40]  # Truncate to 40 chars
                print(f"Receipt ID: {order_receipt} (Length: {len(order_receipt)})")

                order = client.order.create({
                    "amount": order_amount,
                    "currency": order_currency,
                    "receipt": order_receipt,
                    "payment_capture": 1
                })

                print(f"Razorpay order created: {order}")
                
                cart.razor_pay_order_id = order['id']
                cart.save()
                
                payment = order
                razorpay_available = True

        except Exception as e:
            error_message = str(e)
            razorpay_error = error_message
            print(f"Razorpay Error: {error_message}")
            
            # Specific error handling
            if "Authentication failed" in error_message:
                messages.error(request, "❌ Payment authentication failed. Please check your Razorpay API keys.")
            elif "receipt: the length must be no more than 40" in error_message:
                messages.error(request, "❌ Payment system error. Please try again.")
            elif "amount must be at least" in error_message:
                messages.error(request, "💰 Order amount is too small for payment.")
            else:
                messages.error(request, f"❌ Payment error: {error_message}")

    context = {
        "cart": cart,
        "cart_items": cart_items,
        "total_price": total_price,
        "payment": payment,                     
        "razorpay_key": settings.RAZORPAY_KEY_ID,
        "razorpay_available": razorpay_available,
        "razorpay_error": razorpay_error
    }
    return render(request, 'cart_item/cart.html', context)







# from django.shortcuts import render, redirect
# from django.contrib import messages
# from django.urls import reverse
# from django.http import HttpResponseRedirect
# import razorpay
# from django.conf import settings
# from .models import Cart, Coupon

# def cart_items(request):
#     if not request.user.is_authenticated:
#         messages.error(request, "🔑 Please log in to view your cart.")
#         return redirect(reverse('login'))

#     cart = Cart.objects.filter(user=request.user, is_paid=False).first()
#     if not cart:
#         return render(request, 'cart_item/cart.html', {
#             "cart": None,
#             "cart_items": [],
#             "total_price": 0,
#         })

#     cart_items = cart.cart_items.all()
#     total_price = cart.get_cart_total() or 0  

#     if request.method == 'POST':
#         coupon_code = request.POST.get('coupon', '').strip()
#         coupon_qs = Coupon.objects.filter(coupon_code__iexact=coupon_code)

#         if not coupon_qs.exists():
#             messages.warning(request, "❌ Invalid coupon code.")
#             return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

#         coupon_obj = coupon_qs.first()

#         if cart.coupon:
#             messages.warning(request, "⚠️ A coupon is already applied.")
#             return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

#         if total_price < coupon_obj.minimum_amount:
#             messages.warning(request, "💰 Coupon not applicable for this total amount.")
#             return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

#         cart.coupon = coupon_obj
#         cart.save()
#         messages.success(request, f"🎉 Coupon '{coupon_obj.coupon_code}' applied!")
#     print(settings.RAZORPAY_KEY_ID,settings.RAZORPAY_KEY_SECRET)
#     total_price = cart.get_cart_total() or 0  

#     client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


#     order_amount = int(total_price * 100)  # in paise
#     order_currency = "INR"
#     order_receipt = f"order_rcptid_{cart.pk}"

#     order = client.order.create({
#         "amount": order_amount,
#         "currency": order_currency,
#         "receipt": order_receipt,
#         "payment_capture": 1
#     })

#     cart.razor_pay_order_id = order['id']
#     cart.save()

#     context = {
#         "cart": cart,
#         "cart_items": cart_items,
#         "total_price": total_price,
#         "payment": order,                     
#         "razorpay_key": settings.RAZORPAY_KEY_ID,  
#     }
#     return render(request, 'cart_item/cart.html', context)

























# def cart_items(request):
#     if not request.user.is_authenticated:
#         messages.error(request, "Login to view your cart 🛒")
#         return redirect(reverse('login'))

#     cart = Cart.objects.filter(user=request.user, is_paid=False).first()
#     if not cart:
#         return render(request, 'cart_item/cart.html', {
#             "cart": None,
#             "cart_items": [],
#             "total_price": 0,
#         })

#     cart_items = cart.cart_items.all()
#     total_price = cart.get_cart_total() or 0  

#     # ✅ Handle coupon apply
#     if request.method == 'POST':
#         coupon_code = request.POST.get('coupon', '').strip()
#         coupon_qs = Coupon.objects.filter(coupon_code__iexact=coupon_code)

#         if not coupon_qs.exists():
#             messages.warning(request, "❌ Invalid coupon.")
#             return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

#         coupon_obj = coupon_qs.first()

#         if cart.coupon:
#             messages.warning(request, "⚠️ Coupon already applied.")
#             return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

#         if total_price < coupon_obj.minimum_amount:
#             messages.warning(request, "⚠️ Coupon not applicable for this amount.")
#             return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

#         cart.coupon = coupon_obj
#         cart.save()
#         messages.success(request, "🎉 Coupon applied successfully!")

#     context = {
#         "cart": cart,
#         "cart_items": cart_items,
#         "total_price": total_price,
#     }
#     return render(request, 'cart_item/cart.html', context)



























def cart_items_remove(request, remove):
    cart_item = get_object_or_404(Cartitems, uid=remove)
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
        messages.info(request, f"➖ Reduced {cart_item.product.product_name} quantity by 1")
    else:
        cart_item.delete()
        messages.info(request, f"🗑️ Removed {cart_item.product.product_name} from cart")
    return redirect('products:cart_items')


def remove_cart_coupon(request, remove_coupon):
    cart = get_object_or_404(Cart, uid=remove_coupon)
    cart.coupon = None
    cart.save()
    messages.success(request, "🎟️ Coupon removed successfully.")
    return HttpResponseRedirect(request.META.get('HTTP_REFERER'))


def success(request):
    order_id = request.GET.get('order_id')
    cart = get_object_or_404(Cart, razor_pay_order_id=order_id)
    cart.is_paid = True
    cart.save()
    return HttpResponse("🎉 Payment successful! Thank you for your purchase 🛍️")







from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from openai import OpenAI
from django.conf import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

@csrf_exempt
def product_view(request):
    if request.method == "POST":
        user_input = request.POST.get("ai")
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that explains product details."},
                {"role": "user", "content": user_input},
            ]
        )

        answer = response.choices[0].message.content
        return render(request, "products/gen.html", {"productdetails": answer})
    
    return render(request, "products/gen.html")





# from django.shortcuts import render
# from django.views.decorators.csrf import csrf_exempt
# from gpt4all import GPT4All

# # Load the GPT4All model once
# model = GPT4All("ggml-gpt4all-j-v1.3-groovy")  # path to downloaded model

# @csrf_exempt
# def product_view(request):
#     response_text = ""
#     if request.method == "POST":
#         user_input = request.POST.get("ai")  # get query from user

#         # Generate response from the model
#         response_text = model.generate(user_input)

#     return render(request, "products/gen.html", {"productdetails": response_text})
