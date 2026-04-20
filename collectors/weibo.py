import asyncio
import random
from datetime import datetime

import httpx

from collectors.base import BaseCollector
from models.news import NewsItem

ENTERTAINMENT_KEYWORDS = [
    "明星", "演员", "导演", "电影", "电视剧", "综艺", "选秀", "偶像",
    "歌手", "演唱会", "红毯", "颁奖", "票房", "恋情", "官宣", "离婚",
    "结婚", "怀孕", "出轨", "塌房", "翻车", "热搜", "粉丝", "追星",
    "剧集", "定档", "杀青", "开机", "路透", "生图", "妆造", "影后",
    "影帝", "视帝", "视后", "金像", "金鸡", "金鹰", "金曲",
    "乘风破浪", "浪姐", "哥哥", "练习生", "选秀", "真人秀",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://weibo.com/",
    "Accept": "application/json, text/plain, */*",
}


class WeiboCollector(BaseCollector):
    source_name = "weibo"

    def __init__(self):
        self.client = httpx.AsyncClient(headers=HEADERS, timeout=15, follow_redirects=True)

    async def close(self):
        await self.client.aclose()

    async def fetch_hot_list(self) -> list[NewsItem]:
        resp = await self.client.get("https://weibo.com/ajax/side/hotSearch")
        resp.raise_for_status()
        data = resp.json()

        items = []
        for entry in data.get("data", {}).get("realtime", []):
            if entry.get("is_ad"):
                continue
            word = entry.get("word", "")
            if not self._is_entertainment(word):
                continue
            items.append(NewsItem(
                source=self.source_name,
                title=word,
                url=f"https://s.weibo.com/weibo?q=%23{word}%23",
                hot_score=entry.get("num", 0),
                category="entertainment",
                collected_at=datetime.now(),
            ))
        print(f"[weibo] 采集到 {len(items)} 条娱乐热搜")
        return items

    async def fetch_detail(self, item: NewsItem) -> NewsItem:
        await asyncio.sleep(random.uniform(0.5, 1.5))
        try:
            resp = await self.client.get(
                "https://weibo.com/ajax/statuses/topic",
                params={"q": f"#{item.title}#", "page": 1, "count": 10},
            )
            resp.raise_for_status()
            data = resp.json()

            texts = []
            for status in data.get("data", {}).get("statuses", [])[:5]:
                text = status.get("text_raw", "") or status.get("text", "")
                if text:
                    texts.append(text)

            if texts:
                item.content = "\n---\n".join(texts)
                item.summary = texts[0][:200]
        except Exception as e:
            print(f"[weibo] 话题详情获取失败({item.title}): {e}")
            item.summary = item.title

        return item

    @staticmethod
    def _is_entertainment(text: str) -> bool:
        return any(kw in text for kw in ENTERTAINMENT_KEYWORDS)


async def main():
    """独立测试采集"""
    collector = WeiboCollector()
    try:
        items = await collector.collect()
        for item in items:
            print(f"  {item}")
            if item.summary:
                print(f"    摘要: {item.summary[:80]}...")
            print()
    finally:
        await collector.close()


if __name__ == "__main__":
    asyncio.run(main())
