from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LLMLINGUA_", env_file=".env")

    app_title: str = "LLMLingua Token Saver Gateway"
    model_name: str = "microsoft/llmlingua-2-xlm-roberta-large-meetingbank"
    use_llmlingua2: bool = True
    device_map: str = "cpu"
    host: str = "0.0.0.0"
    port: int = Field(default=8080, ge=1, le=65535)
    upstream_base_url: str = "http://127.0.0.1:20128/v1"
    upstream_api_key: str = ""
    default_model: str = "9router/cx/gpt-5.5"
    compression_rate: float = Field(default=0.5, gt=0, le=1)
    max_compress_chars: int = Field(default=12000, ge=0)
    request_timeout: float = Field(default=300, gt=0)


settings = Settings()
