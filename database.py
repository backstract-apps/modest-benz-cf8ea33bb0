

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-c9b8a1b5e2974b58a74bc5efaeb638ef-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA4NDIyODIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhMjc4LWI1MDEtN2FiNi05Nzc0LTE0MDJkOTcxMTA2YSJdfSwicnciOnsibnMiOlsiMDE5ZWEyNzgtYjUwMS03YWI2LTk3NzQtMTQwMmQ5NzExMDZhIl19fSwicmlkIjoiYWZhYjJkMTYtYzFlNC00ZDM3LTkzZmMtNmU5ZWFmM2I5OTE3In0.2UxwkT6aGmLbxY-PNF_xCF-_2Az8avKnHYCvOuqFSWrMYMLqIRmueV-7mj4m1wmkPsIpQMxHNiUCEk08YCqWCg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

