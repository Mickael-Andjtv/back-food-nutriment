from fastapi import  FastAPI, Depends, HTTPException, Query
from typing import  Annotated
from database import  get_session,Session, create_table
from contextlib import  asynccontextmanager
from models import UserCreate, UserBack

SessionDep = Annotated[Session, Depends(get_session)]

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table()
    yield

app = FastAPI(lifespan=lifespan)

@app.post('/user/', response_model=UserBack)
def create_user(user: UserCreate, session: SessionDep) :
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
