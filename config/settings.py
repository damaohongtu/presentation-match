"""应用配置管理"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    # DeepSeek API配置
    deepseek_api_key: str = Field(..., description="DeepSeek API密钥")
    deepseek_api_base: str = Field(
        default="https://api.deepseek.com/v1",
        description="DeepSeek API基础URL"
    )
    deepseek_model: str = Field(
        default="deepseek-chat",
        description="DeepSeek模型名称"
    )
    
    # 匹配配置
    match_confidence_threshold: float = Field(
        default=0.6,
        description="匹配置信度阈值"
    )
    max_tokens: int = Field(
        default=4096,
        description="最大token数"
    )
    
    # 日志配置
    log_level: str = Field(
        default="INFO",
        description="日志级别"
    )
    log_file: Optional[str] = Field(
        default="logs/app.log",
        description="日志文件路径"
    )
    
    # 数据存储配置
    database_path: str = Field(
        default="data/mappings/mappings.db",
        description="数据库文件路径"
    )
    
    # 文档存储路径
    documents_dir: str = Field(
        default="data/documents",
        description="文档存储目录"
    )
    transcripts_dir: str = Field(
        default="data/transcripts",
        description="录音文本存储目录"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# 全局配置实例
settings = Settings()

