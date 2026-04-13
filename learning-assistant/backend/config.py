from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env')
    database_url: str
    openai_api_key: str
    tavily_api_key: str
    app_env: str

settings = Settings()
print(settings.model_dump())
