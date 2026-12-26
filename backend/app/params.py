from typing import Annotated

from fastapi import Depends, Path, Query
from sqlalchemy.orm import Session

from .db import session

DB = Annotated[Session, Depends(session)]
BCode = Annotated[str, Path(pattern="^BDM[0-9]{3}$")]
OCode = Annotated[str, Path(pattern="^OA[0-9]{4}$")]


class Page:
    def __init__(
        self,
        limit: Annotated[int, Query(ge=1, le=100)] = 25,
        offset: Annotated[int, Query(ge=0, le=1000000)] = 0,
    ):
        self.limit, self.offset = limit, offset

    def fetch(self, db, stmt):
        return db.execute(stmt.limit(self.limit).offset(self.offset)).mappings().all()


Paging = Annotated[Page, Depends()]
