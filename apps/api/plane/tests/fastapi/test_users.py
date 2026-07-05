# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import uuid
import pytest
from plane.fastapi.api.dependencies.auth import get_current_user
from plane.fastapi.main import app
from plane.fastapi.models.user import User

MOCK_USER_ID = "00000000-0000-0000-0000-000000000000"


from datetime import datetime

async def mock_get_current_user():
    """Mock dependency override to return a predefined User instance"""
    now = datetime.utcnow()
    return User(
        id=uuid.UUID(MOCK_USER_ID),
        username="test_user",
        email="test_user@plane.so",
        first_name="Test",
        last_name="User",
        display_name="Test User",
        avatar="http://test.com/avatar.png",
        user_timezone="UTC",
        created_at=now,
        updated_at=now,
        is_active=True,
        is_superuser=False,
        is_staff=False,
        is_email_verified=True,
    )



@pytest.fixture(autouse=True)
def override_auth():
    """Automatically override authentication dependency for this test module"""
    app.dependency_overrides[get_current_user] = mock_get_current_user
    yield
    app.dependency_overrides.clear()


def test_get_me(fastapi_client):
    """Verify that /users/me returns authenticated user details in camelCase format"""
    response = fastapi_client.get("/api/v1/users/me")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == MOCK_USER_ID
    assert data["username"] == "test_user"
    assert data["email"] == "test_user@plane.so"
    assert data["displayName"] == "Test User"
    assert data["avatarUrl"] == "http://test.com/avatar.png"
