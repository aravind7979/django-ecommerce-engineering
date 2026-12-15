from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from rest_framework.authtoken.models import Token

from catalog.models import Product
from quotas.models import UserPurchaseLimit

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed sample users, purchase limits, and products for testing.'

    def handle(self, *args, **options):
        sample_users = [
            ('aravind', 'pass1234', 'aravind@example.com'),
            ('priya', 'pass1234', 'priya@example.com'),
        ]
        for username, password, email in sample_users:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': email},
            )
            if created:
                user.set_password(password)
                user.save()
            Token.objects.get_or_create(user=user)
            UserPurchaseLimit.objects.get_or_create(
                user=user,
                defaults={
                    'max_orders': 5,
                    'max_quantity_per_order': 10,
                    'max_order_value': Decimal('20000.00'),
                },
            )

        products = [
            ('Wireless Mouse', 'SKU-101', 'Ergonomic 2.4GHz mouse', Decimal('799.00'), 25),
            ('Mechanical Keyboard', 'SKU-102', 'Tactile USB-C keyboard', Decimal('3499.00'), 12),
            ('USB-C Hub', 'SKU-103', '7-in-1 multiport adapter', Decimal('1499.00'), 18),
            ('Laptop Stand', 'SKU-104', 'Aluminum adjustable stand', Decimal('1299.00'), 15),
            ('Noise-Cancelling Headphones', 'SKU-105', 'Over-ear Bluetooth headphones', Decimal('7999.00'), 6),
            ('27-inch 4K Monitor', 'SKU-106', 'IPS UHD display', Decimal('24999.00'), 4),
            ('Webcam 1080p', 'SKU-107', 'Full HD streaming camera', Decimal('2499.00'), 10),
            ('Desk Mat', 'SKU-108', 'Large stitched desk pad', Decimal('599.00'), 30),
            ('SSD 1TB NVMe', 'SKU-109', 'High-speed PCIe Gen4 drive', Decimal('6499.00'), 8),
            ('USB Microphone', 'SKU-110', 'Cardioid condenser mic', Decimal('4299.00'), 7),
            ('HDMI 2.1 Cable', 'SKU-111', '2m braided 8K cable', Decimal('499.00'), 40),
            ('Power Bank 20000mAh', 'SKU-112', 'Fast PD portable charger', Decimal('2199.00'), 14),
        ]

        for name, sku, desc, price, stock in products:
            Product.objects.get_or_create(
                sku=sku,
                defaults={
                    'name': name,
                    'description': desc,
                    'price': price,
                    'stock': stock,
                },
            )

        self.stdout.write(self.style.SUCCESS('Seeded sample users, quotas, and 12 products.'))
