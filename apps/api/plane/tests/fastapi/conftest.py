# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import pytest
import pytest_asyncio
from httpx import AsyncClient
from fastapi.testclient import TestClient
from plane.fastapi.main import app


@pytest.fixture
def fastapi_client():
    """Sync TestClient for FastAPI"""
    return TestClient(app)


@pytest_asyncio.fixture
async def fastapi_async_client():
    """AsyncClient for FastAPI tests requiring async context"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
