"""Agent 基类 - 封装 DeepSeek API 调用"""

import os
from openai import OpenAI
from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL


class BaseAgent:
    """所有 Agent 的基类，提供 LLM 调用能力"""

    def __init__(self, name: str, system_prompt: str):
        self.name = name
        self.system_prompt = system_prompt
        self.client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL
        )

    def chat(self, user_message: str, max_tokens: int = 2000) -> str:
        """调用 DeepSeek API"""
        if os.environ.get("DRY_RUN") == "1":
            return f"[DRY RUN - {self.name}] 模拟输出\n\n用户消息：{user_message[:100]}..."

        try:
            resp = self.client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=max_tokens,
                temperature=0.7
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            return f"[{self.name} Error] DeepSeek API 调用失败: {e}"
