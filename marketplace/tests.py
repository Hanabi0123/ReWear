from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from .models import User, Category, Product, Cart, CartItem

class MarketplaceTests(TestCase):
    def setUp(self):
        self.buyer = User.objects.create_user(username="buyer", email="buyer@example.com", password="StrongPass123!")
        self.seller = User.objects.create_user(username="seller", email="seller@example.com", password="StrongPass123!", role="seller")
        self.category = Category.objects.create(name="Clothing")
        self.product = Product.objects.create(seller=self.seller, category=self.category, title="Denim jacket",
            description="Pre-loved jacket", price=Decimal("500.00"), condition="good", stock=2)

    def test_guest_can_browse(self):
        response = self.client.get(reverse("shop"))
        self.assertEqual(response.status_code, 200)

    def test_seller_cannot_edit_another_sellers_listing(self):
        other = User.objects.create_user(username="other", email="other@example.com", password="StrongPass123!", role="seller")
        from .models import SellerProfile
        SellerProfile.objects.create(user=other, shop_name="Other", approval_status="approved")
        self.client.login(username="other", password="StrongPass123!")
        response = self.client.get(reverse("product_edit", args=[self.product.pk]))
        self.assertEqual(response.status_code, 404)

    def test_cart_quantity_and_total(self):
        cart = Cart.objects.create(buyer=self.buyer)
        item = CartItem.objects.create(cart=cart, product=self.product, quantity=2)
        self.assertEqual(item.line_total, Decimal("1000.00"))
