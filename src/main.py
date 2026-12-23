import psycopg
import redis
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    postgres_host: str = "127.0.0.1"
    postgres_port: int = 15432
    postgres_db: str = "vin_agent"
    postgres_user: str = "vin_agent"
    postgres_password: str = ""
    redis_url: str = "redis://127.0.0.1:16379/0"


settings = Settings()
app = FastAPI()


def _error_detail(exc: Exception) -> str:
    message = " ".join(str(exc).split())
    if len(message) > 200:
        message = f"{message[:200]}..."
    return f"{type(exc).__name__}: {message}" if message else type(exc).__name__


def _check_postgres() -> tuple[dict[str, str], dict[str, str]]:
    database: dict[str, str] = {"status": "ok"}
    pgvector: dict[str, str] = {"status": "ok"}

    try:
        with psycopg.connect(
            host=settings.postgres_host,
            port=settings.postgres_port,
            dbname=settings.postgres_db,
            user=settings.postgres_user,
            password=settings.postgres_password,
            connect_timeout=3,
        ) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()

                try:
                    cur.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
                    row = cur.fetchone()
                except Exception as exc:
                    pgvector = {"status": "error", "detail": _error_detail(exc)}
                else:
                    if row is None:
                        pgvector = {
                            "status": "error",
                            "detail": "pgvector extension is not installed",
                        }
                    else:
                        pgvector["version"] = str(row[0])
    except Exception as exc:
        database = {"status": "error", "detail": _error_detail(exc)}
        pgvector = {"status": "error", "detail": "database unavailable"}

    return database, pgvector


def _check_redis() -> dict[str, str]:
    try:
        with redis.Redis.from_url(
            settings.redis_url,
            socket_connect_timeout=3,
            socket_timeout=3,
            decode_responses=True,
        ) as client:
            pong = client.ping()
    except Exception as exc:
        return {"status": "error", "detail": _error_detail(exc)}

    if not pong:
        return {"status": "error", "detail": "Redis PING did not return PONG"}
    return {"status": "ok"}


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/healthy/live")
async def live():
    return {"status": "ok"}


@app.get("/health/ready")
def ready() -> JSONResponse:
    database, pgvector = _check_postgres()
    redis_check = _check_redis()
    checks = {
        "database": database,
        "pgvector": pgvector,
        "redis": redis_check,
    }
    is_ready = all(check["status"] == "ok" for check in checks.values())
    return JSONResponse(
        status_code=200 if is_ready else 503,
        content={"status": "ok" if is_ready else "error", "checks": checks},
    )
