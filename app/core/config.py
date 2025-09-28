import os

from dotenv import load_dotenv

env_file = ".env.prod" if os.getenv("ENV") == "prod" else ".env.dev"
load_dotenv(env_file)

POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_HOST = os.getenv("POSTGRES_HOST")
POSTGRES_PORT = os.getenv("POSTGRES_PORT")
POSTGRES_DB = os.getenv("POSTGRES_DB")

DATABASE_URL = (
    (
        f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
        f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    )
    if os.getenv("ENV") in ["prod", "dev"] and not os.getenv("TESTING") == "true"
    else "sqlite+aiosqlite:///:memory:"
)
