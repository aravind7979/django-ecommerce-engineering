# Django E-Commerce Engineering

A modular Django + Django REST Framework (DRF) e-commerce backend organized into 6 domain apps (`accounts`, `catalog`, `cart`, `quotas`, `orders`, `reviews`).

This repository is structured for hands-on debugging, root-cause analysis, regression testing, and clean engineering documentation across 5 realistic backend issues.

## Architecture (6 Domain Modules)

| App | Responsibility | Base Route |
| --- | --- | --- |
| `accounts` | Registration, login, token authentication, current user profile | `/api/accounts/` |
| `catalog` | Product catalog (`Product`) and product lookup | `/api/products/` |
| `cart` | Shopping cart items (`CartItem`) per user | `/api/cart/` |
| `quotas` | Per-user purchase limits (`UserPurchaseLimit`) | `/api/quotas/` |
| `orders` | Order checkout (`Order`, `OrderItem`), order history, cancellation | `/api/orders/` |
| `reviews` | Customer product ratings and comments (`ProductReview`) | `/api/reviews/` |

## Setup (Windows PowerShell)

```powershell
# Activate your virtual environment (adjust path if using your own venv)
..\venv\Scripts\Activate.ps1

# Run database migrations
python manage.py migrate

# Seed sample users (aravind / priya, password: pass1234), quotas, and 12 products
python manage.py seed_data

# Run existing test suite
python manage.py test

# Start the development server
python manage.py runserver
```

## Engineering Workflow

For every issue in `fixes/`:
1. **Investigate** — Read the relevant models, serializers, views, and URLs.
2. **Reproduce** — Trigger the broken behavior via API call or test.
3. **Diagnose** — Identify the exact root cause.
4. **Implement** — Fix the bug without changing the database schema or breaking existing tests.
5. **Test** — Write regression tests that fail before the fix and pass afterward.
6. **Document** — Write the engineering summary in `fixes/0X-*.md` and update this README.
7. **Commit** — Commit cleanly and push to GitHub.

## Issue Tracker

| # | Issue | Status | Doc |
| --- | --- | --- | --- |
| 01 | Cart Quantity Validation | Fixed | [01-cart-quantity-validation.md](fixes/01-cart-quantity-validation.md) |
| 02 | User Purchase Limits (Quota Management) | Fixed | [02-user-purchase-limits.md](fixes/02-user-purchase-limits.md) |
| 03 | Inventory Stock Check & Atomic Deduction | Open | `fixes/03-inventory-stock-validation.md` |
| 04 | Order Object-Level Permissions (IDOR) | Open | `fixes/04-order-permissions.md` |
| 05 | Catalog API Pagination | Open | `fixes/05-api-pagination.md` |
