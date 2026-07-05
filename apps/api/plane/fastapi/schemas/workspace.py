# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from pydantic.alias_generators import to_camel
from plane.fastapi.schemas.user import UserLiteResponse



class WorkspaceConfigModel(BaseModel):
    """Base model that configures camelCase serialization and ORM loading."""
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True
    )


class WorkspaceBase(WorkspaceConfigModel):
    name: Optional[str] = Field(None, max_length=80, description="Workspace name")
    logo: Optional[str] = Field(None, description="Logo URL or asset ID")
    slug: Optional[str] = Field(None, max_length=48, description="Unique workspace slug identifier")
    organization_size: Optional[str] = Field(None, max_length=20, description="Organization size")
    timezone: str = Field("UTC", description="Workspace timezone")
    background_color: Optional[str] = Field(None, description="Workspace brand background color")


class WorkspaceCreate(WorkspaceBase):
    name: str = Field(..., max_length=80, description="Name of the workspace")
    slug: str = Field(..., max_length=48, description="Unique workspace slug")


class WorkspaceUpdate(WorkspaceConfigModel):
    """All fields optional for PATCH updates."""
    name: Optional[str] = Field(None, max_length=80, description="Workspace name")
    logo: Optional[str] = Field(None, description="Logo URL or asset ID")
    slug: Optional[str] = Field(None, max_length=48, description="Unique workspace slug identifier")
    organization_size: Optional[str] = Field(None, max_length=20, description="Organization size")
    timezone: Optional[str] = Field(None, description="Workspace timezone")
    background_color: Optional[str] = Field(None, description="Workspace brand background color")


class WorkspaceResponse(WorkspaceBase):
    id: uuid.UUID = Field(..., description="Unique database ID")
    owner_id: uuid.UUID = Field(..., description="ID of the user who owns the workspace")
    created_at: datetime = Field(..., description="Timestamp when created")
    updated_at: datetime = Field(..., description="Timestamp when last updated")
    total_members: Optional[int] = Field(None, description="Number of members in the workspace")
    role: Optional[int] = Field(None, description="Role of the current user in this workspace")


class WorkspaceInDB(WorkspaceResponse):
    """Internal database representation."""
    doc_type: str = "workspace"


class WorkspaceMemberResponse(WorkspaceConfigModel):
    id: uuid.UUID
    workspace_id: uuid.UUID
    member_id: uuid.UUID
    role: int
    company_role: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    member: Optional[UserLiteResponse] = None

    @classmethod
    def from_orm_custom(cls, obj) -> "WorkspaceMemberResponse":
        from plane.fastapi.schemas.user import UserLiteResponse
        instance = cls.model_validate(obj)
        if hasattr(obj, "member") and obj.member:
            instance.member = UserLiteResponse.from_orm_custom(obj.member)
        return instance

