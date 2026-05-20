from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from src.settings import settings as db

URL = f"postgresql+asyncpg://{db.DB_USER}:{db.DB_PASSWORD}@{db.DB_HOST}/{db.DB_NAME}"
SYNC_URL = URL.replace("asyncpg", "psycopg2")

engine = create_async_engine(url=URL)
AsyncSessionLocal = async_sessionmaker(bind=engine)