from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from cart.models import CartItem
from quotas.models import UserPurchaseLimit
from .models import Order, OrderItem
from .serializers import OrderSerializer


@api_view(['GET'])
def list_orders(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product')
    return Response(OrderSerializer(orders, many=True).data)


@api_view(['POST'])
def checkout_order(request):
    cart_items = CartItem.objects.filter(user=request.user).select_related('product')
    if not cart_items.exists():
        return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)

    total_quantity = sum(item.quantity for item in cart_items)
    total_amount = sum(item.product.price * item.quantity for item in cart_items)

    limit = UserPurchaseLimit.objects.filter(user=request.user).first()
    if limit is not None:
        existing_orders = Order.objects.filter(user=request.user).count()
        if existing_orders > limit.max_orders:
            return Response(
                {'error': 'Maximum order limit reached'},
                status=status.HTTP_400_BAD_REQUEST,
            )

    order = Order.objects.create(
        user=request.user,
        total_quantity=total_quantity,
        total_amount=total_amount,
        status=Order.Status.CONFIRMED,
    )

    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            unit_price=item.product.price,
        )

    cart_items.delete()
    return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def order_detail(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    return Response(OrderSerializer(order).data)


@api_view(['POST'])
def cancel_order(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    if order.status == Order.Status.CANCELLED:
        return Response(
            {'error': 'Order is already cancelled'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    order.status = Order.Status.CANCELLED
    order.save()
    return Response(OrderSerializer(order).data)
