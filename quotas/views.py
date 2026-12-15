from rest_framework.decorators import api_view
from rest_framework.response import Response

from orders.models import Order
from .models import UserPurchaseLimit
from .serializers import UserPurchaseLimitSerializer


@api_view(['GET'])
def my_quota_view(request):
    limit, _ = UserPurchaseLimit.objects.get_or_create(user=request.user)
    orders_used = Order.objects.filter(user=request.user).exclude(
        status=Order.Status.CANCELLED
    ).count()
    data = UserPurchaseLimitSerializer(limit).data
    data['orders_used'] = orders_used
    return Response(data)
