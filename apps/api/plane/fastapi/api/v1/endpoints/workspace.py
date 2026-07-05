# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import os
import re
import uuid
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func, and_, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from plane.fastapi.core.db import get_db
from plane.fastapi.models.user import User, Profile
from plane.fastapi.models.workspace import Workspace, WorkspaceMember
from plane.fastapi.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceUpdate,
    WorkspaceResponse,
    WorkspaceMemberResponse,
)
from plane.fastapi.api.dependencies.auth import get_current_user

# Share Django validation logic and restricted slugs
from plane.utils.constants import RESTRICTED_WORKSPACE_SLUGS
from plane.utils.url import contains_url
from plane.utils.content_validator import has_alphanumeric
from plane.bgtasks.workspace_seed_task import workspace_seed

router = APIRouter()


def validate_workspace_name(name: str):
    if contains_url(name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name must not contain URLs",
        )
    if not has_alphanumeric(name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name must contain at least one letter or number",
        )


def validate_workspace_slug(slug: str):
    if slug in RESTRICTED_WORKSPACE_SLUGS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Slug is not valid",
        )
    if not re.match(r"^[a-zA-Z0-9_-]+$", slug):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Slug can only contain letters, numbers, hyphens (-), and underscores (_)",
        )


@router.get("/workspaces/", response_model=List[WorkspaceResponse])
async def list_workspaces(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all workspaces the current user belongs to."""
    # Subquery to calculate total members per workspace
    member_count_sub = (
        select(func.count(WorkspaceMember.id))
        .join(User, WorkspaceMember.member_id == User.id)
        .where(
            and_(
                WorkspaceMember.workspace_id == Workspace.id,
                WorkspaceMember.is_active == True,
                User.is_bot == False,
            )
        )
        .scalar_subquery()
    )

    # Subquery to get current user's role in each workspace
    role_sub = (
        select(WorkspaceMember.role)
        .where(
            and_(
                WorkspaceMember.workspace_id == Workspace.id,
                WorkspaceMember.member_id == current_user.id,
                WorkspaceMember.is_active == True,
            )
        )
        .scalar_subquery()
    )

    query = (
        select(
            Workspace,
            member_count_sub.label("total_members"),
            role_sub.label("role"),
        )
        .join(WorkspaceMember, Workspace.id == WorkspaceMember.workspace_id)
        .where(
            and_(
                WorkspaceMember.member_id == current_user.id,
                WorkspaceMember.is_active == True,
            )
        )
        .order_by(Workspace.name)
    )

    result = await db.execute(query)
    workspaces = []
    for row in result:
        ws = row[0]
        ws.total_members = row[1]
        ws.role = row[2]
        workspaces.append(ws)

    return workspaces


@router.post("/workspaces/", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    body: WorkspaceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new workspace and add the creator as admin."""
    # Check if workspace creation is disabled
    disable_workspace_creation = os.environ.get("DISABLE_WORKSPACE_CREATION", "0")
    if disable_workspace_creation == "1":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Workspace creation is not allowed",
        )

    # Validations
    if len(body.name) > 80 or len(body.slug) > 48:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The maximum length for name is 80 and for slug is 48",
        )

    validate_workspace_name(body.name)
    validate_workspace_slug(body.slug)

    # Check uniqueness
    existing_ws = await db.execute(select(Workspace).where(Workspace.slug == body.slug))
    if existing_ws.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"slug": "The workspace with the slug already exists"},
        )

    # Create workspace
    new_workspace = Workspace(
        id=uuid.uuid4(),
        name=body.name,
        slug=body.slug,
        logo=body.logo,
        organization_size=body.organization_size,
        timezone=body.timezone,
        background_color=body.background_color,
        owner_id=current_user.id,
        created_by_id=current_user.id,
        updated_by_id=current_user.id,
    )
    db.add(new_workspace)

    # Create workspace member link with admin role (20)
    member_link = WorkspaceMember(
        id=uuid.uuid4(),
        workspace_id=new_workspace.id,
        member_id=current_user.id,
        role=20,  # OWNER / ADMIN
        company_role="",
        is_active=True,
        created_by_id=current_user.id,
        updated_by_id=current_user.id,
    )
    db.add(member_link)

    await db.commit()
    await db.refresh(new_workspace)

    # Run celery background task
    workspace_seed.delay(str(new_workspace.id))

    # Populate annotated fields
    new_workspace.total_members = 1
    new_workspace.role = 20

    return new_workspace


@router.get("/workspaces/{slug}/", response_model=WorkspaceResponse)
async def get_workspace(
    slug: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve workspace by slug if current user is an active member."""
    # Authenticate membership
    member_check = await db.execute(
        select(WorkspaceMember)
        .join(Workspace)
        .where(
            and_(
                Workspace.slug == slug,
                WorkspaceMember.member_id == current_user.id,
                WorkspaceMember.is_active == True,
            )
        )
    )
    if not member_check.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )

    member_count_sub = (
        select(func.count(WorkspaceMember.id))
        .join(User, WorkspaceMember.member_id == User.id)
        .where(
            and_(
                WorkspaceMember.workspace_id == Workspace.id,
                WorkspaceMember.is_active == True,
                User.is_bot == False,
            )
        )
        .scalar_subquery()
    )

    role_sub = (
        select(WorkspaceMember.role)
        .where(
            and_(
                WorkspaceMember.workspace_id == Workspace.id,
                WorkspaceMember.member_id == current_user.id,
                WorkspaceMember.is_active == True,
            )
        )
        .scalar_subquery()
    )

    query = select(
        Workspace,
        member_count_sub.label("total_members"),
        role_sub.label("role"),
    ).where(Workspace.slug == slug)

    result = await db.execute(query)
    row = result.first()
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )

    ws = row[0]
    ws.total_members = row[1]
    ws.role = row[2]

    return ws


@router.patch("/workspaces/{slug}/", response_model=WorkspaceResponse)
async def update_workspace(
    slug: str,
    body: WorkspaceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update workspace attributes (Admins/Owners only)."""
    # Verify current user is Admin in workspace
    admin_check = await db.execute(
        select(WorkspaceMember)
        .join(Workspace)
        .where(
            and_(
                Workspace.slug == slug,
                WorkspaceMember.member_id == current_user.id,
                WorkspaceMember.is_active == True,
                WorkspaceMember.role == 20,  # ADMIN
            )
        )
    )
    if not admin_check.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to update this workspace",
        )

    workspace_query = await db.execute(select(Workspace).where(Workspace.slug == slug))
    workspace = workspace_query.scalar_one_or_none()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )

    # Validations
    if body.name is not None:
        if len(body.name) > 80:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The maximum length for name is 80",
            )
        validate_workspace_name(body.name)
        workspace.name = body.name

    if body.slug is not None:
        if len(body.slug) > 48:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The maximum length for slug is 48",
            )
        validate_workspace_slug(body.slug)
        if body.slug != workspace.slug:
            # Check unique slug
            existing = await db.execute(select(Workspace).where(Workspace.slug == body.slug))
            if existing.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={"slug": "The workspace with the slug already exists"},
                )
            workspace.slug = body.slug

    if body.logo is not None:
        workspace.logo = body.logo
    if body.organization_size is not None:
        workspace.organization_size = body.organization_size
    if body.timezone is not None:
        workspace.timezone = body.timezone
    if body.background_color is not None:
        workspace.background_color = body.background_color

    workspace.updated_at = datetime.utcnow()
    workspace.updated_by_id = current_user.id

    await db.commit()
    await db.refresh(workspace)

    # Query total members & role
    member_count = await db.execute(
        select(func.count(WorkspaceMember.id))
        .join(User, WorkspaceMember.member_id == User.id)
        .where(
            and_(
                WorkspaceMember.workspace_id == workspace.id,
                WorkspaceMember.is_active == True,
                User.is_bot == False,
            )
        )
    )
    workspace.total_members = member_count.scalar_one()
    workspace.role = 20

    return workspace


@router.delete("/workspaces/{slug}/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workspace(
    slug: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete workspace (Admins/Owners only)."""
    # Verify current user is Admin in workspace
    admin_check = await db.execute(
        select(WorkspaceMember)
        .join(Workspace)
        .where(
            and_(
                Workspace.slug == slug,
                WorkspaceMember.member_id == current_user.id,
                WorkspaceMember.is_active == True,
                WorkspaceMember.role == 20,  # ADMIN
            )
        )
    )
    if not admin_check.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this workspace",
        )

    workspace_query = await db.execute(select(Workspace).where(Workspace.slug == slug))
    workspace = workspace_query.scalar_one_or_none()
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )

    # Remove the last workspace ID reference from user profiles
    await db.execute(
        update(Profile)
        .where(Profile.last_workspace_id == workspace.id)
        .values(last_workspace_id=None)
    )

    await db.delete(workspace)
    await db.commit()

    return None


@router.get("/workspaces/{slug}/members/", response_model=List[WorkspaceMemberResponse])
async def list_workspace_members(
    slug: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List members belonging to workspace."""
    # Verify request user belongs to workspace
    member_check = await db.execute(
        select(WorkspaceMember)
        .join(Workspace)
        .where(
            and_(
                Workspace.slug == slug,
                WorkspaceMember.member_id == current_user.id,
                WorkspaceMember.is_active == True,
            )
        )
    )
    if not member_check.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found",
        )

    # Fetch all active members
    query = (
        select(WorkspaceMember)
        .join(Workspace)
        .where(
            and_(
                Workspace.slug == slug,
                WorkspaceMember.is_active == True,
            )
        )
        .options(selectinload(WorkspaceMember.member))
    )

    result = await db.execute(query)
    members = result.scalars().all()

    # Convert to schema response utilizing custom ORM parsing
    return [WorkspaceMemberResponse.from_orm_custom(m) for m in members]
