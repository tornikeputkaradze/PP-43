from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    app_name: str = "FastAPI Project"
    database_url: str  # default არ აქვს: .env-ში აუცილებლად უნდა ეწეროს
    db_echo: bool = False


settings = Settings()
