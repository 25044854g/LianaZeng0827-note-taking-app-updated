import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# OpenAI API configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# API configurations
AI_CONFIG = {
    'model': os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo'),
    'temperature': float(os.getenv('OPENAI_TEMPERATURE', '0.7')),
    'max_tokens': int(os.getenv('OPENAI_MAX_TOKENS', '1000'))
}