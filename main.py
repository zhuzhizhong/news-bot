import asyncio
import argparse

from collectors.weibo import WeiboCollector
from processor.topic_selector import TopicSelector
from generator.writer import ArticleWriter
from publisher.wechat import WechatPublisher
from publisher.archive import save_article
from models.news import Article


async def collect_news() -> list:
    collector = WeiboCollector()
    try:
        return await collector.collect()
    finally:
        await collector.close()


def select_topics(items, top_n=3):
    selector = TopicSelector(top_n=top_n)
    return selector.process(items)


def generate_articles(clusters) -> list[Article]:
    writer = ArticleWriter()
    articles = []
    for cluster in clusters:
        article = writer.generate(cluster)
        articles.append(article)
    return articles


def review_article(article: Article) -> bool:
    print("\n" + "=" * 60)
    print(f"标题: {article.title}")
    print("=" * 60)
    print(article.content)
    print("=" * 60)
    print(f"来源: {', '.join(article.sources[:3])}")
    print()
    answer = input("是否发布此文章？[y/N] ").strip().lower()
    return answer == "y"


def publish_article(article: Article) -> dict:
    publisher = WechatPublisher()
    return publisher.publish(article)


async def run_pipeline(top_n: int = 3, auto_publish: bool = False):
    print("[pipeline] 1/4 采集微博热搜...")
    items = await collect_news()
    if not items:
        print("[pipeline] 未采集到娱乐新闻，流程结束")
        return

    print(f"\n[pipeline] 2/4 话题选择 (Top {top_n})...")
    clusters = select_topics(items, top_n=top_n)
    if not clusters:
        print("[pipeline] 未找到合适话题，流程结束")
        return

    print(f"\n[pipeline] 3/4 生成文章 ({len(clusters)} 篇)...")
    articles = generate_articles(clusters)
    for article in articles:
        save_article(article)

    print(f"\n[pipeline] 4/4 审核与发布...")
    for article in articles:
        if auto_publish or review_article(article):
            try:
                result = publish_article(article)
                article.published = True
                print(f"[pipeline] 已发布: {article.title} -> {result}")
            except Exception as e:
                print(f"[pipeline] 发布失败: {article.title} -> {e}")
        else:
            print(f"[pipeline] 跳过: {article.title}")

    published = sum(1 for a in articles if a.published)
    print(f"\n[pipeline] 完成! 共生成 {len(articles)} 篇，发布 {published} 篇")


def main():
    parser = argparse.ArgumentParser(description="娱乐新闻自动化工具")
    sub = parser.add_subparsers(dest="command")

    run_parser = sub.add_parser("run", help="执行一次完整流水线")
    run_parser.add_argument("-n", "--top-n", type=int, default=3, help="选取话题数量")
    run_parser.add_argument("--auto-publish", action="store_true", help="跳过人工审核直接发布")

    sub.add_parser("collect", help="仅采集，不生成不发布")
    sub.add_parser("schedule", help="启动定时调度")

    args = parser.parse_args()

    if args.command == "run":
        asyncio.run(run_pipeline(top_n=args.top_n, auto_publish=args.auto_publish))
    elif args.command == "collect":
        asyncio.run(test_collect())
    elif args.command == "schedule":
        start_scheduler()
    else:
        parser.print_help()


async def test_collect():
    print("[test] 仅采集模式...")
    items = await collect_news()
    for item in items:
        print(f"  {item}")
    print(f"\n共 {len(items)} 条")


def start_scheduler():
    from scheduler import create_scheduler
    sched = create_scheduler()
    print("[scheduler] 定时任务已启动，按 Ctrl+C 退出")
    try:
        sched.start()
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        sched.shutdown()
        print("[scheduler] 已停止")


if __name__ == "__main__":
    main()
