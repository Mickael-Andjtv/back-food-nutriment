from rich.table import Column
from sqlmodel import  Field, SQLModel, Relationship,Column, JSON
from  datetime import  datetime
from  typing import  Literal
from  enum import  Enum

class UserBase(SQLModel):
    name: str
    email: str = Field(max_length=20)
    profile_image: str

class UserDB(UserBase, table=True):
    id: int | None = Field(primary_key=True, default=None)
    password: str

    scan: list['ScanBD'] = Relationship(back_populates="user")

class UserCreate(UserBase):
    password: str

class UserBack(UserBase):
    id: int

class Type(str, Enum):
    code = "code"
    image = "image"

class ScanBase(SQLModel):
    type: Type = Type.image

class ScanBD(ScanBase, table=True):
    id: int | None = Field(primary_key=True, default=None)
    date: datetime = Field(default=datetime.now())
    nutrition: list[str] = Field(sa_column=Column(JSON), default=[])

    user_id: int | None  = Field(default=None, foreign_key="userdb.id")
    user: UserDB | None = Relationship(back_populates='scan')

class ScanBack(ScanBase):
    id: int
    nutrition: list[str] = []

class ScanCreate(ScanBase):
    user_id:int

