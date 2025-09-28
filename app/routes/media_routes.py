import io
import os

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from PIL import Image
from sqlalchemy import insert

from app.core.dependencies import get_db
from app.models.media_model import Media
from app.schemas.media_schema import MediaAddResponse

router = APIRouter()


@router.post("/api/medias", response_model=MediaAddResponse)
async def upload_media(
    file: UploadFile = File(...),
    db=Depends(get_db),
):
    contents = await file.read()

    try:
        image = Image.open(io.BytesIO(contents))
    except IOError:
        raise HTTPException(status_code=400, detail="The file is not an image")

    if image.format != "JPEG":
        raise HTTPException(status_code=400, detail="You can only upload JPEG images")

    upload_dir = "media"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    filename = file.filename or "image.jpg"
    file_path = os.path.join(upload_dir, filename)
    with open(file_path, "wb") as f:
        f.write(contents)

    media = insert(Media).values(filename=file.filename).returning(Media.id)
    result = await db.execute(media)
    media_id = result.scalar_one()
    await db.commit()

    return MediaAddResponse(result="true", media_id=media_id)
