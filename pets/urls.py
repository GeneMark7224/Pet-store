from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    path('pets/', views.pet_list, name='pet_list'),
    path('pets/<int:pet_id>/', views.pet_detail, name='pet_detail'),
    path('pets/add/', views.add_pet, name='add_pet'),
    
    path('sellers/', views.seller_directory, name='seller_directory'),
    path('sellers/<int:seller_id>/', views.seller_detail, name='seller_detail'),
    
    path('guides/', views.care_guides, name='care_guides'),
    path('guides/<int:guide_id>/', views.guide_detail, name='guide_detail'),
    
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:pet_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:cart_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/checkout/', views.checkout, name='checkout'),
    path('orders/', views.order_history, name='order_history'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('faq/', views.faq, name='faq'),
    path('terms/', views.terms, name='terms'),
]