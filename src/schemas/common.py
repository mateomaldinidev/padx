from pydantic import BaseModel


class ErrorDetail(BaseModel):
    code: str
    message: str
    status: int
    details: dict | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail


class PaginationParams(BaseModel):
    page: int = 1
    per_page: int = 20


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    per_page: int
    pages: int
