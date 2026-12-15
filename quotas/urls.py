from django.urls import path
from . import views

urlpatterns = [
    path('me/', views.my_quota_view, name='quota-me'),
]
