from django.urls import path
from . import views

urlpatterns = [
    path('', views.cart_detail, name='cart-detail'),
    path('add/', views.add_to_cart, name='cart-add'),
    path('<int:item_id>/', views.remove_from_cart, name='cart-remove'),
]
