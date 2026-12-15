from decimal import Decimal
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from catalog.models import Product
from orders.models import Order
from quotas.models import UserPurchaseLimit

User = get_user_model()


class BaselineEcommerceTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='alice', password='password123')
        UserPurchaseLimit.objects.create(
            user=self.user,
            max_orders=5,
            max_quantity_per_order=10,
            max_order_value=Decimal('20000.00'),
        )
        self.product = Product.objects.create(
            name='Wireless Mouse',
            sku='TEST-SKU-1',
            price=Decimal('799.00'),
            stock=10,
        )

    def test_health_check(self):
        response = self.client.get('/api/health/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'ok')

    def test_product_list_and_detail(self):
        list_res = self.client.get('/api/products/')
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        items = list_res.data['results'] if isinstance(list_res.data, dict) else list_res.data
        self.assertEqual(len(items), 1)

        detail_res = self.client.get(f'/api/products/{self.product.id}/')
        self.assertEqual(detail_res.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_res.data['name'], 'Wireless Mouse')

    def test_happy_path_cart_and_checkout(self):
        self.client.force_authenticate(user=self.user)

        add_res = self.client.post(
            '/api/cart/add/',
            {'product_id': self.product.id, 'quantity': 2},
            format='json',
        )
        self.assertEqual(add_res.status_code, status.HTTP_200_OK)

        checkout_res = self.client.post('/api/orders/checkout/', {}, format='json')
        self.assertEqual(checkout_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 1)

        cart_res = self.client.get('/api/cart/')
        self.assertEqual(len(cart_res.data['items']), 0)

    def test_product_review_creation(self):
        self.client.force_authenticate(user=self.user)
        res = self.client.post(
            f'/api/reviews/product/{self.product.id}/',
            {'rating': 5, 'comment': 'Great mouse!'},
            format='json',
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
