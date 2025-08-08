import pytest
import pytest_asyncio
from httpx import AsyncClient
from app.main import app

# Test data
test_user_data = {
    "email": "watchtest@example.com",
    "password": "testpassword123"
}

test_watch_data = {
    "name": "Test Product",
    "url": "https://example.com/product",
    "desired_price": 100.0,
    "notify_email": "test@example.com",
    "css_selector": ".price"
}

@pytest_asyncio.fixture
async def async_client():
    async with AsyncClient(base_url="http://test") as client:
        yield client

@pytest_asyncio.fixture
async def auth_token(async_client: AsyncClient):
    await async_client.post("/api/v1/auth/register", json=test_user_data)
    
    response = await async_client.post(
        "/api/v1/auth/login",
        data={
            "username": test_user_data["email"],
            "password": test_user_data["password"]
        }
    )
    
    data = response.json()
    return data["access_token"]

@pytest.mark.asyncio
async def test_create_watch_authenticated(async_client: AsyncClient, auth_token: str):
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    response = await async_client.post(
        "/api/v1/watch",
        json=test_watch_data,
        headers=headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == test_watch_data["name"]
    assert data["url"] == test_watch_data["url"]
    assert data["desired_price"] == test_watch_data["desired_price"]
    assert "id" in data

@pytest.mark.asyncio
async def test_create_watch_unauthenticated(async_client: AsyncClient):
    response = await async_client.post(
        "/api/v1/watch",
        json=test_watch_data
    )
    
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_list_watches_authenticated(async_client: AsyncClient, auth_token: str):
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    await async_client.post(
        "/api/v1/watch",
        json=test_watch_data,
        headers=headers
    )
    
    response = await async_client.get("/api/v1/watch", headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["name"] == test_watch_data["name"]

@pytest.mark.asyncio
async def test_list_watches_unauthenticated(async_client: AsyncClient):
    response = await async_client.get("/api/v1/watch")
    
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_create_watch_invalid_data(async_client: AsyncClient, auth_token: str):
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    invalid_data = {
        "name": "Test Product",
        "url": "not-a-valid-url",
        "desired_price": -10.0
    }
    
    response = await async_client.post(
        "/api/v1/watch",
        json=invalid_data,
        headers=headers
    )
    
    assert response.status_code == 422
