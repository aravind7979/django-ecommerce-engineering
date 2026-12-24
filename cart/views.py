from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from catalog.models import Product
from .models import CartItem
from .serializers import AddToCartSerializer, CartItemSerializer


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
    serializer = AddToCartSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    product_id = serializer.validated_data['product_id']
    quantity = serializer.validated_data['quantity']

    product = get_object_or_404(Product, pk=product_id, is_active=True)

    existing_item = CartItem.objects.filter(user=request.user, product=product).first()
    new_quantity = (existing_item.quantity if existing_item else 0) + quantity

    if new_quantity > product.stock:
        return Response(
            {'error': f'Only {product.stock} unit(s) available in stock'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if existing_item:
        existing_item.quantity = new_quantity
        existing_item.save()
        cart_item = existing_item
    else:
        cart_item = CartItem.objects.create(
            user=request.user,
            product=product,
            quantity=quantity,
        )

    return Response(CartItemSerializer(cart_item).data, status=status.HTTP_200_OK)


@api_view(['DELETE'])
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    cart_item.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
