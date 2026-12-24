# Fix 02: User Purchase Limits (Quota Management)

## 1. Investigate
- Reviewed `quotas/models.py`, `quotas/views.py`, `orders/models.py`, and `orders/views.py`.
- `UserPurchaseLimit` (`quotas/models.py`) defines per-user limits (`max_orders=5`, `max_quantity_per_order=10`, `max_order_value=20000.00`).
- `POST /api/orders/checkout/` in `orders/views.py` handles order creation.

## 2. Reproduce
Added 7 regression tests in `tests/test_purchase_limits.py` and ran `python manage.py test tests.test_purchase_limits` before the fix:
- Inactive users could still place orders (`201` instead of `400`).
- Users with 5 active `CONFIRMED` orders could place a 6th order (`201` instead of `400`).
- Cancelled orders were counted against `max_orders`, wrongly blocking valid purchases when a user had 4 active + 2 cancelled orders (`400` instead of `201`).
- Orders with `total_quantity=11` (above `max_quantity_per_order=10`) succeeded (`201` instead of `400`).
- Orders with `total_amount=24999.00` (above `max_order_value=20000.00`) succeeded (`201` instead of `400`).
- Users without a pre-existing `UserPurchaseLimit` row bypassed all quota checks (`201` instead of `400`).

Result before fix: `Ran 7 tests — FAILED (failures=6)`.

## 3. Diagnose
Root causes in `orders/views.py`:
1. `checkout_order` used `UserPurchaseLimit.objects.filter(user=request.user).first()`, skipping quota checks completely when no `UserPurchaseLimit` row existed yet.
2. `existing_orders > limit.max_orders` had an off-by-one comparison (`>` instead of `>=`) and counted `CANCELLED` orders instead of active orders.
3. Neither `max_quantity_per_order` nor `max_order_value` was checked.
4. `request.user.is_active` was not explicitly validated prior to order creation.

## 4. Implement
- Created `validate_purchase_limits(user, total_quantity, total_amount)` in `quotas/services.py` to:
  - Validate that the user is authenticated and active.
  - Ensure positive order quantity and value.
  - Load or initialize default `UserPurchaseLimit` via `get_or_create`.
  - Count active orders (excluding `Order.Status.CANCELLED`) and reject when `active_orders_count >= limit.max_orders`.
  - Reject when `total_quantity > limit.max_quantity_per_order` or `total_amount > limit.max_order_value`.
- Updated `checkout_order` in `orders/views.py` to invoke `validate_purchase_limits` and return `HTTP 400` on `ValidationError`, while persisting valid orders as `HTTP 201`.
- No database schema or frontend changes were made.

## 5. Test
Ran `python manage.py test` across all test modules (`test_baseline`, `test_cart_validation`, `test_purchase_limits`):
- `Ran 17 tests in 20.433s — OK`.

## 6. Engineering Decisions
- **Domain Service Boundary (`quotas/services.py`):** Placing quota validation inside `quotas/services.py` instead of embedding business rules inside `orders/views.py` keeps quota rules isolated to the `quotas` module and reusable across views or serializers.
- **`get_or_create` for Default Quotas:** Aligns `orders/views.py` with `quotas/views.py`, ensuring newly registered users receive default limits without requiring database triggers or schema changes.
