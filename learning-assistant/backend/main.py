from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text
from database import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        print("DB connection successful")
    except Exception as e:
        print(f"DB connection failed: {e}")
    yield
    await engine.dispose()


app = FastAPI(title="Learning Assistant", version="0.1.0", lifespan=lifespan)


@app.get("/health")
async def health_check():
    return {"status": "ok"}
