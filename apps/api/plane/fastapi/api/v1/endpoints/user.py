# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

from fastapi import APIRouter, Depends
from plane.fastapi.api.dependencies.auth import get_current_user
from plane.fastapi.models.user import User
from plane.fastapi.schemas.user import UserResponse

router = APIRouter()


@router.get("/users/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Retrieve the authenticated user's profile information.
    """
    return UserResponse.from_orm_custom(current_user)
