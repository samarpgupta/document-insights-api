import pytest
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
@patch("app.routes.users.documents_collection")
async def test_list_documents(mock_collection, client):

    mock_cursor = AsyncMock()
    mock_cursor.__aiter__.return_value = [
        {
            "_id": "1",
            "user_id": "user_1",
            "title": "Doc",
            "status": "completed"
        }
    ]

    mock_collection.find.return_value.skip.return_value.limit.return_value = mock_cursor

    response = await client.get("/users/user_1/documents")

    assert response.status_code == 200
    assert len(response.json()) == 1


@pytest.mark.asyncio
@patch("app.routes.users.documents_collection")
async def test_pagination(mock_collection, client):

    mock_cursor = AsyncMock()
    mock_cursor.__aiter__.return_value = [{"_id": "1"}]

    mock_collection.find.return_value.skip.return_value.limit.return_value = mock_cursor

    response = await client.get("/users/user_1/documents?page=1&page_size=1")

    assert response.status_code == 200


@pytest.mark.asyncio
@patch("app.routes.users.documents_collection")
async def test_empty_documents(mock_collection, client):

    mock_cursor = AsyncMock()
    mock_cursor.__aiter__.return_value = []

    mock_collection.find.return_value.skip.return_value.limit.return_value = mock_cursor

    response = await client.get("/users/user_1/documents")

    assert response.status_code == 200
    assert response.json() == []