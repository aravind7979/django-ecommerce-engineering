from django.contrib import admin
from .models import UserPurchaseLimit


@admin.register(UserPurchaseLimit)
class UserPurchaseLimitAdmin(admin.ModelAdmin):
    list_display = ('user', 'max_orders', 'max_quantity_per_order', 'max_order_value', 'updated_at')
    search_fields = ('user__username',)
