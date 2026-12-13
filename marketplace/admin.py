from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("ReWear profile", {"fields": ("display_name", "role")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("ReWear profile", {"fields": ("email", "display_name", "role")}),)
    list_display = ("username", "email", "role", "is_staff", "is_active")

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "seller", "category", "price", "stock", "status", "created_at")
    list_filter = ("status", "condition", "category")
    search_fields = ("title", "brand", "seller__username")
    inlines = [ProductImageInline]

@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = ("shop_name", "user", "approval_status", "created_at")
    list_filter = ("approval_status",)
    actions = ["approve_sellers"]
    @admin.action(description="Approve selected seller profiles")
    def approve_sellers(self, request, queryset):
        queryset.update(approval_status=SellerProfile.Approval.APPROVED)

for model in [Category, ProductImage, Address, Cart, CartItem, Order, OrderItem, Favorite, Review, Report]:
    admin.site.register(model)
