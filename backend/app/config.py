from pydantic import BaseSettings


class Settings(BaseSettings):
    database_url: str
    redis_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    initial_admin_email: str | None = None
    initial_admin_password: str | None = None

    class Config:
        env_prefix = ''
        env_file = '../../.env'


settings = Settings(
    database_url=(__import__('os').environ.get('DATABASE_URL') or 'sqlite:///./dev.db'),
    redis_url=(__import__('os').environ.get('REDIS_URL') or 'redis://localhost:6379/0'),
    jwt_secret=(__import__('os').environ.get('JWT_SECRET') or 'secret'),
    jwt_algorithm=(__import__('os').environ.get('JWT_ALGORITHM') or 'HS256'),
    access_token_expire_minutes=int(__import__('os').environ.get('ACCESS_TOKEN_EXPIRE_MINUTES') or 60),
    initial_admin_email=__import__('os').environ.get('INITIAL_ADMIN_EMAIL'),
    initial_admin_password=__import__('os').environ.get('INITIAL_ADMIN_PASSWORD'),
)
