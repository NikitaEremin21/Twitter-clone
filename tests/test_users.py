import pytest
from fastapi import status
from sqlalchemy import select

from app.models.follow_model import Follow


class TestUserRoutes:
    @pytest.mark.asyncio
    async def test_get_my_profile(self, test_client, test_users):
        response = await test_client.get(
            "/api/users/me", headers={"api-key": test_users.current.api_key}
        )

        assert response.status_code == status.HTTP_200_OK

        data = response.json()
        assert data["result"] == "true"
        assert data["user"]["id"] == test_users.current.id
        assert data["user"]["name"] == test_users.current.name
        assert isinstance(data["user"]["followers"], list)
        assert isinstance(data["user"]["following"], list)

    @pytest.mark.asyncio
    async def test_get_user_profile(self, test_client, test_session, test_users):

        follow_1 = Follow(
            follower_id=test_users.current.id, followee_id=test_users.user_2.id
        )
        follow_2 = Follow(
            follower_id=test_users.user_2.id, followee_id=test_users.current.id
        )
        test_session.add_all([follow_1, follow_2])
        await test_session.commit()

        response = await test_client.get(f"/api/users/{test_users.current.id}")

        assert response.status_code == status.HTTP_200_OK

        data = response.json()
        assert data["result"] == "true"
        assert data["user"]["name"] == test_users.current.name
        assert data["user"]["followers"][0]["name"] == test_users.user_2.name
        assert data["user"]["following"][0]["name"] == test_users.user_2.name

    @pytest.mark.asyncio
    async def test_get_user_profile_not_found(self, test_client, test_users):
        response = await test_client.get("/api/users/1000")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "User not found"

    @pytest.mark.asyncio
    async def test_follow_user(self, test_client, test_session, test_users):
        response = await test_client.post(
            f"/api/users/{test_users.user_2.id}/follow",
            headers={"api-key": test_users.current.api_key},
        )

        assert response.status_code == status.HTTP_200_OK

        data = response.json()
        assert data["result"] == "true"

        follow = await test_session.execute(
            select(Follow).where(
                Follow.follower_id == test_users.current.id,
                Follow.followee_id == test_users.user_2.id,
            )
        )
        assert follow.scalar_one_or_none() is not None

    @pytest.mark.asyncio
    async def test_follow_user_self(self, test_client, test_users):
        response = await test_client.post(
            f"/api/users/{test_users.current.id}/follow",
            headers={"api-key": test_users.current.api_key},
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert response.json()["detail"] == "You cannot follow yourself"

    @pytest.mark.asyncio
    async def test_follow_user_not_found(self, test_client, test_users):
        response = await test_client.post(
            "/api/users/1000/follow", headers={"api-key": test_users.current.api_key}
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json()["detail"] == "User not found"

    @pytest.mark.asyncio
    async def test_follow_user_already_following(
        self, test_client, test_session, test_users
    ):
        follow = Follow(
            follower_id=test_users.current.id, followee_id=test_users.user_2.id
        )
        test_session.add(follow)
        await test_session.commit()

        response = await test_client.post(
            f"/api/users/{test_users.user_2.id}/follow",
            headers={"api-key": test_users.current.api_key},
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["detail"] == "Already following"

    @pytest.mark.asyncio
    async def test_unfollow_user(self, test_client, test_session, test_users):
        follow = Follow(
            follower_id=test_users.current.id, followee_id=test_users.user_2.id
        )
        test_session.add(follow)
        await test_session.commit()

        response = await test_client.delete(
            f"/api/users/{test_users.user_2.id}/follow",
            headers={"api-key": test_users.current.api_key},
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["result"] == "true"

        follow_check = await test_session.execute(
            select(Follow).where(
                Follow.follower_id == test_users.current.id,
                Follow.followee_id == test_users.user_2.id,
            )
        )

        assert follow_check.scalar_one_or_none() is None

    @pytest.mark.asyncio
    async def test_unfollow_user_self(self, test_client, test_users):
        response = await test_client.delete(
            f"/api/users/{test_users.current.id}/follow",
            headers={"api-key": test_users.current.api_key},
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["detail"] == "You cannot unfollow yourself"

    @pytest.mark.asyncio
    async def test_unfollow_user_not_following(self, test_client, test_users):
        response = await test_client.delete(
            "/api/users/1000/follow", headers={"api-key": test_users.current.api_key}
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["detail"] == "You are not following this user"
