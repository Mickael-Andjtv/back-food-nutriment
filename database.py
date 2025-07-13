from  sqlmodel import  Session, create_engine, select, SQLModel
from typing import  Annotated

connect_args = {"check_same_thread": False}
engine = create_engine("postgresql://postgres:Mika@localhost:5432/scanFood", connect_args=connect_args)

def create_table():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

