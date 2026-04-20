from collections import defaultdict
from datetime import datetime

import jieba
import jieba.analyse

from models.news import NewsItem, TopicCluster


class TopicSelector:
    def __init__(self, top_n: int = 3):
        self.top_n = top_n

    def process(self, items: list[NewsItem]) -> list[TopicCluster]:
        items = self._dedup(items)
        for item in items:
            if not item.keywords:
                item.keywords = self._extract_keywords(item.title + " " + item.summary)
        clusters = self._cluster(items)
        for c in clusters:
            c.score = self._score(c)
        clusters.sort(key=lambda c: c.score, reverse=True)
        selected = clusters[: self.top_n]
        print(f"[selector] 从 {len(items)} 条新闻中聚类出 {len(clusters)} 个话题，选取 Top {len(selected)}")
        for c in selected:
            print(f"  话题: {c.topic} | 分数: {c.score:.1f} | 素材数: {len(c.news_items)}")
        return selected

    @staticmethod
    def _dedup(items: list[NewsItem]) -> list[NewsItem]:
        seen = set()
        result = []
        for item in items:
            key = item.title.strip()
            if key not in seen:
                seen.add(key)
                result.append(item)
        return result

    @staticmethod
    def _extract_keywords(text: str, top_k: int = 5) -> list[str]:
        return jieba.analyse.extract_tags(text, topK=top_k)

    @staticmethod
    def _cluster(items: list[NewsItem]) -> list[TopicCluster]:
        clusters: dict[str, TopicCluster] = {}
        for item in items:
            matched = False
            for topic, cluster in clusters.items():
                existing_kws = set()
                for ni in cluster.news_items:
                    existing_kws.update(ni.keywords)
                overlap = set(item.keywords) & existing_kws
                if len(overlap) >= 1:
                    cluster.news_items.append(item)
                    matched = True
                    break

            if not matched:
                clusters[item.title] = TopicCluster(
                    topic=item.title,
                    news_items=[item],
                    keywords=item.keywords[:],
                )

        for cluster in clusters.values():
            all_kws = defaultdict(int)
            for ni in cluster.news_items:
                for kw in ni.keywords:
                    all_kws[kw] += 1
            cluster.keywords = sorted(all_kws, key=all_kws.get, reverse=True)[:5]

        return list(clusters.values())

    @staticmethod
    def _score(cluster: TopicCluster) -> float:
        hot = cluster.avg_hot_score / 10000
        source_count = cluster.source_count
        now = datetime.now()
        recency_scores = []
        for item in cluster.news_items:
            delta = (now - item.collected_at).total_seconds() / 3600
            recency_scores.append(max(0, 10 - delta))
        recency = sum(recency_scores) / len(recency_scores) if recency_scores else 0
        count_bonus = len(cluster.news_items)

        return hot * 0.4 + source_count * 10 * 0.3 + recency * 0.2 + count_bonus * 0.1
