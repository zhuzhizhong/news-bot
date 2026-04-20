import asyncio

from apscheduler.schedulers.background import BackgroundScheduler


def _run_pipeline():
    from main import run_pipeline
    asyncio.run(run_pipeline(top_n=3))


def create_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        _run_pipeline,
        "cron",
        hour=7,
        minute=0,
        id="daily_pipeline",
        name="每日娱乐新闻流水线",
    )
    print("[scheduler] 已注册定时任务: 每天 07:00 执行流水线")
    return scheduler
