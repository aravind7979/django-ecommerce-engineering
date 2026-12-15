from rest_framework import serializers
from .models import ProductReview


class ProductReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = ProductReview
        fields = ['id', 'product', 'username', 'rating', 'comment', 'created_at']
        read_only_fields = ['id', 'product', 'username', 'created_at']
