import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'postgresql://user:password@localhost:5432/blogdb'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Yandex Cloud Object Storage конфигурация
    YC_ACCESS_KEY_ID = os.environ.get('YC_ACCESS_KEY_ID')
    YC_SECRET_ACCESS_KEY = os.environ.get('YC_SECRET_ACCESS_KEY')
    YC_BUCKET_NAME = os.environ.get('YC_BUCKET_NAME') or 'blog-platform-bucket'
    YC_ENDPOINT_URL = 'https://storage.yandexcloud.net'