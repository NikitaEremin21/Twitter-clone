from pydantic import BaseModel


class MediaAddResponse(BaseModel):
    result: str
    media_id: int
