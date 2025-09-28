import io

import pytest
from fastapi import status
from PIL import Image
from sqlalchemy import select

from app.models.media_model import Media


class TestModelRoutes:

    @pytest.mark.asyncio
    async def test_upload_valid_jpeg(self, test_client, test_session):
        img_bytes = io.BytesIO()
        image = Image.new("RGB", (100, 100), color="blue")
        image.save(img_bytes, format="JPEG")
        img_bytes.seek(0)

        response = await test_client.post(
            "/api/medias", files={"file": ("test.jpg", img_bytes, "image/jpeg")}
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["result"] == "true"
        assert "media_id" in data

        media = select(Media).where(Media.id == data["media_id"])
        result = await test_session.execute(media)
        media = result.scalar_one_or_none()

        assert media is not None
        assert media.filename == "test.jpg"

    @pytest.mark.asyncio
    async def test_upload_non_image(self, test_client):
        file = io.BytesIO(b"not an image")

        response = await test_client.post(
            "/api/medias", files={"file": ("text.txt", file, "text/plain")}
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["detail"] == "The file is not an image"

    @pytest.mark.asyncio
    async def test_upload_png(self, test_client, test_session):
        img_bytes = io.BytesIO()
        image = Image.new("RGB", (100, 100), color="blue")
        image.save(img_bytes, format="PNG")
        img_bytes.seek(0)

        response = await test_client.post(
            "/api/medias", files={"file": ("test.png", img_bytes, "image/png")}
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["detail"] == "You can only upload JPEG images"
