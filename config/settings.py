import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
WECHAT_APP_ID = os.getenv("WECHAT_APP_ID", "")
WECHAT_APP_SECRET = os.getenv("WECHAT_APP_SECRET", "")

CLAUDE_MODEL = "claude-sonnet-4-6"
ARTICLE_MIN_LENGTH = 800
ARTICLE_MAX_LENGTH = 1500

WEIBO_FETCH_INTERVAL_MINUTES = 30
DAILY_ARTICLE_COUNT = 3

PUBLISH_TIMES = ["09:00", "12:00", "18:00"]

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "news.db")
