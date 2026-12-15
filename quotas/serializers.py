from rest_framework import serializers
from .models import UserPurchaseLimit


class UserPurchaseLimitSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = UserPurchaseLimit
        fields = ['username', 'max_orders', 'max_quantity_per_order', 'max_order_value', 'updated_at']
