"""企业微信消息推送模块

支持两种模式（二选一即可）：
  A. Webhook 模式（推荐，最简单）—— 加一个群机器人，拿到 Webhook URL
  B. Bot SDK WebSocket 模式 —— 用 Bot ID + Secret，但需要 chat_id
"""

import requests
import time
import json
from config import WECHAT_MSG_MAX_LENGTH


# ==================== Mode A: Webhook 机器人（推荐） ====================

class WeChatWebhook:
    """企业微信群机器人 Webhook 推送
    使用方式：群设置 → 群机器人 → 添加 → 复制 Webhook URL
    """

    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url

    def _split_message(self, text: str) -> list[str]:
        """长消息分段，按行切分"""
        if len(text.encode("utf-8")) <= WECHAT_MSG_MAX_LENGTH:
            return [text]
        segments = []
        lines = text.split("\n")
        current = []
        for line in lines:
            test = "\n".join(current + [line])
            if len(test.encode("utf-8")) > WECHAT_MSG_MAX_LENGTH:
                if current:
                    segments.append("\n".join(current))
                    current = [line]
                else:
                    segments.append(line[:WECHAT_MSG_MAX_LENGTH])
            else:
                current.append(line)
        if current:
            segments.append("\n".join(current))
        return segments

    def send_markdown(self, content: str) -> dict:
        """发送 Markdown 消息"""
        segments = self._split_message(content)
        last = {}
        for seg in segments:
            payload = {"msgtype": "markdown", "markdown": {"content": seg}}
            resp = requests.post(self.webhook_url, json=payload, timeout=10)
            resp.raise_for_status()
            last = resp.json()
        if len(segments) > 1:
            return {"errcode": 0, "errmsg": f"ok (分{len(segments)}段发送)"}
        return last

    def send_text(self, text: str) -> dict:
        """发送纯文本消息"""
        payload = {"msgtype": "text", "text": {"content": text}}
        resp = requests.post(self.webhook_url, json=payload, timeout=10)
        resp.raise_for_status()
        return resp.json()


# ==================== Mode B: Bot SDK WebSocket 模式 ====================

class WeChatBotSDK:
    """企业微信智能机器人（长连接模式）
    需要 Bot ID + Secret，且需要 chat_id（群ID）
    协议: WebSocket 连接到 wss://openws.work.weixin.qq.com/
    """

    def __init__(self, bot_id: str, bot_secret: str):
        self.bot_id = bot_id
        self.bot_secret = bot_secret
        self.chat_id = None  # 需要先获取

    # WebSocket 模式较为复杂，需要持久连接 + 先获取 chat_id
    # 最小版本暂不实现，推荐使用 Mode A（Webhook）
    # 如需 WebSocket 版本，后续可以补上

    @classmethod
    def from_config(cls):
        from config import WECHAT_BOT_ID, WECHAT_BOT_SECRET
        return cls(WECHAT_BOT_ID, WECHAT_BOT_SECRET)


# ==================== 统一推送接口 ====================

def push_briefing(markdown_content: str, webhook_url: str = None) -> dict:
    """推送到企业微信群

    参数:
        markdown_content: 简报内容 (markdown格式)
        webhook_url: 群机器人 Webhook URL（推荐）
                     例如: https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx
    """
    if not webhook_url:
        return {
            "errcode": -1,
            "errmsg": "请提供 Webhook URL。\n"
                      "在微信群 → 群机器人 → 添加 → 复制 Webhook 地址"
        }

    bot = WeChatWebhook(webhook_url)
    return bot.send_markdown(markdown_content)


if __name__ == "__main__":
    # 测试：替换成你的 Webhook URL 再运行
    TEST_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=这里换成你的key"
    test_msg = "# 📋 测试消息\n\n如果收到，说明配置成功！"
    result = push_briefing(test_msg, TEST_URL)
    print("发送结果:", json.dumps(result, ensure_ascii=False, indent=2))
