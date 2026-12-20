from dataclasses import dataclass
from os import getenv


@dataclass(frozen=True)
class Settings:
    database_url: str = getenv("DATABASE_URL", "postgresql+psycopg://lab:lab@127.0.0.1:5432/lab")
    secret_key: str = getenv("SECRET_KEY", "local-lab-change-this-key-before-sharing")
    app_env: str = getenv("APP_ENV", "development")
    host: str = getenv("HOST", "127.0.0.1")
    port: int = int(getenv("PORT", "8000"))
    hash_scheme: str = getenv("HASH_SCHEME", "argon2id")
    argon2_time_cost: int = int(getenv("ARGON2_TIME_COST", "3"))
    argon2_memory_cost: int = int(getenv("ARGON2_MEMORY_COST", "65536"))
    argon2_parallelism: int = int(getenv("ARGON2_PARALLELISM", "2"))
    demo_enabled: bool = getenv("DEMO_ENABLED", "true").lower() == "true"
    demo_password: str = getenv("DEMO_PASSWORD", "DemoAccess!42")


settings = Settings()
