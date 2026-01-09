import sys
import os

# 将项目根目录添加到 python path
sys.path.append(os.getcwd())

from app.core.database import init_db
from app.config import settings
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    logger.info(f"Initializing database at {settings.DB_PATH}...")
    try:
        init_db()
        logger.info("✅ Database initialized successfully!")
    except Exception as e:
        logger.error(f"❌ Error initializing database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
