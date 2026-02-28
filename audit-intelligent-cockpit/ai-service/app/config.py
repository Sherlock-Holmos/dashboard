from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True)

    database_url: str = "sqlite:///./dashboard.db"
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 120
    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # ETL 配置
    etl_log_level: str = "INFO"
    etl_max_history: int = 200
    etl_default_chunk_size: int = 5000
    etl_scheduler_tick_seconds: int = 30
    etl_data_dir: str = "data/etl"
    etl_quality_threshold: float = 60.0  # 质量分数低于此值触发告警

    def origins_list(self) -> list[str]:
        return [item.strip() for item in self.allowed_origins.split(",") if item.strip()]


settings = Settings()
