def get_mock_products() -> list[dict]:
    """Small product catalog used before Shopify integration."""
    return [
        {
            "id": "prod_001",
            "title": "Everyday Cotton T-Shirt",
            "price": 24.99,
            "in_stock": True,
        },
        {
            "id": "prod_002",
            "title": "Lightweight Travel Hoodie",
            "price": 59.99,
            "in_stock": True,
        },
    ]


def get_mock_orders() -> list[dict]:
    """Small order list used before Shopify integration."""
    return [
        {
            "id": "order_1001",
            "customer_id": "cust_001",
            "status": "fulfilled",
            "tracking_number": "TRACK123",
        },
        {
            "id": "order_1002",
            "customer_id": "cust_002",
            "status": "processing",
            "tracking_number": None,
        },
    ]
