from decimal import Decimal
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from cart.models import CartItem
from catalog.models import Product
from orders.models import Order
from quotas.models import UserPurchaseLimit

User = get_user_model()


class UserPurchaseLimitTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='quota_buyer', password='password123')
        self.client.force_authenticate(user=self.user)
        UserPurchaseLimit.objects.create(
            user=self.user,
            max_orders=5,
            max_quantity_per_order=10,
            max_order_value=Decimal('20000.00'),
        )
        self.cheap_product = Product.objects.create(
            name='USB Cable',
            sku='QUOTA-SKU-1',
            price=Decimal('500.00'),
            stock=50,
        )
        self.expensive_product = Product.objects.create(
            name='4K Monitor',
            sku='QUOTA-SKU-2',
            price=Decimal('24999.00'),
            stock=10,
        )

    def test_rejects_inactive_user_checkout(self):
        CartItem.objects.create(user=self.user, product=self.cheap_product, quantity=1)
        self.user.is_active = False
        self.user.save()

        res = self.client.post('/api/orders/checkout/', {}, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 0)

    def test_rejects_exceeding_max_orders_with_active_orders(self):
        for _ in range(5):
            Order.objects.create(
                user=self.user,
                total_quantity=1,
                total_amount=Decimal('500.00'),
                status=Order.Status.CONFIRMED,
            )

        CartItem.objects.create(user=self.user, product=self.cheap_product, quantity=1)
        res = self.client.post('/api/orders/checkout/', {}, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 5)

    def test_cancelled_orders_do_not_count_toward_max_orders(self):
        for _ in range(4):
            Order.objects.create(
                user=self.user,
                total_quantity=1,
                total_amount=Decimal('500.00'),
                status=Order.Status.CONFIRMED,
            )
        for _ in range(2):
            Order.objects.create(
                user=self.user,
                total_quantity=1,
                total_amount=Decimal('500.00'),
                status=Order.Status.CANCELLED,
            )

        CartItem.objects.create(user=self.user, product=self.cheap_product, quantity=1)
        res = self.client.post('/api/orders/checkout/', {}, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            Order.objects.filter(user=self.user).exclude(status=Order.Status.CANCELLED).count(),
            5,
        )

    def test_rejects_exceeding_max_quantity_per_order(self):
        CartItem.objects.create(user=self.user, product=self.cheap_product, quantity=11)
        res = self.client.post('/api/orders/checkout/', {}, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 0)

    def test_allows_exact_max_quantity_per_order(self):
        CartItem.objects.create(user=self.user, product=self.cheap_product, quantity=10)
        res = self.client.post('/api/orders/checkout/', {}, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 1)

    def test_rejects_exceeding_max_order_value(self):
        CartItem.objects.create(user=self.user, product=self.expensive_product, quantity=1)
        res = self.client.post('/api/orders/checkout/', {}, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 0)

    def test_enforces_default_limits_for_user_without_quota_record(self):
        new_user = User.objects.create_user(username='new_buyer', password='password123')
        self.client.force_authenticate(user=new_user)
        CartItem.objects.create(user=new_user, product=self.expensive_product, quantity=1)

        res = self.client.post('/api/orders/checkout/', {}, format='json')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.filter(user=new_user).count(), 0)
