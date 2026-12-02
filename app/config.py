from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    FIREBASE_CREDENTIALS_PATH: str = "firebase-key.json"

    class Config:
        env_file = ".env"


settings = Settings()
