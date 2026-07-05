# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from plane.fastapi.models.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    username = Column(String(128), unique=True, nullable=False)
    mobile_number = Column(String(255), nullable=True)
    email = Column(String(255), unique=True, nullable=True)
    display_name = Column(String(255), nullable=False, default="")
    first_name = Column(String(255), nullable=False, default="")
    last_name = Column(String(255), nullable=False, default="")
    avatar = Column(Text, nullable=False, default="")
    cover_image = Column(String(800), nullable=True)
    
    date_joined = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_location = Column(String(255), nullable=False, default="")
    created_location = Column(String(255), nullable=False, default="")
    
    is_superuser = Column(Boolean, default=False, nullable=False)
    is_managed = Column(Boolean, default=False, nullable=False)
    is_password_expired = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_staff = Column(Boolean, default=False, nullable=False)
    is_email_verified = Column(Boolean, default=False, nullable=False)
    is_password_autoset = Column(Boolean, default=False, nullable=False)
    is_password_reset_required = Column(Boolean, default=False, nullable=False)
    token = Column(String(64), nullable=False, default="")
    
    last_active = Column(DateTime, nullable=True)
    last_login_time = Column(DateTime, nullable=True)
    last_logout_time = Column(DateTime, nullable=True)
    last_login_ip = Column(String(255), nullable=False, default="")
    last_logout_ip = Column(String(255), nullable=False, default="")
    last_login_medium = Column(String(20), default="email", nullable=False)
    last_login_uagent = Column(Text, nullable=False, default="")
    token_updated_at = Column(DateTime, nullable=True)
    
    is_bot = Column(Boolean, default=False, nullable=False)
    bot_type = Column(String(30), nullable=True)
    user_timezone = Column(String(255), default="UTC", nullable=False)
    is_email_valid = Column(Boolean, default=False, nullable=False)
    masked_at = Column(DateTime, nullable=True)
    password = Column(String(128), nullable=True)  # maps to Django's password hash column

    # Relationships
    profile = relationship("Profile", back_populates="user", uselist=False)

    def __str__(self):
        return f"{self.username} <{self.email}>"


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(
        UUID(as_uuid=True), 
        ForeignKey("users.id", ondelete="CASCADE"), 
        unique=True, 
        nullable=False
    )
    theme = Column(JSON, nullable=False, default=dict)
    is_app_rail_docked = Column(Boolean, default=True, nullable=False)
    is_tour_completed = Column(Boolean, default=False, nullable=False)
    onboarding_step = Column(JSON, nullable=False)
    use_case = Column(Text, nullable=True)
    role = Column(String(300), nullable=True)
    is_onboarded = Column(Boolean, default=False, nullable=False)
    last_workspace_id = Column(UUID(as_uuid=True), nullable=True)
    billing_address_country = Column(String(255), default="INDIA", nullable=False)
    billing_address = Column(JSON, nullable=True)
    has_billing_address = Column(Boolean, default=False, nullable=False)
    company_name = Column(String(255), nullable=False, default="")
    notification_view_mode = Column(String(255), default="full", nullable=False)
    is_smooth_cursor_enabled = Column(Boolean, default=False, nullable=False)
    is_mobile_onboarded = Column(Boolean, default=False, nullable=False)
    mobile_onboarding_step = Column(JSON, nullable=False)
    mobile_timezone_auto_set = Column(Boolean, default=False, nullable=False)
    language = Column(String(255), default="en", nullable=False)
    start_of_the_week = Column(Integer, default=0, nullable=False)
    goals = Column(JSON, nullable=False, default=dict)
    background_color = Column(String(255), nullable=False)
    is_navigation_tour_completed = Column(Boolean, default=False, nullable=False)
    has_marketing_email_consent = Column(Boolean, default=False, nullable=False)
    is_subscribed_to_changelog = Column(Boolean, default=False, nullable=False)
    product_tour = Column(JSON, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow, 
        nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="profile")
