from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "CoProof"
    app_version: str = "1.0.0"
    debug: bool = True
    
    page_size: int = 5000
    
    ollama_base_url: str = "http://localhost:11434"
    
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    
    anthropic_api_key: Optional[str] = None
    
    zhipuai_api_key: Optional[str] = None
    
    qianfan_access_key: Optional[str] = None
    qianfan_secret_key: Optional[str] = None
    
    dashscope_api_key: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()


