import os
import re
from pathlib import Path

from models.news import Article

ARCHIVE_DIR = Path(__file__).resolve().parent.parent / "articles"


def _sanitize_filename(name: str) -> str:
    name = re.sub(r'[\\/:*?"<>|]', '', name)
    return name.strip()[:80] or "untitled"


def save_article(article: Article) -> Path:
    date_str = article.created_at.strftime("%Y-%m-%d")
    category = article.category or "未分类"
    dir_path = ARCHIVE_DIR / category / date_str
    dir_path.mkdir(parents=True, exist_ok=True)

    filename = _sanitize_filename(article.title) + ".md"
    file_path = dir_path / filename

    sources_text = "\n".join(f"- {s}" for s in article.sources) if article.sources else "无"

    content = (
        f"# {article.title}\n\n"
        f"> 话题: {article.topic}  \n"
        f"> 生成时间: {article.created_at.strftime('%Y-%m-%d %H:%M')}  \n"
        f"> 分类: {category}\n\n"
        f"{article.content}\n\n"
        f"---\n\n"
        f"**信息来源**\n\n{sources_text}\n"
    )

    file_path.write_text(content, encoding="utf-8")
    print(f"[archive] 已保存: {file_path}")
    return file_path
