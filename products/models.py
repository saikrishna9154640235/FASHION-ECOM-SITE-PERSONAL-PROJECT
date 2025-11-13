from django.db import models
from django.db.models import Sum, F
from django.utils.text import slugify
from django.contrib.auth.models import User
from base.models import basemodel


class Category(basemodel):
    category_name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, null=True, blank=True)
    category_image = models.ImageField(upload_to="categories")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.category_name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.category_name


class Colorvariant(basemodel):
    color_name = models.CharField(max_length=100)
    color_price = models.IntegerField(default=1)

    def __str__(self):
        return self.color_name


class Sizevariant(basemodel):
    size_name = models.CharField(max_length=100)
    size_price = models.IntegerField(default=1)

    def __str__(self):
        return self.size_name


class Product(basemodel):
    product_name = models.CharField(max_length=100)
    size_price = models.IntegerField(default=1)
    slug = models.SlugField(unique=True, null=True, blank=True)

    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products")
    product_price = models.IntegerField(default=100)
    product_description = models.TextField()
    color_variant = models.ManyToManyField(Colorvariant, blank=True)
    size_variant = models.ManyToManyField(Sizevariant, blank=True, related_name='size_variants')
    qunatity = models.IntegerField(default=1)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.product_name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.product_name


class productimage(basemodel):   # ✅ kept same name as you had
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products")


class Coupon(basemodel):
    coupon_code = models.CharField(max_length=10, unique=True)
    is_expired = models.BooleanField(default=False)
    discount_price = models.IntegerField(default=100)   # ✅ fixed typo
    minimum_amount = models.IntegerField(default=100)

    def __str__(self):
        return self.coupon_code


class Cart(basemodel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="carts")
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True)
    is_paid = models.BooleanField(default=False)

    # ✅ increased length to avoid Razorpay truncation
    razor_pay_order_id = models.CharField(max_length=255, null=True, blank=True)
    razor_pay_payment_id = models.CharField(max_length=255, null=True, blank=True)
    razor_pay_payment_signature = models.CharField(max_length=255, null=True, blank=True)

    def get_cart_total(self):
        cart_total = self.cart_items.aggregate(
            total=Sum(F("product__product_price") * F("quantity"))
        )["total"]

        if not cart_total:
            return 0

        if self.coupon and not self.coupon.is_expired:
            if cart_total >= self.coupon.minimum_amount:
                return max(cart_total - self.coupon.discount_price, 0)

        return cart_total

    def __str__(self):
        return f"Cart {self.pk} - {self.user.username}"


class Cartitems(basemodel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="cart_items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="carts_item")
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.product.product_name} ({self.quantity})"

    @property
    def line_total(self):
        return self.product.product_price * self.quantity
