from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("shop/", views.shop, name="shop"),
    path("item/<slug:slug>/", views.product_detail, name="product_detail"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="marketplace/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("account/", views.profile, name="profile"),
    path("account/switch-mode/", views.switch_mode, name="switch_mode"),
    path("control-room/", views.admin_dashboard, name="admin_dashboard"),
    path("account/addresses/", views.address_book, name="address_book"),
    path("account/addresses/<int:pk>/delete/", views.address_delete, name="address_delete"),
    path("account/favorites/", views.favorites, name="favorites"),
    path("account/orders/", views.order_list, name="order_list"),
    path("account/orders/<int:pk>/", views.order_detail, name="order_detail"),
    path("account/orders/items/<int:pk>/review/", views.review_create, name="review_create"),
    path("seller/", views.seller_dashboard, name="seller_dashboard"),
    path("seller/listing/new/", views.product_create, name="product_create"),
    path("seller/listing/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("seller/listing/<int:pk>/delete/", views.product_delete, name="product_delete"),
    path("seller/image/<int:pk>/delete/", views.product_image_delete, name="product_image_delete"),
    path("seller/order-item/<int:pk>/status/", views.seller_order_update, name="seller_order_update"),
    path("cart/", views.cart, name="cart"),
    path("cart/add/<int:pk>/", views.add_to_cart, name="add_to_cart"),
    path("cart/item/<int:pk>/update/", views.cart_update, name="cart_update"),
    path("cart/item/<int:pk>/remove/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("favorite/<int:pk>/", views.favorite_toggle, name="favorite_toggle"),
    path("report/<int:pk>/", views.report_product, name="report_product"),
]
