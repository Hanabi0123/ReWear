from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Product, ProductImage, Address, Review, SellerProfile

class RegisterForm(UserCreationForm):
    email = forms.EmailField()
    display_name = forms.CharField(max_length=100)
    class Meta:
        model = User
        fields = ("username", "display_name", "email", "password1", "password2")
    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists(): raise forms.ValidationError("This email is already registered.")
        return email

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["category", "title", "description", "price", "size", "brand", "condition", "measurements", "stock", "status"]
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}
    def clean_status(self):
        status = self.cleaned_data["status"]
        return status

class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ["image", "alt_text", "display_order"]

class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ["recipient", "phone", "address_line", "city", "region", "postal_code", "is_default"]

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {"comment": forms.Textarea(attrs={"rows": 3})}

class SellerProfileForm(forms.ModelForm):
    class Meta:
        model = SellerProfile
        fields = ["shop_name", "description", "contact_details"]
