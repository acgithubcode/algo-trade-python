from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.broker import Broker, BrokerSession, SupportedBroker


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
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_list_brokers_returns_supported_brokers(client: TestClient) -> None:
    response = client.get("/brokers", headers=auth_headers(client))

    assert response.status_code == 200
    assert response.json() == [
        {"name": "UPSTOX", "display_name": "Upstox", "is_active": True},
        {"name": "ZERODHA", "display_name": "Zerodha", "is_active": True},
    ]


def test_connect_returns_placeholder_auth_url(client: TestClient) -> None:
    response = client.post(
        "/brokers/connect",
        json={"broker": "ZERODHA"},
        headers=auth_headers(client),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["broker"] == "ZERODHA"
    assert body["auth_url"].startswith("https://placeholder.local/zerodha/connect")
    assert body["state"]


def test_callback_stores_encrypted_token_and_status_is_connected(
    client: TestClient,
    db: Session,
) -> None:
    headers = auth_headers(client)
    response = client.post(
        "/brokers/callback",
        json={"broker": "ZERODHA", "request_token": "request-token"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["connected"] is True

    broker = db.scalar(select(Broker).where(Broker.name == SupportedBroker.ZERODHA))
    assert broker is not None
    session = db.scalar(select(BrokerSession).where(BrokerSession.broker_id == broker.id))
    assert session is not None
    assert session.encrypted_access_token is not None
    assert "request-token" not in session.encrypted_access_token
    assert "zerodha-placeholder-access-token" not in session.encrypted_access_token

    status_response = client.get("/brokers/status", headers=headers)
    assert status_response.status_code == 200
    zerodha_status = next(
        item for item in status_response.json()["brokers"] if item["broker"] == "ZERODHA"
    )
    assert zerodha_status["connected"] is True
    assert zerodha_status["connected_at"] is not None


def test_disconnect_clears_token_and_status_is_disconnected(
    client: TestClient,
    db: Session,
) -> None:
    headers = auth_headers(client)
    client.post(
        "/brokers/callback",
        json={"broker": "UPSTOX", "request_token": "request-token"},
        headers=headers,
    )

    response = client.post(
        "/brokers/disconnect",
        json={"broker": "UPSTOX"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["connected"] is False

    broker = db.scalar(select(Broker).where(Broker.name == SupportedBroker.UPSTOX))
    assert broker is not None
    session = db.scalar(select(BrokerSession).where(BrokerSession.broker_id == broker.id))
    assert session is not None
    assert session.encrypted_access_token is None
    assert session.is_connected is False

    status_response = client.get("/brokers/status", headers=headers)
    upstox_status = next(
        item for item in status_response.json()["brokers"] if item["broker"] == "UPSTOX"
    )
    assert upstox_status["connected"] is False
    assert upstox_status["connected_at"] is None
