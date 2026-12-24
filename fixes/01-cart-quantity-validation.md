# Fix 01: Cart Quantity Validation

## 1. Investigate
- Reviewed `cart/models.py`, `cart/serializers.py`, `cart/views.py`, `cart/urls.py`, and `catalog/models.py`.
- The `POST /api/cart/add/` endpoint is handled by `add_to_cart` in `cart/views.py`, writing to `CartItem` (`cart/models.py`) and reading stock from `Product.stock` (`catalog/models.py`).

## 2. Reproduce
Added regression tests in `tests/test_cart_validation.py` before modifying application code and ran `python manage.py test tests.test_cart_validation`:
- `quantity=0` and `quantity=-3` returned `HTTP 200` instead of `HTTP 400` and persisted invalid `CartItem` rows.
- `quantity="abc"` raised an unhandled `ValueError` in `int(...)`.
- `quantity=6` on a product with `stock=5` (and two cumulative calls of `quantity=3` each) returned `HTTP 200` instead of `HTTP 400`.
- Missing `product_id` returned `HTTP 404` instead of `HTTP 400`.

Baseline result before fix: `Ran 6 tests — FAILED (failures=5, errors=1)`.

## 3. Diagnose
Root causes in `cart/views.py`:
1. `add_to_cart` read raw `request.data.get(...)` and called `int(...)` without serializer/schema validation, causing `ValueError` on non-integer strings and missing validation for `product_id` or `quantity < 1`.
2. `CartItem.quantity` is an `IntegerField`, so `0` and negative values persisted directly to SQLite.
3. No stock boundary check compared `(existing_cart_quantity + requested_quantity)` against `product.stock`.

## 4. Implement
- Added `AddToCartSerializer` in `cart/serializers.py` with `product_id = IntegerField(min_value=1)` and `quantity = IntegerField(default=1, min_value=1)` to enforce input types and positive integer bounds (`HTTP 400` on invalid input).
- Updated `add_to_cart` in `cart/views.py` to validate payloads with `AddToCartSerializer`, look up any existing `CartItem`, verify `existing_quantity + quantity <= product.stock`, and return `HTTP 400` when stock is exceeded.
- Zero database schema changes were required.

## 5. Test
Ran `python manage.py test` across both `tests/test_baseline.py` and `tests/test_cart_validation.py`:
- `Ran 10 tests in 2.672s — OK`.

## 6. Engineering Decisions
- **Input Serializer vs. Manual Checks:** Using a DRF `Serializer` (`AddToCartSerializer`) separates payload parsing/validation from database business rules (similar to Pydantic request models in FastAPI) and produces consistent `HTTP 400` field errors.
- **Cumulative Stock Check:** Checking `existing_item.quantity + quantity > product.stock` prevents users from bypassing stock limits by sending multiple small `POST /api/cart/add/` requests.
