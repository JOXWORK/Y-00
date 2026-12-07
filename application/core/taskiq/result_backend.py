from taskiq_redis import RedisAsyncResultBackend

from core.config import settings

result_backend = RedisAsyncResultBackend(
<<<<<<< HEAD
=======
    **settings.redis.get_auth_credentials(),
>>>>>>> external/main
    redis_url=settings.redis.taskiq.url,
    result_ex_time=settings.taskiq.result_backend.result_ex_time,
)
