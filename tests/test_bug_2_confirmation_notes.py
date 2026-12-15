def test_order_confirmation_shows_customer_notes(client, login):
    login(client, "ana")
    response = client.post(
        "/order/new",
        data={
            "customer-name": "Ana",
            "item": "1",
            "quantity": "1",
            "notes": "Please include my special request",
        },
    )
    assert response.status_code == 302

    confirmation = client.get(response.headers["Location"])

    assert b"Please include my special request" in confirmation.data
