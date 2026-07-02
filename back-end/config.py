"""
配置管理模块

使用 Pydantic Settings 管理应用配置，支持从环境变量和 .env 文件读取。
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """应用配置类"""
    
    # DeepSeek API 配置
    deepseek_api_key: str
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    deepseek_model: str = "deepseek-chat"
    
    # 阿里云通义 Embedding 配置
    dashscope_api_key: str
    dashscope_embedding_model: str = "text-embedding-v1"
    
    # 服务器配置
    host: str = "0.0.0.0"
    port: int = 8000
    
    # CORS 配置
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    class Config:
        """Pydantic 配置"""
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # 忽略额外的环境变量


# 全局配置实例
settings = Settings()
