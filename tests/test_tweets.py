import pytest
from fastapi import status
from sqlalchemy import select

from app.models.follow_model import Follow
from app.models.tweet_model import Tweet


class TestTweetRoutes:

    @pytest.mark.asyncio
    async def test_create_new_tweet(self, test_client, test_session, test_users):
        response = await test_client.post(
            "/api/tweets",
            headers={"api-key": test_users.current.api_key},
            json={"tweet_data": "Hello World!"},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["result"] == "true"
        assert "tweet_id" in data

        tweet = await test_session.get(Tweet, data["tweet_id"])
        assert tweet is not None
        assert tweet.tweet_data == "Hello World!"
        assert tweet.user_id == test_users.current.id

    @pytest.mark.asyncio
    async def test_delete_tweet(self, test_client, test_session, test_users):
        tweet = Tweet(user_id=test_users.current.id, tweet_data="Tweet to delete")
        test_session.add(tweet)
        await test_session.commit()
        await test_session.refresh(tweet)

        response = await test_client.delete(
            f"/api/tweets/{tweet.id}", headers={"api-key": test_users.current.api_key}
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["result"] == "true"

        delete_tweet = (
            await test_session.execute(select(Tweet).where(Tweet.id == tweet.id))
        ).scalar_one_or_none()

        assert delete_tweet is None

    @pytest.mark.asyncio
    async def test_delete_tweet_not_found(self, test_client, test_users):
        response = await test_client.delete(
            "/api/tweets/1000", headers={"api-key": test_users.current.api_key}
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Tweet not found"

    @pytest.mark.asyncio
    async def test_delete_tweet_other_users(
        self, test_client, test_session, test_users
    ):
        tweet = Tweet(user_id=test_users.user_2.id, tweet_data="New tweet")
        test_session.add(tweet)
        await test_session.commit()
        await test_session.refresh(tweet)

        response = await test_client.delete(
            f"/api/tweets/{tweet.id}", headers={"api-key": test_users.current.api_key}
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.json()["detail"] == "You can delete only own tweets"

    @pytest.mark.asyncio
    async def test_like_and_unlike_tweet(self, test_client, test_session, test_users):
        tweet = Tweet(user_id=test_users.user_2.id, tweet_data="New tweet")
        test_session.add(tweet)
        await test_session.commit()
        await test_session.refresh(tweet)

        response = await test_client.post(
            f"/api/tweets/{tweet.id}/likes",
            headers={"api-key": test_users.current.api_key},
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["result"] == "true"

        response = await test_client.post(
            "/api/tweets/1000/likes", headers={"api-key": test_users.current.api_key}
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Tweet not found"

        response = await test_client.post(
            f"/api/tweets/{tweet.id}/likes",
            headers={"api-key": test_users.current.api_key},
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["detail"] == "You already liked this tweet"

        response = await test_client.delete(
            f"/api/tweets/{tweet.id}/likes",
            headers={"api-key": test_users.current.api_key},
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["result"] == "true"

        response = await test_client.delete(
            f"/api/tweets/{tweet.id}/likes",
            headers={"api-key": test_users.current.api_key},
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["detail"] == "You haven't liked this tweet"

        response = await test_client.delete(
            "/api/tweets/1000/likes", headers={"api-key": test_users.current.api_key}
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "Tweet not found"

    @pytest.mark.asyncio
    async def test_get_tweets(self, test_client, test_session, test_users):
        follow = Follow(
            follower_id=test_users.current.id, followee_id=test_users.user_2.id
        )
        test_session.add(follow)
        await test_session.commit()

        tweet_1 = Tweet(user_id=test_users.current.id, tweet_data="My tweet")
        tweet_2 = Tweet(user_id=test_users.user_2.id, tweet_data="Hello world!")
        test_session.add_all([tweet_1, tweet_2])
        await test_session.commit()

        response = await test_client.get(
            "/api/tweets", headers={"api-key": test_users.current.api_key}
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["result"] == "true"
        tweets = data["tweets"]
        assert any(tweet["content"] == "My tweet" for tweet in tweets)
        assert any(tweet["content"] == "Hello world!" for tweet in tweets)
