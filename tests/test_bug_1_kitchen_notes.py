def test_kitchen_board_shows_customer_notes(client, login):
    login(client, "ana")
    placed = client.post(
        "/order/new",
        data={
            "customer-name": "Ana",
            "item": "1",
            "quantity": "1",
            "notes": "Please include my special request",
        },
    )
    assert placed.status_code == 302
    client.get("/logout")
    login(client, "staff", "staff1234")

    response = client.get("/kitchen")

    assert b"Please include my special request" in response.data
