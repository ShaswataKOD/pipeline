from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    GOOGLE_API_KEY : str 
    PITCH_API_KEY : str 
    BASE_URL : str
    
    
    model_config = SettingsConfigDict(env_file="/home/shaswata/projects/content_agent/.env",env_file_encoding="utf-8")
    
    

settings = Settings()