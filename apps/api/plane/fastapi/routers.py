# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

from fastapi import APIRouter
from plane.fastapi.api.v1.router import v1_router

api_router = APIRouter()
api_router.include_router(v1_router)
