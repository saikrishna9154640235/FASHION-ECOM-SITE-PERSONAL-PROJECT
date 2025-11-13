from django.urls import path
from . import views

app_name = "products"   # good practice for namespacing

urlpatterns = [
    # View cart and apply coupons / payment
    path('cart/', views.cart_items, name='cart_items'),   
    path('genai/', views.product_view, name='genai'),   # <-- moved up


    # Get product by slug
    path("<slug:slug>/", views.get_product, name="get_product"),

    # Add product to cart
    path("additems/<uuid:product_uid>/", views.add_cart, name="add_cart"),

    # Remove product from cart
    path("cart_items_remove/<uuid:remove>/", views.cart_items_remove, name="cart_items_remove"),

    # Remove coupon from cart
    path("remove_coupon/<uuid:remove_coupon>/", views.remove_cart_coupon, name="remove_cart_coupon"),

    # Payment success
    path("success/", views.success, name="success"),
    
    

]
