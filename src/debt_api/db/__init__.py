import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv()

db_pass = os.getenv("POSTGRES_PASSWORD")
if db_pass is None:
    raise ValueError("Password must not be empty")

db_port = int(os.getenv("POSTGRES_PORT", "5432"))
db_user = os.getenv("POSTGRES_USER", "postgres")
db_name = os.getenv("POSTGRES_DB", "postgres")
db_server = os.getenv("POSTGRES_SERVER", "localhost")

url = URL.create(
    "postgresql+psycopg",
    password=db_pass,
    port=db_port,
    username=db_user,
    database=db_name,
    host=db_server,
)

engine = create_engine(url)
SessionLocal = sessionmaker(engine)


def get_session():
    with SessionLocal() as session:
        yield session
