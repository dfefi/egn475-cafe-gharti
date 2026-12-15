def test_authenticated_pages_and_logout_response_are_not_cacheable(client, login):
    login(client, "ana")

    private_page = client.get("/orders")
    logout_response = client.get("/logout")

    assert "no-store" in private_page.headers.get("Cache-Control", "")
    assert "no-store" in logout_response.headers.get("Cache-Control", "")
