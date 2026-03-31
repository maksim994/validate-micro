from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="VALIDATE_")

    request_timeout_s: float = 15.0
    max_body_bytes: int = 5 * 1024 * 1024
    max_redirects: int = 5
    user_agent: str = "validate-micro/0.1 (+https://github.com/validate-micro)"
    allow_private_hosts: bool = False


settings = Settings()
