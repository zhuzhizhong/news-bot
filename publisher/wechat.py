import html
import time

import httpx

from config.settings import WECHAT_APP_ID, WECHAT_APP_SECRET
from models.news import Article


class WechatPublisher:
    TOKEN_URL = "https://api.weixin.qq.com/cgi-bin/token"
    ADD_DRAFT_URL = "https://api.weixin.qq.com/cgi-bin/draft/add"
    PUBLISH_URL = "https://api.weixin.qq.com/cgi-bin/freepublish/submit"

    def __init__(self):
        self._access_token: str = ""
        self._token_expires_at: float = 0

    def _get_access_token(self) -> str:
        if self._access_token and time.time() < self._token_expires_at:
            return self._access_token

        resp = httpx.get(self.TOKEN_URL, params={
            "grant_type": "client_credential",
            "appid": WECHAT_APP_ID,
            "secret": WECHAT_APP_SECRET,
        })
        resp.raise_for_status()
        data = resp.json()

        if "access_token" not in data:
            raise RuntimeError(f"获取 access_token 失败: {data}")

        self._access_token = data["access_token"]
        self._token_expires_at = time.time() + data.get("expires_in", 7200) - 300
        print("[wechat] access_token 获取成功")
        return self._access_token

    def publish(self, article: Article) -> dict:
        media_id = self._add_draft(article)
        print(f"[wechat] 草稿创建成功: media_id={media_id}")

        result = self._submit_publish(media_id)
        print(f"[wechat] 发布请求已提交: {result}")
        return result

    def _add_draft(self, article: Article) -> str:
        token = self._get_access_token()
        content_html = self._markdown_to_html(article.content)

        payload = {
            "articles": [{
                "title": article.title,
                "author": "AI娱乐编辑部",
                "content": content_html,
                "content_source_url": article.sources[0] if article.sources else "",
                "need_open_comment": 1,
                "only_fans_can_comment": 0,
            }]
        }

        resp = httpx.post(
            self.ADD_DRAFT_URL,
            params={"access_token": token},
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

        if "media_id" not in data:
            raise RuntimeError(f"创建草稿失败: {data}")

        return data["media_id"]

    def _submit_publish(self, media_id: str) -> dict:
        token = self._get_access_token()
        resp = httpx.post(
            self.PUBLISH_URL,
            params={"access_token": token},
            json={"media_id": media_id},
        )
        resp.raise_for_status()
        return resp.json()

    @staticmethod
    def _markdown_to_html(md_text: str) -> str:
        escaped = html.escape(md_text)
        paragraphs = escaped.split("\n\n")
        html_parts = []
        for p in paragraphs:
            p = p.strip()
            if not p:
                continue
            if p.startswith("### "):
                html_parts.append(f"<h3>{p[4:]}</h3>")
            elif p.startswith("## "):
                html_parts.append(f"<h2>{p[3:]}</h2>")
            elif p.startswith("# "):
                html_parts.append(f"<h2>{p[2:]}</h2>")
            else:
                lines = p.split("\n")
                html_parts.append("<p>" + "<br/>".join(lines) + "</p>")
        return "\n".join(html_parts)
