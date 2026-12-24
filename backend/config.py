from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql://airline:airlinepass@localhost:5432/airline_db"
    supabase_url: str = ""
    supabase_key: str = ""

    llm_base_url: str = "https://openrouter.ai/api/v1"
    llm_api_key: str = ""
    llm_model: str = "openai/gpt-4o-mini"
    llm_enabled: bool = True
    llm_stub: bool = True
    llm_timeout_s: float = 12.0

    inngest_dev: str = "1"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
