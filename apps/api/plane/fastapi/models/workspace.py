# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import uuid
from sqlalchemy import Column, String, Boolean, Text, ForeignKey, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from plane.fastapi.models.base import SQLAlchemyBaseModel


class Workspace(SQLAlchemyBaseModel):
    __tablename__ = "workspaces"

    name = Column(String(80), nullable=False)
    logo = Column(Text, nullable=True)
    owner_id = Column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False
    )
    slug = Column(String(48), unique=True, index=True, nullable=False)
    organization_size = Column(String(20), nullable=True)
    timezone = Column(String(255), default="UTC", nullable=False)
    background_color = Column(String(255), nullable=True)

    # Relationships
    owner = relationship("User", foreign_keys=[owner_id])
    members = relationship(
        "WorkspaceMember", 
        back_populates="workspace", 
        cascade="all, delete-orphan"
    )

    def __str__(self):
        return self.name


class WorkspaceMember(SQLAlchemyBaseModel):
    __tablename__ = "workspace_members"

    workspace_id = Column(
        UUID(as_uuid=True), 
        ForeignKey("workspaces.id", ondelete="CASCADE"), 
        nullable=False
    )
    member_id = Column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=False
    )
    role = Column(Integer, default=5, nullable=False)
    company_role = Column(Text, nullable=True)
    view_props = Column(JSON, nullable=False, default=dict)
    default_props = Column(JSON, nullable=False, default=dict)
    issue_props = Column(JSON, nullable=False, default=dict)
    is_active = Column(Boolean, default=True, nullable=False)
    getting_started_checklist = Column(JSON, nullable=False, default=dict)
    tips = Column(JSON, nullable=False, default=dict)
    explored_features = Column(JSON, nullable=False, default=dict)

    # Relationships
    workspace = relationship("Workspace", back_populates="members")
    member = relationship("User", foreign_keys=[member_id])

    def __str__(self):
        return f"{self.member_id} <{self.workspace_id}>"
