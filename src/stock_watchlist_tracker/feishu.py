from __future__ import annotations

import base64
import hashlib
import hmac
import time

import requests


class FeishuBot:
    def __init__(self, webhook_url: str, secret: str | None = None) -> None:
        self.webhook_url = webhook_url
        self.secret = secret

    def send_text(self, text: str) -> None:
        payload: dict[str, object] = {"msg_type": "text", "content": {"text": text}}
        if self.secret:
            timestamp = str(int(time.time()))
            payload["timestamp"] = timestamp
            payload["sign"] = self._sign(timestamp)
        response = requests.post(self.webhook_url, json=payload, timeout=15)
        response.raise_for_status()
        data = response.json()
        if data.get("StatusCode", data.get("code", 0)) not in (0, None):
            raise RuntimeError(f"Feishu bot rejected message: {data}")

    def _sign(self, timestamp: str) -> str:
        string_to_sign = f"{timestamp}\n{self.secret}".encode("utf-8")
        digest = hmac.new(string_to_sign, b"", digestmod=hashlib.sha256).digest()
        return base64.b64encode(digest).decode("utf-8")
