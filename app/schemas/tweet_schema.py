from typing import List, Optional

from pydantic import BaseModel, Field


class TweetCreateRequest(BaseModel):
    tweet_data: str = Field(..., min_length=1, max_length=200)
    tweet_media_ids: Optional[List[int]] = None


class TweetCreateResponse(BaseModel):
    result: str
    tweet_id: int


class TweetDeleteResponse(BaseModel):
    result: str


class LikeResponse(BaseModel):
    result: str


class LikeSchema(BaseModel):
    user_id: int
    name: str


class AuthorSchema(BaseModel):
    id: int
    name: str


class TweetSchema(BaseModel):
    id: int
    content: str
    attachments: List[str]
    author: AuthorSchema
    likes: List[LikeSchema]


class TweetListResponse(BaseModel):
    result: str
    tweets: List[TweetSchema]


class ErrorResponse(BaseModel):
    result: str
    error_type: str
    error_message: str
