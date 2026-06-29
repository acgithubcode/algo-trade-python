from fastapi.testclient import TestClient


def auth_headers(client: TestClient) -> dict[str, str]:
    signup_response = client.post(
        "/auth/signup",
        json={
            "name": "Aman",
            "email": "aman@example.com",
            "password": "strong-password",
        },
    )
    assert signup_response.status_code == 201
    login_response = client.post(
        "/auth/login",
        data={"username": "aman@example.com", "password": "strong-password"},
    )
    assert login_response.status_code == 200
    return {"Authorization": f"Bearer {login_response.json()['access_token']}"}


def test_watchlist_starts_empty(client: TestClient) -> None:
    response = client.get("/watchlist", headers=auth_headers(client))

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Default"
    assert body["items"] == []


def test_add_watchlist_item(client: TestClient) -> None:
    response = client.post(
        "/watchlist/items",
        json={"symbol": "RELIANCE", "exchange": "NSE"},
        headers=auth_headers(client),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["instrument"]["symbol"] == "RELIANCE"
    assert body["instrument"]["exchange"] == "NSE"

    watchlist_response = client.get(
        "/watchlist",
        headers=auth_headers_for_existing_user(client),
    )
    assert watchlist_response.status_code == 200
    assert len(watchlist_response.json()["items"]) == 1


def test_add_watchlist_item_rejects_duplicate(client: TestClient) -> None:
    headers = auth_headers(client)
    payload = {"symbol": "TCS", "exchange": "NSE"}

    first_response = client.post("/watchlist/items", json=payload, headers=headers)
    second_response = client.post("/watchlist/items", json=payload, headers=headers)

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Instrument is already in the watchlist"


def test_delete_watchlist_item(client: TestClient) -> None:
    headers = auth_headers(client)
    add_response = client.post(
        "/watchlist/items",
        json={"symbol": "INFY", "exchange": "NSE"},
        headers=headers,
    )
    assert add_response.status_code == 201
    item_id = add_response.json()["id"]

    delete_response = client.delete(f"/watchlist/items/{item_id}", headers=headers)

    assert delete_response.status_code == 204
    watchlist_response = client.get("/watchlist", headers=headers)
    assert watchlist_response.status_code == 200
    assert watchlist_response.json()["items"] == []


def test_delete_watchlist_item_rejects_missing_item(client: TestClient) -> None:
    response = client.delete("/watchlist/items/999", headers=auth_headers(client))

    assert response.status_code == 404
    assert response.json()["detail"] == "Watchlist item not found"


def auth_headers_for_existing_user(client: TestClient) -> dict[str, str]:
    login_response = client.post(
        "/auth/login",
        data={"username": "aman@example.com", "password": "strong-password"},
    )
    assert login_response.status_code == 200
    return {"Authorization": f"Bearer {login_response.json()['access_token']}"}
