from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class NewsItem:
    source: str
    title: str
    url: str
    hot_score: int = 0
    summary: str = ""
    content: str = ""
    category: str = "entertainment"
    keywords: list[str] = field(default_factory=list)
    published_at: datetime = field(default_factory=datetime.now)
    collected_at: datetime = field(default_factory=datetime.now)

    def __str__(self):
        return f"[{self.source}] {self.title} (热度:{self.hot_score})"


@dataclass
class TopicCluster:
    topic: str
    news_items: list[NewsItem] = field(default_factory=list)
    score: float = 0.0
    keywords: list[str] = field(default_factory=list)

    @property
    def source_count(self) -> int:
        return len(set(item.source for item in self.news_items))

    @property
    def avg_hot_score(self) -> float:
        if not self.news_items:
            return 0
        return sum(item.hot_score for item in self.news_items) / len(self.news_items)


@dataclass
class Article:
    title: str
    content: str
    sources: list[str] = field(default_factory=list)
    topic: str = ""
    category: str = "娱乐"
    created_at: datetime = field(default_factory=datetime.now)
    published: bool = False
    platform_urls: dict = field(default_factory=dict)
