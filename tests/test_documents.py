import pytest
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
@patch("app.services.document_service.documents_collection")
@patch("app.services.document_service.get_active_jobs", new_callable=AsyncMock)
@patch("app.services.document_service.increment_jobs", new_callable=AsyncMock)
async def test_create_document_new(mock_increment, mock_active_jobs, mock_collection, client):

    mock_active_jobs.return_value = 0
    mock_collection.find_one = AsyncMock(return_value=None)
    mock_collection.insert_one = AsyncMock(
        return_value=type("obj", (), {"inserted_id": "123"})
    )

    payload = {
        "user_id": "user_1",
        "title": "Doc",
        "content": "new content"
    }

    response = await client.post("/documents", json=payload)

    assert response.status_code == 200
    assert response.json()["document_id"] == "123"
    assert response.json()["status"] == "queued"


@pytest.mark.asyncio
@patch("app.services.document_service.documents_collection")
async def test_duplicate_document(mock_collection, client):

    mock_collection.find_one = AsyncMock(return_value={
        "_id": "existing_id",
        "status": "completed",
        "summary": "cached summary"
    })

    payload = {
        "user_id": "user_1",
        "title": "Doc",
        "content": "same content"
    }

    response = await client.post("/documents", json=payload)

    data = response.json()

    assert response.status_code == 200
    assert data["document_id"] == "existing_id"
    assert data["status"] == "completed"
    assert data["summary"] == "cached summary"


@pytest.mark.asyncio
@patch("app.services.document_service.documents_collection")
@patch("app.services.document_service.get_active_jobs", new_callable=AsyncMock)
async def test_rate_limit(mock_active_jobs, mock_collection, client):

    mock_collection.find_one = AsyncMock(return_value=None)

    mock_active_jobs.return_value = 3

    payload = {
        "user_id": "user_1",
        "title": "Doc",
        "content": "content"
    }

    response = await client.post("/documents", json=payload)

    assert response.status_code == 429


@pytest.mark.asyncio
async def test_invalid_payload(client):

    payload = {
        "user_id": "user_1"
    }

    response = await client.post("/documents", json=payload)

    assert response.status_code == 422


@pytest.mark.asyncio
@patch("app.services.document_service.documents_collection")
async def test_get_document(mock_collection, client):

    valid_id = "507f1f77bcf86cd799439011"

    mock_collection.find_one = AsyncMock(return_value={
        "_id": valid_id,
        "user_id": "user_1",
        "title": "Doc",
        "status": "completed",
        "summary": "summary"
    })

    response = await client.get(f"/documents/{valid_id}")

    assert response.status_code == 200
    assert response.json()["id"] == valid_id
