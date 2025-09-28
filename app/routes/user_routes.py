from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from app.core.dependencies import get_current_user, get_db
from app.models.follow_model import Follow
from app.models.user_model import User
from app.schemas.user_schema import (
    FollowerResponse,
    FollowResponse,
    UserProfile,
    UserProfileResponse,
)

router = APIRouter()


@router.get("/api/users/me", response_model=UserProfileResponse)
async def get_my_profile(current_user=Depends(get_current_user), db=Depends(get_db)):
    followers_result = await db.execute(
        select(User.id, User.name)
        .join(Follow, Follow.follower_id == User.id)
        .where(Follow.followee_id == current_user.id)
    )
    followers = [
        FollowerResponse(id=row.id, name=row.name) for row in followers_result.all()
    ]

    following_result = await db.execute(
        select(User.id, User.name)
        .join(Follow, Follow.followee_id == User.id)
        .where(Follow.follower_id == current_user.id)
    )
    following = [
        FollowerResponse(id=row.id, name=row.name) for row in following_result.all()
    ]

    return UserProfileResponse(
        result="true",
        user=UserProfile(
            id=current_user.id,
            name=current_user.name,
            followers=followers,
            following=following,
        ),
    )


@router.get("/api/users/{id}", response_model=UserProfileResponse)
async def get_user_profile(id: int, db=Depends(get_db)):
    result = await db.execute(select(User).where(User.id == id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    followers_result = await db.execute(
        select(User.id, User.name)
        .join(Follow, Follow.follower_id == User.id)
        .where(Follow.followee_id == id)
    )
    followers = [
        FollowerResponse(id=row.id, name=row.name) for row in followers_result.all()
    ]

    following_result = await db.execute(
        select(User.id, User.name)
        .join(Follow, Follow.followee_id == User.id)
        .where(Follow.follower_id == id)
    )
    following = [
        FollowerResponse(id=row.id, name=row.name) for row in following_result.all()
    ]

    return UserProfileResponse(
        result="true",
        user=UserProfile(
            id=user.id, name=user.name, followers=followers, following=following
        ),
    )


@router.post("/api/users/{id}/follow", response_model=FollowResponse)
async def follow_user(
    id: int, db=Depends(get_db), current_user=Depends(get_current_user)
):
    if id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot follow yourself")

    target_user = await db.execute(select(User).where(User.id == id))
    if not target_user.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="User not found")

    follow_check = await db.execute(
        select(Follow).where(
            Follow.follower_id == current_user.id, Follow.followee_id == id
        )
    )
    if follow_check.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Already following")

    new_follow = Follow(follower_id=current_user.id, followee_id=id)
    db.add(new_follow)
    await db.commit()

    return FollowResponse(result="true")


@router.delete("/api/users/{id}/follow", response_model=FollowResponse)
async def unfollow_user(
    id: int, db=Depends(get_db), current_user=Depends(get_current_user)
):
    if id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot unfollow yourself")

    follow_query = await db.execute(
        select(Follow).where(
            Follow.follower_id == current_user.id, Follow.followee_id == id
        )
    )
    follow = follow_query.scalar_one_or_none()
    if not follow:
        raise HTTPException(status_code=400, detail="You are not following this user")

    await db.delete(follow)
    await db.commit()

    return FollowResponse(result="true")
