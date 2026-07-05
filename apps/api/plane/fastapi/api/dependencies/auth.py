# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import uuid
from datetime import datetime
from typing import Optional
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from plane.fastapi.core.config import settings
from plane.fastapi.core.db import get_db
from plane.fastapi.models.user import User
from plane.fastapi.models.session import Session as DbSession
from plane.fastapi.models.api import APIToken


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    FastAPI dependency injection to authenticate and fetch the current user.
    Checks cookie-based session first, and falls back to API Token headers.
    """
    user_id_str: Optional[str] = None
    
    # 1. Attempt Cookie Session Authentication
    session_key = (
        request.cookies.get(settings.SESSION_COOKIE_NAME) or
        request.cookies.get(settings.ADMIN_SESSION_COOKIE_NAME)
    )
    
    if session_key:
        # Fetch the session row from Postgres
        stmt = select(DbSession).where(DbSession.session_key == session_key)
        result = await db.execute(stmt)
        session_obj = result.scalar_one_or_none()
        
        # Validate session lifecycle
        if session_obj and session_obj.expire_date > datetime.utcnow():
            user_id_str = session_obj.user_id

    # 2. Attempt API Key (X-API-KEY) Header Authentication if no session cookie was matched
    if not user_id_str:
        api_key = (
            request.headers.get("x-api-key") or
            request.headers.get("http_x_api_key")
        )
        
        if api_key:
            stmt = select(APIToken).where(APIToken.token == api_key)
            result = await db.execute(stmt)
            token_obj = result.scalar_one_or_none()
            
            # Validate token lifecycle
            if token_obj and token_obj.is_active:
                if token_obj.expired_at is None or token_obj.expired_at > datetime.utcnow():
                    user_id_str = str(token_obj.user_id)

    # 3. Resolve the user if we found a user_id
    if user_id_str:
        try:
            user_uuid = uuid.UUID(user_id_str)
            stmt = select(User).where(User.id == user_uuid)
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()
            
            # Validate user is active and exists
            if user and user.is_active:
                return user
        except ValueError:
            pass  # Invalid UUID format string

    # 4. Fail if unauthorized
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated"
    )
