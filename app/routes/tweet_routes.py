from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, insert, or_, select, update

from app.core.dependencies import get_current_user, get_db
from app.models.follow_model import Follow
from app.models.like_model import Like
from app.models.media_model import Media
from app.models.tweet_model import Tweet
from app.models.user_model import User
from app.schemas.tweet_schema import (
    AuthorSchema,
    ErrorResponse,
    LikeResponse,
    LikeSchema,
    TweetCreateRequest,
    TweetCreateResponse,
    TweetDeleteResponse,
    TweetListResponse,
    TweetSchema,
)

router = APIRouter()


@router.post("/api/tweets", response_model=TweetCreateResponse)
async def create_new_tweet(
    request: TweetCreateRequest,
    current_user=Depends(get_current_user),
    db=Depends(get_db),
):
    new_tweet = (
        insert(Tweet)
        .values(user_id=current_user.id, tweet_data=request.tweet_data)
        .returning(Tweet.id)
    )
    result = await db.execute(new_tweet)
    tweet_id = result.scalar_one()

    if request.tweet_media_ids:
        await db.execute(
            update(Media)
            .where(Media.id.in_(request.tweet_media_ids))
            .values(tweet_id=tweet_id)
        )

    await db.commit()

    return TweetCreateResponse(result="true", tweet_id=tweet_id)


@router.delete("/api/tweets/{id}", response_model=TweetDeleteResponse)
async def delete_tweet(
    id: int, db=Depends(get_db), current_user=Depends(get_current_user)
):
    result = await db.execute(select(Tweet).where(Tweet.id == id))
    tweet = result.scalar_one_or_none()

    if not tweet:
        raise HTTPException(status_code=404, detail="Tweet not found")

    if tweet.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can delete only own tweets")

    # await db.execute(delete(Like).where(Like.tweet_id == id))
    await db.execute(delete(Tweet).where(Tweet.id == id))
    await db.commit()

    return TweetDeleteResponse(result="true")


@router.post("/api/tweets/{id}/likes", response_model=LikeResponse)
async def like_tweet(
    id: int, db=Depends(get_db), current_user=Depends(get_current_user)
):
    tweet_query = await db.execute(select(Tweet).where(Tweet.id == id))
    tweet = tweet_query.scalar_one_or_none()
    if not tweet:
        raise HTTPException(status_code=404, detail="Tweet not found")

    like_query = await db.execute(
        select(Like).where(Like.user_id == current_user.id, Like.tweet_id == id)
    )
    like = like_query.scalar_one_or_none()
    if like:
        raise HTTPException(status_code=400, detail="You already liked this tweet")

    new_like = Like(user_id=current_user.id, tweet_id=id)
    db.add(new_like)
    await db.commit()

    return LikeResponse(result="true")


@router.delete("/api/tweets/{id}/likes", response_model=LikeResponse)
async def unlike_tweet(
    id: int, db=Depends(get_db), current_user=Depends(get_current_user)
):
    tweet_query = await db.execute(select(Tweet).where(Tweet.id == id))
    tweet = tweet_query.scalar_one_or_none()
    if not tweet:
        raise HTTPException(status_code=404, detail="Tweet not found")

    result = await db.execute(
        delete(Like).where(Like.user_id == current_user.id, Like.tweet_id == id)
    )
    if result.rowcount == 0:
        raise HTTPException(status_code=400, detail="You haven't liked this tweet")
    await db.commit()

    return LikeResponse(result="true")


@router.get(
    "/api/tweets",
    response_model=TweetListResponse,
    responses={400: {"model": ErrorResponse}},
)
async def get_tweets(current_user=Depends(get_current_user), db=Depends(get_db)):
    try:
        followed_users = select(Follow.followee_id).where(
            Follow.follower_id == current_user.id
        )

        tweets_query = (
            select(Tweet)
            .where(
                or_(Tweet.user_id == current_user.id, Tweet.user_id.in_(followed_users))
            )
            .order_by(Tweet.id.desc())
        )

        result = await db.execute(tweets_query)
        tweets = result.scalars().all()

        response_data = []
        for tweet in tweets:
            media_query = select(Media.filename).where(Media.tweet_id == tweet.id)
            media_result = await db.execute(media_query)
            attachments = [row[0] for row in media_result.all()]

            author_query = select(User).where(User.id == tweet.user_id)
            author_result = await db.execute(author_query)
            author = author_result.scalar_one()

            likes_query = (
                select(Like.user_id, User.name)
                .join(User, Like.user_id == User.id)
                .where(Like.tweet_id == tweet.id)
            )
            likes_result = await db.execute(likes_query)
            likes = [
                LikeSchema(user_id=row.user_id, name=row.name) for row in likes_result
            ]

            response_data.append(
                TweetSchema(
                    id=tweet.id,
                    content=tweet.tweet_data,
                    attachments=attachments,
                    author=AuthorSchema(id=author.id, name=author.name),
                    likes=likes,
                )
            )

        return TweetListResponse(result="true", tweets=response_data)

    except Exception as e:
        return ErrorResponse(
            result="false", error_type=type(e).__name__, error_message=str(e)
        )
