# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import uuid
import pytest
from datetime import datetime
from unittest.mock import AsyncMock
from fastapi import status
from plane.fastapi.api.dependencies.auth import get_current_user
from plane.fastapi.core.db import get_db
from plane.fastapi.main import app
from plane.fastapi.models.user import User
from plane.fastapi.models.workspace import Workspace, WorkspaceMember

MOCK_USER_ID = "00000000-0000-0000-0000-000000000000"
MOCK_WS_ID = "11111111-1111-1111-1111-111111111111"


class MockResult:
    """Mock database execution result mimicking SQLAlchemy Result APIs."""
    def __init__(self, rows):
        self._rows = rows

    def __iter__(self):
        return iter(self._rows)

    def first(self):
        return self._rows[0] if self._rows else None

    def scalar_one_or_none(self):
        if not self._rows:
            return None
        row = self._rows[0]
        return row[0] if isinstance(row, (tuple, list)) else row

    def scalars(self):
        class MockScalars:
            def __init__(self, items):
                self._items = items
            def all(self):
                return [item[0] if isinstance(item, (tuple, list)) else item for item in self._items]
        return MockScalars(self._rows)


async def mock_get_current_user():
    """Mock user dependency override."""
    return User(
        id=uuid.UUID(MOCK_USER_ID),
        username="test_user",
        email="test_user@plane.so",
        first_name="Test",
        last_name="User",
        display_name="Test User",
        is_active=True,
    )


@pytest.fixture(autouse=True)
def override_auth():
    """Automatically override authentication for test module."""
    app.dependency_overrides[get_current_user] = mock_get_current_user
    yield
    app.dependency_overrides.clear()


def test_list_workspaces(fastapi_client):
    """Test retrieving workspaces listing for the authenticated user."""
    mock_db = AsyncMock()
    now = datetime.utcnow()
    mock_ws = Workspace(
        id=uuid.UUID(MOCK_WS_ID),
        name="Test Workspace",
        slug="test-ws",
        owner_id=uuid.UUID(MOCK_USER_ID),
        timezone="UTC",
        created_at=now,
        updated_at=now,
    )

    mock_db.execute.return_value = MockResult([(mock_ws, 5, 20)])
    app.dependency_overrides[get_db] = lambda: mock_db

    response = fastapi_client.get("/api/v1/workspaces/")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Test Workspace"
    assert data[0]["slug"] == "test-ws"
    assert data[0]["totalMembers"] == 5
    assert data[0]["role"] == 20


def test_get_workspace(fastapi_client):
    """Test retrieving a specific workspace details by its slug."""
    mock_db = AsyncMock()

    # 1. Membership check query result
    member_link = WorkspaceMember(
        id=uuid.uuid4(),
        role=20,
    )

    # 2. Workspace details query result
    now = datetime.utcnow()
    mock_ws = Workspace(
        id=uuid.UUID(MOCK_WS_ID),
        name="Test Workspace",
        slug="test-ws",
        owner_id=uuid.UUID(MOCK_USER_ID),
        timezone="UTC",
        created_at=now,
        updated_at=now,
    )

    # Side effects: membership check returns active member, workspace details returns target info
    mock_db.execute.side_effect = [
        MockResult([member_link]),
        MockResult([(mock_ws, 5, 20)]),
    ]

    app.dependency_overrides[get_db] = lambda: mock_db

    response = fastapi_client.get(f"/api/v1/workspaces/test-ws/")
    print(f"DEBUG: Response status = {response.status_code}, body = {response.text}")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["name"] == "Test Workspace"
    assert data["slug"] == "test-ws"
    assert data["totalMembers"] == 5
    assert data["role"] == 20


def test_get_workspace_not_found(fastapi_client):
    """Test retrieving workspace fails with 404 when membership is missing."""
    mock_db = AsyncMock()
    mock_db.execute.return_value = MockResult([])
    app.dependency_overrides[get_db] = lambda: mock_db

    response = fastapi_client.get(f"/api/v1/workspaces/unknown-ws/")
    assert response.status_code == status.HTTP_404_NOT_FOUND
