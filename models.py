from sqlmodel import  Field, Session, SQLModel, create_engine, select, Relationship
from  datetime import  datetime
from  typing import  Literal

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


class ScanBase(SQLModel):
    type: Literal["code", "image"] = Field(default="image")

class ScanBD(ScanBase, table=True):
    id: int | None = Field(primary_key=True, default=None)
    date: datetime = Field(default=datetime.now())
    nutrition: list[str] = []

    user_id: int | None  = Field(default=None, foreign_key="user.id")
    user: UserDB | None = Relationship(back_populates='scan')

class ScanBack(ScanBase):
    id: int
    nutrition: list[str] = []

class ScanCreate(ScanBase):
    pass

