import os
from flask import Flask, render_template, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "local-demo-change-this-secret")

PRODUCTS = [
    {"id": 1, "name": "Wireless Headphones", "price": 2499, "description": "Comfortable wireless audio.", "emoji": "🎧"},
    {"id": 2, "name": "Smart Watch", "price": 3999, "description": "Track activity and notifications.", "emoji": "⌚"},
    {"id": 3, "name": "Running Shoes", "price": 2999, "description": "Lightweight everyday trainers.", "emoji": "👟"},
    {"id": 4, "name": "Backpack", "price": 1499, "description": "Everyday travel backpack.", "emoji": "🎒"},
    {"id": 5, "name": "Coffee Maker", "price": 2199, "description": "Brew coffee at home.", "emoji": "☕"},
    {"id": 6, "name": "Desk Lamp", "price": 899, "description": "LED lamp for your workspace.", "emoji": "💡"},
]

def cart_items():
    cart_data = session.get("cart", {})
    result = []
    for product in PRODUCTS:
        quantity = int(cart_data.get(str(product["id"]), 0))
        if quantity:
            result.append({**product, "quantity": quantity, "subtotal": quantity * product["price"]})
    return result

@app.get("/")
def index():
    return render_template("index.html", products=PRODUCTS)

@app.get("/cart")
def cart():
    items = cart_items()
    return render_template("cart.html", items=items, total=sum(x["subtotal"] for x in items))

@app.post("/cart/add/<int:product_id>")
def add_to_cart(product_id):
    if not any(p["id"] == product_id for p in PRODUCTS):
        flash("Product not found.", "error")
        return redirect(url_for("index"))
    data = session.get("cart", {})
    key = str(product_id)
    data[key] = min(int(data.get(key, 0)) + 1, 10)
    session["cart"] = data
    flash("Product added to your cart.", "success")
    return redirect(url_for("index"))

@app.post("/cart/remove/<int:product_id>")
def remove_from_cart(product_id):
    data = session.get("cart", {})
    data.pop(str(product_id), None)
    session["cart"] = data
    return redirect(url_for("cart"))

@app.post("/checkout")
def checkout():
    items = cart_items()
    if not items:
        flash("Your cart is empty.", "error")
        return redirect(url_for("cart"))
    total = sum(x["subtotal"] for x in items)
    session["cart"] = {}
    return render_template("checkout.html", total=total)

@app.get("/health")
def health():
    return {"status": "healthy", "application": "cloudcart"}, 200

@app.get("/ready")
def ready():
    return {"status": "ready"}, 200

@app.get("/version")
def version():
    return {"version": os.environ.get("APP_VERSION", "local")}, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
