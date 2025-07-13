from  sqlmodel import  Session, create_engine, select, SQLModel
import os
from dotenv import load_dotenv
load_dotenv()

engine = create_engine(os.getenv("POSTGRES_URL"))

def create_table():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

