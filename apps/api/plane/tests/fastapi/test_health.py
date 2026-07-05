# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import pytest


def test_sync_health(fastapi_client):
    """Verify health endpoint synchronously"""
    response = fastapi_client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "Plane FastAPI API",
        "version": "0.1.0"
    }


@pytest.mark.asyncio
async def test_async_health(fastapi_async_client):
    """Verify health endpoint asynchronously using pytest-asyncio"""
    response = await fastapi_async_client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "Plane FastAPI API",
        "version": "0.1.0"
    }
