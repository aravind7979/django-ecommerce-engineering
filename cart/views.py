from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from catalog.models import Product
from .models import CartItem
from .serializers import CartItemSerializer


@api_view(['GET'])
def cart_detail(request):
    items = CartItem.objects.filter(user=request.user).select_related('product')
    serializer = CartItemSerializer(items, many=True)
    total_amount = sum(item.product.price * item.quantity for item in items)
    return Response({
        'items': serializer.data,
        'total_amount': total_amount,
    })


@api_view(['POST'])
def add_to_cart(request):
    product_id = request.data.get('product_id')
    quantity = int(request.data.get('quantity', 1))

    product = get_object_or_404(Product, pk=product_id, is_active=True)

    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': quantity},
    )
    if not created:
        cart_item.quantity += quantity
        cart_item.save()

    return Response(CartItemSerializer(cart_item).data, status=status.HTTP_200_OK)


@api_view(['DELETE'])
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    cart_item.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
