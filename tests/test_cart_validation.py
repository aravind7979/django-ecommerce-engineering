from decimal import Decimal
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from cart.models import CartItem
from catalog.models import Product

User = get_user_model()


class CartQuantityValidationTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='buyer', password='password123')
        self.client.force_authenticate(user=self.user)
        self.product = Product.objects.create(
            name='USB-C Hub',
            sku='CART-SKU-1',
            price=Decimal('1499.00'),
            stock=5,
        )

    def test_rejects_zero_quantity(self):
        res = self.client.post(
            '/api/cart/add/',
            {'product_id': self.product.id, 'quantity': 0},
            format='json',
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_rejects_negative_quantity(self):
        res = self.client.post(
            '/api/cart/add/',
            {'product_id': self.product.id, 'quantity': -3},
            format='json',
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_rejects_non_integer_quantity(self):
        res = self.client.post(
            '/api/cart/add/',
            {'product_id': self.product.id, 'quantity': 'abc'},
            format='json',
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_rejects_quantity_exceeding_stock(self):
        res = self.client.post(
            '/api/cart/add/',
            {'product_id': self.product.id, 'quantity': 6},
            format='json',
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_rejects_cumulative_quantity_exceeding_stock(self):
        first = self.client.post(
            '/api/cart/add/',
            {'product_id': self.product.id, 'quantity': 3},
            format='json',
        )
        self.assertEqual(first.status_code, status.HTTP_200_OK)

        second = self.client.post(
            '/api/cart/add/',
            {'product_id': self.product.id, 'quantity': 3},
            format='json',
        )
        self.assertEqual(second.status_code, status.HTTP_400_BAD_REQUEST)
        item = CartItem.objects.get(user=self.user, product=self.product)
        self.assertEqual(item.quantity, 3)

    def test_rejects_missing_or_invalid_product_id(self):
        res = self.client.post(
            '/api/cart/add/',
            {'quantity': 1},
            format='json',
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
