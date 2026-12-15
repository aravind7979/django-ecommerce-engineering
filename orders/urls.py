from django.urls import path
from . import views

urlpatterns = [
    path('', views.list_orders, name='order-list'),
    path('checkout/', views.checkout_order, name='order-checkout'),
    path('<int:order_id>/', views.order_detail, name='order-detail'),
    path('<int:order_id>/cancel/', views.cancel_order, name='order-cancel'),
]
