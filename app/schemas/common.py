from app.schemas.base import APIModel


class MessageResponse(APIModel):
    message: str


class ErrorResponse(APIModel):
    detail: str
