import pytest
from httpx import AsyncClient

@pytest.fixture
async def token(client: AsyncClient):
    await client.post(
        "/api/v1/auth/register",
        json={"email": "book@example.com", "username": "bookuser", "password": "testpassword123"}
    )
    response = await client.post(
        "/api/v1/auth/login",
        data={"username": "bookuser", "password": "testpassword123"}
    )
    return response.json()["access_token"]

@pytest.mark.asyncio
async def test_create_book(client: AsyncClient, token: str):
    headers = {"Authorization": f"Bearer {token}"}
    response = await client.post(
        "/api/v1/books/",
        json={"title": "Test Book", "author": "Test Author", "genre": "Tech"},
        headers=headers
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Test Book"

@pytest.mark.asyncio
async def test_get_books(client: AsyncClient, token: str):
    headers = {"Authorization": f"Bearer {token}"}
    response = await client.get("/api/v1/books/", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)
