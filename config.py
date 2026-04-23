from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Banking Frontend"
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    static_dir: str = "static"
    templates_dir: str = "templates"
    
    # Future database settings
    database_url: str = ""
    
    class Config:
        env_file = ".env"


settings = Settings()
