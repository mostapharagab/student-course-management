from fastapi import Query
from math import ceil


class PaginationParams:
    def __init__(
        self,
        page: int = Query(default=1, ge=1),
        size: int = Query(default=20, ge=1, le=100),
    ):
        self.page = page
        self.size = size
        self.offset = (page - 1) * size

    def meta(self, total: int) -> dict:
        return {
            "page": self.page,
            "size": self.size,
            "total": total,
            "pages": ceil(total / self.size) if total > 0 else 1,
        }
