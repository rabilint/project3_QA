"""Deterministic FastAPI Demo Shop SUT for API, UI (Selenium), and BDD tests."""

from __future__ import annotations

import uuid
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel

app = FastAPI(title="QA AI Demo Shop", version="1.0.0")

PRODUCTS = [
    {
        "id": 1,
        "name": "Mechanical Keyboard",
        "category": "peripherals",
        "price": 120.0,
        "stock": 15,
    },
    {
        "id": 2,
        "name": "Wireless Mouse",
        "category": "peripherals",
        "price": 45.0,
        "stock": 30,
    },
    {
        "id": 3,
        "name": "USB-C Hub",
        "category": "accessories",
        "price": 30.0,
        "stock": 50,
    },
    {
        "id": 4,
        "name": "27-inch Monitor",
        "category": "monitors",
        "price": 250.0,
        "stock": 8,
    },
]

DEMO_USERS = {
    "standard_user": {"pass_ref": "secret_pass", "locked": False},
    "locked_user": {"pass_ref": "secret_pass", "locked": True},
}


class LoginRequest(BaseModel):
    username: str
    password: str


class OrderRequest(BaseModel):
    product_id: int
    quantity: int
    promo_code: Optional[str] = None


@app.get("/api/health")
def health() -> dict[str, str]:
    """Healthcheck endpoint for fixture startup readiness."""
    return {"status": "ok"}


@app.post("/api/auth/login")
def api_login(payload: LoginRequest) -> dict[str, str]:
    """Authenticate demo user and return session token or structured HTTP error."""
    username = payload.username.strip()
    password = payload.password.strip()
    if not username or not password:
        raise HTTPException(
            status_code=422,
            detail="Username and password are required",
        )

    user = DEMO_USERS.get(username)
    if not user or user["pass_ref"] != password:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
        )

    if user["locked"]:
        raise HTTPException(
            status_code=403,
            detail="User account is locked",
        )

    return {"token": f"demo-session-{username}", "username": username}


@app.get("/api/products")
def list_products(
    category: Optional[str] = Query(default=None),
    min_price: Optional[float] = Query(default=None),
    max_price: Optional[float] = Query(default=None),
) -> list[dict]:
    """List products with optional category and price range filtering."""
    if min_price is not None and min_price < 0:
        raise HTTPException(status_code=400, detail="min_price cannot be negative")
    if max_price is not None and max_price < 0:
        raise HTTPException(status_code=400, detail="max_price cannot be negative")
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=400, detail="min_price cannot exceed max_price"
        )

    result = PRODUCTS
    if category:
        result = [p for p in result if p["category"] == category]
    if min_price is not None:
        result = [p for p in result if p["price"] >= min_price]
    if max_price is not None:
        result = [p for p in result if p["price"] <= max_price]
    return result


@app.get("/api/products/{product_id}")
def get_product(product_id: int) -> dict:
    """Retrieve a single product by ID or raise 404."""
    for product in PRODUCTS:
        if product["id"] == product_id:
            return product
    raise HTTPException(status_code=404, detail=f"Product {product_id} not found")


@app.post("/api/orders", status_code=201)
def create_order(payload: OrderRequest) -> dict:
    """Create an order, validating quantity bounds (1..99) and promo code rules."""
    if payload.quantity < 1 or payload.quantity > 99:
        raise HTTPException(
            status_code=422,
            detail="Quantity must be between 1 and 99 inclusive",
        )

    product = next((p for p in PRODUCTS if p["id"] == payload.product_id), None)
    if not product:
        raise HTTPException(
            status_code=404, detail=f"Product {payload.product_id} not found"
        )

    subtotal = round(product["price"] * payload.quantity, 2)
    discount_rate = 0.0

    if payload.promo_code:
        code = payload.promo_code.strip().upper()
        if code == "SAVE10":
            discount_rate = 0.10
        elif code == "SAVE20":
            if subtotal < 100.0:
                raise HTTPException(
                    status_code=400,
                    detail="SAVE20 requires subtotal of at least 100.00",
                )
            discount_rate = 0.20
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid promo code: {payload.promo_code}",
            )

    discount_amount = round(subtotal * discount_rate, 2)
    total = round(subtotal - discount_amount, 2)

    return {
        "order_id": f"ORD-{uuid.uuid4().hex[:8].upper()}",
        "product_id": product["id"],
        "product_name": product["name"],
        "quantity": payload.quantity,
        "subtotal": subtotal,
        "discount_rate": discount_rate,
        "discount_amount": discount_amount,
        "total": total,
        "status": "created",
    }


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/login")


@app.get("/login", response_class=HTMLResponse, include_in_schema=False)
def login_page() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Demo Shop - Login</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 420px; margin: 60px auto; }
    .field { margin-bottom: 12px; }
    label { display: block; margin-bottom: 4px; }
    input { width: 100%; padding: 8px; box-sizing: border-box; }
    button { padding: 10px 16px; cursor: pointer; }
    .error { color: #b00020; margin-top: 12px; min-height: 20px; }
  </style>
</head>
<body>
  <h1 data-test="login-title">Demo Shop Login</h1>
  <form id="login-form">
    <div class="field">
      <label for="username">Username</label>
      <input id="username" name="username" data-test="username" type="text" />
    </div>
    <div class="field">
      <label for="password">Password</label>
      <input id="password" name="password" data-test="password" type="password" />
    </div>
    <button type="submit" data-test="login-button">Login</button>
    <div class="error" data-test="error-message" style="display:none;"></div>
  </form>
  <script>
    document.getElementById('login-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const username = document.querySelector('[data-test="username"]').value;
      const password = document.querySelector('[data-test="password"]').value;
      const errBox = document.querySelector('[data-test="error-message"]');
      errBox.style.display = 'none';
      errBox.textContent = '';

      const resp = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });

      if (resp.ok) {
        const data = await resp.json();
        sessionStorage.setItem('auth_token', data.token);
        window.location.href = '/inventory';
      } else {
        const err = await resp.json();
        errBox.textContent = err.detail || 'Login failed';
        errBox.style.display = 'block';
      }
    });
  </script>
</body>
</html>
"""


@app.get("/inventory", response_class=HTMLResponse, include_in_schema=False)
def inventory_page() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Demo Shop - Inventory</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 820px; margin: 32px auto; }
    header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
    .badge { background: #1976d2; color: #fff; border-radius: 12px; padding: 4px 10px; }
    .grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }
    .card { border: 1px solid #ddd; padding: 14px; border-radius: 6px; }
    button { padding: 8px 12px; cursor: pointer; margin-top: 8px; }
  </style>
</head>
<body>
  <header>
    <h1 data-test="inventory-title">Products</h1>
    <div>
      <label for="sort">Sort:</label>
      <select id="sort" data-test="sort-select">
        <option value="default">Default</option>
        <option value="price_asc">Price: Low to High</option>
        <option value="price_desc">Price: High to Low</option>
      </select>
      <span style="margin-left: 16px;">Cart: <span class="badge" data-test="cart-badge">0</span></span>
    </div>
  </header>
  <div id="inventory-list" class="grid" data-test="inventory-list"></div>
  <script>
    let allProducts = [];
    const cart = new Set();

    function updateBadge() {
      document.querySelector('[data-test="cart-badge"]').textContent = String(cart.size);
    }

    function renderProducts(items) {
      const container = document.getElementById('inventory-list');
      container.innerHTML = '';
      for (const item of items) {
        const card = document.createElement('div');
        card.className = 'card';
        card.setAttribute('data-test', 'inventory-item');
        const inCart = cart.has(item.id);
        card.innerHTML = `
          <h3 data-test="item-name">${item.name}</h3>
          <p data-test="item-price" data-price="${item.price}">$${item.price.toFixed(2)}</p>
          <button
            data-test="${inCart ? 'remove-' + item.id : 'add-to-cart-' + item.id}"
            onclick="toggleCart(${item.id})"
          >${inCart ? 'Remove' : 'Add to cart'}</button>
        `;
        container.appendChild(card);
      }
    }

    window.toggleCart = function(productId) {
      if (cart.has(productId)) {
        cart.delete(productId);
      } else {
        cart.add(productId);
      }
      updateBadge();
      applySort();
    };

    function applySort() {
      const mode = document.querySelector('[data-test="sort-select"]').value;
      const copy = [...allProducts];
      if (mode === 'price_asc') {
        copy.sort((a, b) => a.price - b.price);
      } else if (mode === 'price_desc') {
        copy.sort((a, b) => b.price - a.price);
      }
      renderProducts(copy);
    }

    document.querySelector('[data-test="sort-select"]').addEventListener('change', applySort);

    fetch('/api/products')
      .then(r => r.json())
      .then(data => {
        allProducts = data;
        applySort();
      });
  </script>
</body>
</html>
"""
