from fastapi import  FastAPI, Depends, HTTPException, Query
from typing import  Annotated

from sqlmodel import  Field, Session, SQLModel, create_engine, select

app = FastAPI()

class UserBase(SQLModel):
    name: str
    email: str = Field(max_length=20)
    profile_image: str

class UserDB(UserBase, table=True):
    id: int | None = Field(primary_key=True, default=None)
    password: str

class UserCreate(UserBase):
    password: str

class UserBack(UserBase):
    id: int


