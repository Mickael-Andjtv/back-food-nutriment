from fastapi import  FastAPI, Depends, HTTPException, Query
from typing import  Annotated, AsyncGenerator
from database import  get_session,Session, create_table
from contextlib import  asynccontextmanager


SessionDep = Annotated[Session, Depends(get_session)]

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield

app = FastAPI(lifespan=lifespan)
