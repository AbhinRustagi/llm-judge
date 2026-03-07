from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openrouter_api_key: str = ""

    environment: str = "development"
    log_level: str = "INFO"
    global_threshold: float = 85.0
    allowed_origins: str = "http://localhost:3000"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
