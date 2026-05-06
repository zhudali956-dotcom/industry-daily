"""多渠道推送支持

支持:
  - 企业微信 (Webhook)
  - SMTP 邮件 (备选)
  - 文件保存 (本地备份)
"""

import smtplib
import os
from email.mime.text import MIMEText
from datetime import date
from push.wechat_bot import push_briefing


def save_to_file(content: str, directory: str = "archive") -> str:
    """将简报保存到本地文件"""
    os.makedirs(directory, exist_ok=True)
    today = date.today().isoformat()
    filepath = os.path.join(directory, f"briefing_{today}.md")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    return filepath


def push_email(
    content: str,
    smtp_host: str,
    smtp_port: int,
    smtp_user: str,
    smtp_pass: str,
    to_emails: list[str],
    subject: str = None,
) -> dict:
    """通过 SMTP 发送邮件"""
    if not subject:
        today = date.today().isoformat()
        subject = f"每日前沿简报 - {today}"

    msg = MIMEText(content, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = smtp_user
    msg["To"] = ", ".join(to_emails)

    try:
        with smtplib.SMTP_SSL(smtp_host, smtp_port) as server:
            server.login(smtp_user, smtp_pass)
            server.sendmail(smtp_user, to_emails, msg.as_string())
        return {"errcode": 0, "errmsg": "ok"}
    except Exception as e:
        return {"errcode": -1, "errmsg": str(e)}


def push_all(
    content: str,
    webhook_url: str = None,
    archive: bool = True,
    email_config: dict = None,
) -> dict:
    """推送到所有已配置的渠道"""
    results = {}

    # 企业微信
    if webhook_url:
        results["wechat"] = push_briefing(content, webhook_url)

    # 文件存档
    if archive:
        path = save_to_file(content)
        results["archive"] = {"errcode": 0, "path": path}

    # 邮件
    if email_config:
        results["email"] = push_email(content, **email_config)

    return results


if __name__ == "__main__":
    # 测试：保存到文件
    result = push_all("# 测试简报\n\n这是测试内容", archive=True)
    print(result)
