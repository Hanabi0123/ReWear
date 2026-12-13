from decimal import Decimal
from functools import wraps
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Sum
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from .forms import RegisterForm, ProductForm, ProductImageForm, AddressForm, ReviewForm, SellerProfileForm
from .models import *

def home(request):
    products = Product.objects.filter(status=Product.Status.ACTIVE, stock__gt=0).select_related("category", "seller")[:8]
    categories = Category.objects.filter(is_active=True)[:8]
    return render(request, "marketplace/home.html", {"products": products, "categories": categories})

def shop(request):
    qs = Product.objects.filter(status=Product.Status.ACTIVE, stock__gt=0).select_related("category", "seller")
    q = request.GET.get("q", "").strip()
    if q: qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(brand__icontains=q))
    if request.GET.get("category"): qs = qs.filter(category__slug=request.GET["category"])
    if request.GET.get("size"): qs = qs.filter(size__iexact=request.GET["size"])
    if request.GET.get("condition"): qs = qs.filter(condition=request.GET["condition"])
    if request.GET.get("min_price"): qs = qs.filter(price__gte=request.GET["min_price"])
    if request.GET.get("max_price"): qs = qs.filter(price__lte=request.GET["max_price"])
    ordering = request.GET.get("sort")
    if ordering == "price_low": qs = qs.order_by("price")
    elif ordering == "price_high": qs = qs.order_by("-price")
    elif ordering == "oldest": qs = qs.order_by("created_at")
    page = Paginator(qs, 12).get_page(request.GET.get("page"))
    return render(request, "marketplace/shop.html", {"page": page, "categories": Category.objects.filter(is_active=True), "query": q})

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, status=Product.Status.ACTIVE)
    is_favorite = request.user.is_authenticated and Favorite.objects.filter(buyer=request.user, product=product).exists()
    return render(request, "marketplace/product_detail.html", {"product": product, "is_favorite": is_favorite})

def register(request):
    if request.user.is_authenticated: return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.email = form.cleaned_data["email"].lower()
        user.display_name = form.cleaned_data["display_name"]
        user.role = User.Role.BUYER
        user.save()
        messages.success(request, "Your Client account has been created. You can switch between Customer and Seller mode anytime.")
        login(request, user)
        return redirect("home")
    return render(request, "marketplace/form_page.html", {"form": form, "heading": "Create your ReWear account", "button": "Create account"})

@login_required
def profile(request):
    if request.method == "POST":
        request.user.display_name = request.POST.get("display_name", "").strip()[:100]
        request.user.email = request.POST.get("email", request.user.email).strip()
        request.user.save()
        messages.success(request, "Profile updated.")
        return redirect("profile")
    return render(request, "marketplace/profile.html")

@login_required
@require_POST
def switch_mode(request):
    if request.user.is_staff or request.user.is_superuser:
        return redirect("admin_dashboard")
    requested = request.POST.get("mode")
    if requested not in [User.Role.BUYER, User.Role.SELLER]:
        messages.error(request, "Invalid account mode.")
        return redirect("profile")
    if requested == User.Role.SELLER:
        profile, created = SellerProfile.objects.get_or_create(
            user=request.user,
            defaults={"shop_name": f"{request.user.display_name or request.user.username}'s Shop", "approval_status": SellerProfile.Approval.APPROVED},
        )
        if profile.approval_status != SellerProfile.Approval.APPROVED:
            profile.approval_status = SellerProfile.Approval.APPROVED
            profile.save(update_fields=["approval_status"])
    request.user.role = requested
    request.user.save(update_fields=["role"])
    messages.success(request, "Switched to " + ("Seller mode." if requested == User.Role.SELLER else "Customer mode."))
    return redirect("seller_dashboard" if requested == User.Role.SELLER else "shop")


@login_required
def admin_dashboard(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return HttpResponseForbidden("Administrator access required.")
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_category":
            name = request.POST.get("name", "").strip()
            if name:
                Category.objects.get_or_create(name=name)
                messages.success(request, "Category saved.")
        elif action == "delete_category":
            category = get_object_or_404(Category, pk=request.POST.get("category_id"))
            if category.products.exists(): messages.error(request, "This category is in use and cannot be deleted.")
            else:
                category.delete(); messages.success(request, "Category deleted.")
        elif action in ["approve_seller", "reject_seller"]:
            profile = get_object_or_404(SellerProfile, pk=request.POST.get("seller_id"))
            profile.approval_status = SellerProfile.Approval.APPROVED if action == "approve_seller" else SellerProfile.Approval.REJECTED
            profile.save(update_fields=["approval_status"]); messages.success(request, f"{profile.shop_name} updated.")
        elif action == "delete_product":
            get_object_or_404(Product, pk=request.POST.get("product_id")).delete(); messages.success(request, "Listing deleted.")
        elif action == "user_active":
            account = get_object_or_404(User, pk=request.POST.get("user_id"))
            if not account.is_superuser:
                account.is_active = request.POST.get("is_active") == "true"
                account.save(update_fields=["is_active"])
                messages.success(request, "Client account updated.")
        elif action == "delete_user":
            account = get_object_or_404(User, pk=request.POST.get("user_id"))
            if not account.is_superuser and account.pk != request.user.pk:
                account.delete(); messages.success(request, "Client account deleted.")
        elif action == "product_status":
            product = get_object_or_404(Product, pk=request.POST.get("product_id")); status = request.POST.get("status")
            if status in Product.Status.values:
                product.status = status; product.save(update_fields=["status", "updated_at"]); messages.success(request, "Listing status updated.")
        elif action == "order_status":
            order = get_object_or_404(Order, pk=request.POST.get("order_id")); status = request.POST.get("status")
            if status in Order.Status.values:
                order.status = status; order.save(update_fields=["status"]); messages.success(request, "Order status updated.")
        elif action == "report_status":
            report = get_object_or_404(Report, pk=request.POST.get("report_id")); status = request.POST.get("status")
            if status in Report.Status.values:
                report.status = status; report.save(update_fields=["status"]); messages.success(request, "Report updated.")
        return redirect("admin_dashboard")
    context = {
        "users": User.objects.order_by("-date_joined")[:30],
        "products": Product.objects.select_related("seller", "category").order_by("-created_at")[:30],
        "categories": Category.objects.all(),
        "sellers": SellerProfile.objects.select_related("user").order_by("-created_at"),
        "orders": Order.objects.select_related("buyer").order_by("-created_at")[:30],
        "reports": Report.objects.select_related("reporter", "product").order_by("-created_at")[:30],
        "product_status_choices": Product.Status.choices,
        "order_status_choices": Order.Status.choices,
        "report_status_choices": Report.Status.choices,
        "stats": {"users": User.objects.count(), "products": Product.objects.count(), "orders": Order.objects.count(), "open_reports": Report.objects.filter(status=Report.Status.OPEN).count()},
    }
    return render(request, "marketplace/admin_dashboard.html", context)


def seller_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if request.user.role != User.Role.SELLER or not hasattr(request.user, "seller_profile"):
            return HttpResponseForbidden("Seller access required.")
        if request.user.seller_profile.approval_status != SellerProfile.Approval.APPROVED and not request.user.is_staff:
            messages.warning(request, "Your seller account is awaiting approval.")
            return redirect("home")
        return view(request, *args, **kwargs)
    return wrapped

@login_required
@seller_required
def seller_dashboard(request):
    products = Product.objects.filter(seller=request.user)
    items = OrderItem.objects.filter(seller=request.user).select_related("order", "product")
    revenue = items.filter(order__status__in=[Order.Status.SHIPPED, Order.Status.COMPLETED]).aggregate(total=Sum("price_snapshot"))["total"] or Decimal("0.00")
    return render(request, "marketplace/seller_dashboard.html", {"products": products, "items": items[:20], "revenue": revenue})

@login_required
@seller_required
def product_create(request):
    form = ProductForm(request.POST or None)
    images = request.FILES.getlist("images")
    if request.method == "POST" and form.is_valid():
        product = form.save(commit=False); product.seller = request.user
        product.save()
        for image in images: ProductImage.objects.create(product=product, image=image)
        messages.success(request, "Listing created.")
        return redirect("seller_dashboard")
    return render(request, "marketplace/form_page.html", {"form": form, "heading": "Create listing", "button": "Save listing", "multi_image": True})

@login_required
@seller_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        for image in request.FILES.getlist("images"): ProductImage.objects.create(product=product, image=image)
        messages.success(request, "Listing updated.")
        return redirect("seller_dashboard")
    return render(request, "marketplace/form_page.html", {"form": form, "heading": "Edit listing", "button": "Update listing", "multi_image": True, "product": product})

@login_required
@seller_required
@require_POST
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    product.delete()
    messages.success(request, "Listing deleted.")
    return redirect("seller_dashboard")

@login_required
@seller_required
@require_POST
def product_image_delete(request, pk):
    image = get_object_or_404(ProductImage, pk=pk, product__seller=request.user)
    image.image.delete(save=False); image.delete()
    messages.success(request, "Photo removed.")
    return redirect("product_edit", pk=image.product_id)

@login_required
@require_POST
def add_to_cart(request, pk):
    if request.user.role != User.Role.BUYER: return HttpResponseForbidden("Buyer account required.")
    product = get_object_or_404(Product, pk=pk, status=Product.Status.ACTIVE)
    try: quantity = max(1, int(request.POST.get("quantity", 1)))
    except ValueError: quantity = 1
    if product.seller_id == request.user.id:
        messages.error(request, "You cannot buy your own listing."); return redirect("product_detail", slug=product.slug)
    cart, _ = Cart.objects.get_or_create(buyer=request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={"quantity": quantity})
    if not created: item.quantity += quantity; item.save()
    messages.success(request, "Added to cart.")
    return redirect("cart")

@login_required
def cart(request):
    cart_obj, _ = Cart.objects.get_or_create(buyer=request.user)
    items = cart_obj.items.select_related("product").all()
    subtotal = sum((i.line_total for i in items), Decimal("0.00"))
    return render(request, "marketplace/cart.html", {"cart": cart_obj, "items": items, "subtotal": subtotal})

@login_required
@require_POST
def cart_update(request, pk):
    item = get_object_or_404(CartItem, pk=pk, cart__buyer=request.user)
    try: quantity = int(request.POST.get("quantity", 1))
    except ValueError: quantity = 0
    if quantity < 1: item.delete()
    elif quantity > item.product.stock:
        messages.error(request, "Quantity exceeds available stock.")
    else: item.quantity = quantity; item.save(); messages.success(request, "Cart updated.")
    return redirect("cart")

@login_required
@require_POST
def cart_remove(request, pk):
    get_object_or_404(CartItem, pk=pk, cart__buyer=request.user).delete()
    messages.success(request, "Item removed from cart.")
    return redirect("cart")

@login_required
def checkout(request):
    cart_obj, _ = Cart.objects.get_or_create(buyer=request.user)
    items = list(cart_obj.items.select_related("product", "product__seller"))
    if not items: messages.info(request, "Your cart is empty."); return redirect("shop")
    addresses = request.user.addresses.all()
    form = AddressForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            locked = list(CartItem.objects.select_for_update().filter(cart=cart_obj).select_related("product", "product__seller"))
            if not locked: return redirect("cart")
            for item in locked:
                if item.product.status != Product.Status.ACTIVE or item.product.stock < item.quantity:
                    messages.error(request, f"{item.product.title} no longer has enough stock.")
                    return redirect("cart")
            address = form.save(commit=False); address.buyer = request.user; address.save()
            subtotal = sum((i.product.price * i.quantity for i in locked), Decimal("0.00"))
            order = Order.objects.create(buyer=request.user, recipient=address.recipient, phone=address.phone,
                shipping_address=f"{address.address_line}, {address.city}, {address.region} {address.postal_code}",
                subtotal=subtotal, total=subtotal, payment_status=Order.Payment.DEMO)
            for item in locked:
                p = item.product
                OrderItem.objects.create(order=order, product=p, seller=p.seller, title_snapshot=p.title,
                    price_snapshot=p.price, quantity=item.quantity)
                p.stock -= item.quantity
                if p.stock == 0: p.status = Product.Status.SOLD
                p.save(update_fields=["stock", "status", "updated_at"])
            cart_obj.items.all().delete()
        messages.success(request, f"Order #{order.pk} placed. Demo checkout only; no online payment was processed.")
        return redirect("order_detail", pk=order.pk)
    subtotal = sum((i.line_total for i in items), Decimal("0.00"))
    return render(request, "marketplace/checkout.html", {"form": form, "items": items, "subtotal": subtotal, "addresses": addresses})

@login_required
def order_list(request):
    orders = Order.objects.filter(buyer=request.user).prefetch_related("items").order_by("-created_at")
    return render(request, "marketplace/orders.html", {"orders": orders})

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related("items"), pk=pk, buyer=request.user)
    return render(request, "marketplace/order_detail.html", {"order": order})

@login_required
@seller_required
@require_POST
def seller_order_update(request, pk):
    item = get_object_or_404(OrderItem, pk=pk, seller=request.user)
    status = request.POST.get("status")
    allowed = [Order.Status.PROCESSING, Order.Status.SHIPPED, Order.Status.COMPLETED]
    if status not in allowed:
        messages.error(request, "Invalid order status.")
    else:
        item.order.status = status; item.order.save(update_fields=["status"])
        messages.success(request, "Order status updated.")
    return redirect("seller_dashboard")

@login_required
@require_POST
def favorite_toggle(request, pk):
    if request.user.role != User.Role.BUYER: return HttpResponseForbidden("Buyer account required.")
    product = get_object_or_404(Product, pk=pk)
    obj, created = Favorite.objects.get_or_create(buyer=request.user, product=product)
    if not created: obj.delete()
    messages.success(request, "Added to favorites." if created else "Removed from favorites.")
    return redirect(request.POST.get("next") or reverse("product_detail", kwargs={"slug": product.slug}))

@login_required
def favorites(request):
    products = Product.objects.filter(favorited_by__buyer=request.user).select_related("seller", "category")
    return render(request, "marketplace/favorites.html", {"products": products})

@login_required
def address_book(request):
    form = AddressForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        address = form.save(commit=False); address.buyer = request.user; address.save()
        messages.success(request, "Address saved."); return redirect("address_book")
    return render(request, "marketplace/addresses.html", {"form": form, "addresses": request.user.addresses.all()})

@login_required
@require_POST
def address_delete(request, pk):
    get_object_or_404(Address, pk=pk, buyer=request.user).delete()
    messages.success(request, "Address deleted.")
    return redirect("address_book")

@login_required
@require_POST
def review_create(request, pk):
    item = get_object_or_404(OrderItem, pk=pk, order__buyer=request.user, order__status=Order.Status.COMPLETED)
    form = ReviewForm(request.POST)
    if form.is_valid():
        Review.objects.get_or_create(order_item=item, defaults={"buyer": request.user, "product": item.product,
            "rating": form.cleaned_data["rating"], "comment": form.cleaned_data["comment"]})
        messages.success(request, "Review submitted.")
    else: messages.error(request, "Please provide a valid rating.")
    return redirect("order_detail", pk=item.order_id)

@login_required
@require_POST
def report_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reason = request.POST.get("reason", "Other")[:80]
    Report.objects.create(reporter=request.user, product=product, reason=reason, details=request.POST.get("details", "")[:1000])
    messages.success(request, "Report submitted for administrator review.")
    return redirect("product_detail", slug=product.slug)
