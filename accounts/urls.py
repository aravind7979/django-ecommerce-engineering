from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='account-register'),
    path('login/', views.login_view, name='account-login'),
    path('me/', views.me_view, name='account-me'),
]
