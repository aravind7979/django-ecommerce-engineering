from django.core.exceptions import ValidationError

from orders.models import Order
from .models import UserPurchaseLimit


def validate_purchase_limits(user, total_quantity, total_amount):
    if not user or not user.is_authenticated or not user.is_active:
        raise ValidationError('User account is inactive or invalid.')

    if total_quantity <= 0 or total_amount <= 0:
        raise ValidationError('Order quantity and total value must be positive.')

    limit, _ = UserPurchaseLimit.objects.get_or_create(user=user)

    active_orders_count = (
        Order.objects.filter(user=user)
        .exclude(status=Order.Status.CANCELLED)
        .count()
    )
    if active_orders_count >= limit.max_orders:
        raise ValidationError(
            f'Maximum order limit of {limit.max_orders} reached.'
        )

    if total_quantity > limit.max_quantity_per_order:
        raise ValidationError(
            f'Order quantity {total_quantity} exceeds limit of {limit.max_quantity_per_order}.'
        )

    if total_amount > limit.max_order_value:
        raise ValidationError(
            f'Order value ₹{total_amount} exceeds limit of ₹{limit.max_order_value}.'
        )
