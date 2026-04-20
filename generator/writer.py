import anthropic

from config.settings import ANTHROPIC_API_KEY, CLAUDE_MODEL
from models.news import Article, TopicCluster

SYSTEM_PROMPT = """\
你是一位专业的娱乐新闻编辑，擅长撰写有深度、有观点的娱乐新闻文章。

写作要求：
1. 以事实为依据，所有信息必须来自提供的素材，不得编造任何细节
2. 用自己的语言重新组织，有独立的叙事角度和评论观点
3. 标题吸引人但不标题党，不使用夸张的感叹号或疑问句堆砌
4. 正文 800-1500 字，结构清晰（开头概述、事件经过、各方反应、编辑点评）
5. 涉及未经证实的信息要标注"据传"或"有网友爆料称"
6. 文末以"信息来源"小节列出参考的原始来源

输出格式：
第一行为标题（不带任何前缀），空一行后为正文。"""


class ArticleWriter:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    def generate(self, cluster: TopicCluster) -> Article:
        sources_text = self._build_sources(cluster)
        prompt = f"请基于以下素材，撰写一篇关于「{cluster.topic}」的娱乐新闻文章：\n\n{sources_text}"

        print(f"[writer] 正在生成文章: {cluster.topic}")
        response = self.client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        text = response.content[0].text
        title, content = self._parse_output(text)

        categories = [item.category for item in cluster.news_items if item.category]
        category = max(set(categories), key=categories.count) if categories else "娱乐"

        article = Article(
            title=title,
            content=content,
            topic=cluster.topic,
            category=category,
            sources=[item.url for item in cluster.news_items],
        )
        print(f"[writer] 文章生成完毕: {title} ({len(content)} 字)")
        return article

    @staticmethod
    def _build_sources(cluster: TopicCluster) -> str:
        parts = []
        for i, item in enumerate(cluster.news_items, 1):
            body = item.content or item.summary or item.title
            parts.append(
                f"--- 素材 {i} ---\n"
                f"来源: {item.source}\n"
                f"标题: {item.title}\n"
                f"热度: {item.hot_score}\n"
                f"内容:\n{body}\n"
            )
        return "\n".join(parts)

    @staticmethod
    def _parse_output(text: str) -> tuple[str, str]:
        lines = text.strip().split("\n", 1)
        title = lines[0].strip().lstrip("#").strip()
        content = lines[1].strip() if len(lines) > 1 else ""
        return title, content
