"""配置文件模板 — 复制为 config.py 并填入你的 API Key"""
# ===== DeepSeek API 配置 =====
DEEPSEEK_API_KEY = "sk-your-deepseek-api-key-here"
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEEPSEEK_MODEL = "deepseek-chat"

# ===== 企业微信推送配置（二选一）=====
WECHAT_WEBHOOK_URL = ""
WECHAT_BOT_ID = ""
WECHAT_BOT_SECRET = ""

# ===== 运行配置 =====
DRY_RUN = False
MAX_AGENT_OUTPUT_LENGTH = 3000
WECHAT_MSG_MAX_LENGTH = 4096
MEMORY_FILE = "memory/opportunities.json"
