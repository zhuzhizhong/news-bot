from abc import ABC, abstractmethod
from models.news import NewsItem


class BaseCollector(ABC):
    source_name: str = ""

    @abstractmethod
    async def fetch_hot_list(self) -> list[NewsItem]:
        """抓取热点列表"""

    @abstractmethod
    async def fetch_detail(self, item: NewsItem) -> NewsItem:
        """抓取单条新闻详情"""

    async def collect(self) -> list[NewsItem]:
        items = await self.fetch_hot_list()
        detailed = []
        for item in items:
            try:
                item = await self.fetch_detail(item)
                detailed.append(item)
            except Exception as e:
                print(f"[{self.source_name}] 抓取详情失败: {item.title} - {e}")
                detailed.append(item)
        return detailed
