# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

from fastapi import APIRouter

router = APIRouter()


@router.get("/health", status_code=200)
async def health_check():
    return {
        "status": "healthy",
        "service": "Plane FastAPI API",
        "version": "0.1.0"
    }
