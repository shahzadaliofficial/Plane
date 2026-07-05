# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

from fastapi import APIRouter
from plane.fastapi.api.v1.endpoints import health, user, workspace

v1_router = APIRouter()
v1_router.include_router(health.router, tags=["health"])
v1_router.include_router(user.router, tags=["users"])
v1_router.include_router(workspace.router, tags=["workspaces"])


