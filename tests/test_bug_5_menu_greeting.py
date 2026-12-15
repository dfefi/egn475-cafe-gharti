def test_menu_greeting_is_not_hardcoded_to_demo_customer(client):
    response = client.get("/menu")

    assert b"Welcome to Cafe Gharti" in response.data
    assert b"Good morning, Maya" not in response.data
