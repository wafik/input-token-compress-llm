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


settings = Settings()
