# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, declared_attr


class Base(DeclarativeBase):
    """SQLAlchemy Declarative Base class"""
    pass


class AuditMixin:
    """Audit fields matching Django's AuditModel/TimeAuditModel/SoftDeleteModel"""
    created_at = Column(
        DateTime, 
        default=datetime.utcnow, 
        nullable=False, 
        server_default=text("CURRENT_TIMESTAMP")
    )
    updated_at = Column(
        DateTime, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow, 
        nullable=False, 
        server_default=text("CURRENT_TIMESTAMP")
    )
    deleted_at = Column(DateTime, nullable=True)

    @declared_attr
    def created_by_id(cls):
        return Column(
            UUID(as_uuid=True), 
            ForeignKey("users.id", ondelete="SET NULL"), 
            nullable=True
        )

    @declared_attr
    def updated_by_id(cls):
        return Column(
            UUID(as_uuid=True), 
            ForeignKey("users.id", ondelete="SET NULL"), 
            nullable=True
        )


class SQLAlchemyBaseModel(Base, AuditMixin):
    """Base class for SQLAlchemy models that maps to Django's BaseModel"""
    __abstract__ = True

    id = Column(
        UUID(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4, 
        index=True
    )
