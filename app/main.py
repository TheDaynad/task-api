from contextlib import asynccontextmanager
from redis.exceptions import RedisError

from fastapi import FastAPI

from app.api.tasks import task_router
from app.api.users import user_router
from app.core.redis import create_redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_client = create_redis_client()
    app.state.redis = redis_client

    try:
        try:
            await redis_client.ping()
            print("Redis connected successfully")
        except RedisError as e:
            print(f"redis is unavailable: {e}")

        yield

    finally:
        await redis_client.aclose()
        print("Redis connection closed")


app = FastAPI(lifespan=lifespan)


app.include_router(user_router)
app.include_router(task_router)