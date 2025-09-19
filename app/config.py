from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import logging
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    # Telegram Bot Token
    bot_token: str = Field(..., validation_alias='BOT_TOKEN')
    
    # MongoDB Configuration
    mongodb_uri: str = Field(default="mongodb://localhost:27017", validation_alias='MONGODB_URI')
    mongodb_database: str = Field(default="task_tracker", validation_alias='MONGODB_DATABASE')
    
    # Logging Configuration
    log_level: str = Field(default="INFO", validation_alias='LOG_LEVEL')
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Initialize settings
settings = Settings()