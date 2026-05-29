from collections.abc import AsyncGenerator
import uuid
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime
try:
    from fastapi_users.db import SQLAlchemyUserDatabase, SQLAlchemyBaseUserTableUUID
except Exception:  # pragma: no cover - optional dependency may be missing
    SQLAlchemyUserDatabase = None

    class SQLAlchemyBaseUserTableUUID:  # type: ignore
        pass

from fastapi import Depends


DATABASE_URL = "sqlite+aiosqlite:///./test.db"
class Base(DeclarativeBase):
    pass
class User(Base):
    __tablename__ = "user"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, nullable=False, unique=True, index=True)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    posts = relationship("Post", back_populates="user")
class Post(Base):
    __tablename__ = "posts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    caption = Column(Text)
    url = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    file_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="posts")

engine = create_async_engine(DATABASE_URL)
async_session = async_sessionmaker(engine, expire_on_commit=False)

async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session        


async def get_user_db():
    """Fallback dependency for fastapi-users. If `fastapi_users_db_sqlalchemy` is
    installed this should be replaced with a proper SQLAlchemyUserDatabase factory.
    """
    if SQLAlchemyUserDatabase is None:
        raise RuntimeError(
            "fastapi_users_db_sqlalchemy is not installed — install the fastapi-users SQLAlchemy integration to enable user DB support"
        )
    raise RuntimeError("get_user_db not implemented in this environment")
