# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

from sqlalchemy import Column, String, DateTime, JSON, Text
from plane.fastapi.models.base import Base


class Session(Base):
    __tablename__ = "sessions"

    session_key = Column(String(128), primary_key=True, index=True)
    session_data = Column(Text, nullable=False)
    expire_date = Column(DateTime, nullable=False)
    user_id = Column(String(50), index=True, nullable=True)
    device_info = Column(JSON, nullable=True)

    def __str__(self):
        return self.session_key
