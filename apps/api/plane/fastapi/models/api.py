# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import uuid
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from plane.fastapi.models.base import SQLAlchemyBaseModel


class APIToken(SQLAlchemyBaseModel):
    __tablename__ = "api_tokens"

    label = Column(String(255), nullable=False)
    description = Column(Text, nullable=False, default="")
    is_active = Column(Boolean, default=True, nullable=False)
    last_used = Column(DateTime, nullable=True)
    token = Column(String(255), unique=True, index=True, nullable=False)
    user_id = Column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False
    )
    user_type = Column(Integer, default=0, nullable=False)
    workspace_id = Column(
        UUID(as_uuid=True), 
        ForeignKey("workspaces.id", ondelete="CASCADE"), 
        nullable=True
    )
    expired_at = Column(DateTime, nullable=True)
    is_service = Column(Boolean, default=False, nullable=False)
    allowed_rate_limit = Column(String(255), default="60/min", nullable=False)

    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    workspace = relationship("Workspace", foreign_keys=[workspace_id])

    def __str__(self):
        return self.token
