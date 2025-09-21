from redis import Redis
from core import config

redis = Redis(
    host=config.REDIS_HOST,
    port=config.REDIS_PORT,
    db=config.REDIS_DB,
    decode_responses=True,
)


def main():
    print(redis.ping())
    redis.set("key", "value")
    redis.set("foo", "bar")
    redis.set("number", 42)
    print(
        [
            redis.get("key"),
            redis.get("foo"),
            redis.get("number"),
        ]
    )


if __name__ == "__main__":
    main()
