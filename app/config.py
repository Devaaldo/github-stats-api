from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    github_token: str = ""  # opsional, tanpa token limit 60 req/jam

    model_config = {"env_file": ".env"}


settings = Settings()