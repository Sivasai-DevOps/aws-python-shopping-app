import app as shopping

def test_homepage_lists_products():
    response = shopping.app.test_client().get("/")
    assert response.status_code == 200
    assert b"Wireless Headphones" in response.data

def test_health_endpoint():
    response = shopping.app.test_client().get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"

def test_add_to_cart_and_view_cart():
    client = shopping.app.test_client()
    client.post("/cart/add/1")
    response = client.get("/cart")
    assert response.status_code == 200
    assert b"Wireless Headphones" in response.data

def test_checkout_requires_items():
    response = shopping.app.test_client().post("/checkout", follow_redirects=True)
    assert response.status_code == 200
    assert b"Your cart is empty" in response.data
