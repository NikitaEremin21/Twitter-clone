from typing import List

from pydantic import BaseModel


class FollowerResponse(BaseModel):
    id: int
    name: str


class UserProfile(BaseModel):
    id: int
    name: str
    followers: List[FollowerResponse]
    following: List[FollowerResponse]


class UserProfileResponse(BaseModel):

    result: str
    user: UserProfile


class FollowResponse(BaseModel):
    result: str
