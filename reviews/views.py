from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from catalog.models import Product
from .models import ProductReview
from .serializers import ProductReviewSerializer


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def product_reviews(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)

    if request.method == 'GET':
        reviews = ProductReview.objects.filter(product=product).select_related('user')
        return Response(ProductReviewSerializer(reviews, many=True).data)

    if not request.user.is_authenticated:
        return Response(
            {'detail': 'Authentication credentials were not provided.'},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    serializer = ProductReviewSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    serializer.save(user=request.user, product=product)
    return Response(serializer.data, status=status.HTTP_201_CREATED)
