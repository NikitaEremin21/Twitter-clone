import pytest
from fastapi import status


class TestDependencies:

    @pytest.mark.asyncio
    async def test_get_current_user(self, test_client, test_users):
        response = await test_client.get(
            "/api/users/me", headers={"api-key": test_users.current.api_key}
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["user"]["name"] == "test_user"

    @pytest.mark.asyncio
    async def test_get_current_user_invalid(self, test_client):
        response = await test_client.get(
            "/api/users/me", headers={"api-key": "wrong_key"}
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.json()["detail"] == "Invalid API key"

    @pytest.mark.asyncio
    async def test_get_current_user_missing(self, test_client):
        response = await test_client.get("/api/users/me")

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
