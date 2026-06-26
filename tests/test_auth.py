from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.repositories.user import UserRepository


def signup_user(
    client: TestClient,
    email: str = "aman@example.com",
    password: str = "strong-password",
) -> dict:
    response = client.post(
        "/auth/signup",
        json={
            "name": "Aman",
            "email": email,
            "password": password,
        },
    )
    assert response.status_code == 201
    return response.json()


def test_signup_creates_user_with_hashed_password(
    client: TestClient,
    db: Session,
) -> None:
    response_data = signup_user(client)

    assert response_data["email"] == "aman@example.com"
    assert response_data["name"] == "Aman"
    assert "password" not in response_data
    assert "password_hash" not in response_data

    user = UserRepository(db).get_by_email("aman@example.com")
    assert user is not None
    assert user.password_hash != "strong-password"
    assert verify_password("strong-password", user.password_hash)


def test_login_returns_jwt_access_token(client: TestClient) -> None:
    signup_user(client)

    response = client.post(
        "/auth/login",
        data={"username": "aman@example.com", "password": "strong-password"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]

    me_response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {body['access_token']}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "aman@example.com"


def test_signup_rejects_duplicate_email(client: TestClient) -> None:
    signup_user(client)

    response = client.post(
        "/auth/signup",
        json={
            "name": "Aman Again",
            "email": "aman@example.com",
            "password": "another-password",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Email is already registered"


def test_login_rejects_wrong_password(client: TestClient) -> None:
    signup_user(client)

    response = client.post(
        "/auth/login",
        data={"username": "aman@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"
