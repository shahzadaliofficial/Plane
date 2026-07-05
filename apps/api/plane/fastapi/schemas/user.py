# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from pydantic.alias_generators import to_camel


class UserConfigModel(BaseModel):
    """Base model that configures camelCase serialization and ORM loading."""
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True
    )


class UserBase(UserConfigModel):
    email: Optional[EmailStr] = Field(None, description="User's email address")
    username: Optional[str] = Field(None, description="Unique username")
    first_name: Optional[str] = Field(None, description="First name")
    last_name: Optional[str] = Field(None, description="Last name")
    display_name: Optional[str] = Field(None, description="Display name")
    mobile_number: Optional[str] = Field(None, description="Mobile number")
    avatar: Optional[str] = Field(None, description="Avatar image URL or identifier")
    cover_image: Optional[str] = Field(None, description="Cover image URL")
    user_timezone: str = Field("UTC", description="User's timezone")


class UserCreate(UserBase):
    email: EmailStr = Field(..., description="Required email address")
    username: str = Field(..., description="Required unique username")
    password: str = Field(..., description="Plain-text password")


class UserUpdate(UserConfigModel):
    """All fields optional for PATCH updates."""
    first_name: Optional[str] = Field(None, description="First name")
    last_name: Optional[str] = Field(None, description="Last name")
    display_name: Optional[str] = Field(None, description="Display name")
    mobile_number: Optional[str] = Field(None, description="Mobile number")
    avatar: Optional[str] = Field(None, description="Avatar image URL or identifier")
    cover_image: Optional[str] = Field(None, description="Cover image URL")
    user_timezone: Optional[str] = Field(None, description="User's timezone")
    password: Optional[str] = Field(None, description="New plain-text password")


class UserResponse(UserBase):
    id: uuid.UUID = Field(..., description="Unique database ID")
    is_superuser: bool = Field(..., description="Is superuser")
    is_active: bool = Field(..., description="Is active user")
    is_staff: bool = Field(..., description="Is staff user")
    is_email_verified: bool = Field(..., description="Is email verified")
    created_at: datetime = Field(..., description="Timestamp when created")
    updated_at: datetime = Field(..., description="Timestamp when last updated")
    last_active: Optional[datetime] = Field(None, description="Last active timestamp")
    last_login_time: Optional[datetime] = Field(None, description="Last login timestamp")
    avatar_url: Optional[str] = Field(None, description="Computed avatar URL")

    @classmethod
    def from_orm_custom(cls, obj) -> "UserResponse":
        instance = cls.model_validate(obj)
        # Replicate Django model's avatar_url property
        if hasattr(obj, "avatar_asset") and obj.avatar_asset:
            instance.avatar_url = obj.avatar_asset.asset_url
        elif instance.avatar:
            instance.avatar_url = instance.avatar
        return instance



class UserInDB(UserResponse):
    """Internal database representation."""
    doc_type: str = "user"


class UserLiteResponse(UserConfigModel):
    id: uuid.UUID
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    avatar: Optional[str] = None
    avatar_url: Optional[str] = None
    display_name: Optional[str] = None

    @classmethod
    def from_orm_custom(cls, obj) -> "UserLiteResponse":
        instance = cls.model_validate(obj)
        if hasattr(obj, "avatar_asset") and obj.avatar_asset:
            instance.avatar_url = obj.avatar_asset.asset_url
        elif instance.avatar:
            instance.avatar_url = instance.avatar
        return instance

