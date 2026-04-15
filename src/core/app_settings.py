from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Union, Optional

# TODO:
#   - Remove example comments.
#   - Add your environment variables in .env file and just add your thier keys here
#   - Ensure all keys here have values/exist in your .env file.
class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    
    DB_NAME:str # database name ex. {proj_db}
    SYNC_DB_URL:str # postgresql+psycopg://user:password@host:5432/database
    ASYNC_DB_URL:str # postgresql+asyncpg://user:password@host:5432/database
    DB_ENCRYPTION_SECRET:Optional[str] 

    REDIS_URL:str # redis://host:6379/0
    REDIS_HOST:str # localhost
    REDIS_PORT:int # 6379
    REDIS_DB:Union[int, str] # 0 or "0"

    PROJECT:str
    API_VERSION_STR:str
    ENV:str # production / development / testing

    JWT_SIGNING_ALGORITHM:str # signing algorithm to be used ex. HS256
    JWT_SECRET_KEY:str # secret key for encryption/signing data.
    TOKEN_EXPIRY_MINUTES:int # minutes count before access token expires.
    REFRESH_TOKEN_EXPIRY_DAYS:int # days count before refresh token expires.
    
    RATE_LIMIT_LOCKOUT_MINUTES:int # minutes for account lock window

APP_SETTINGS:AppSettings = AppSettings()

if __name__ == "__main__":
    print(APP_SETTINGS.PROJECT)