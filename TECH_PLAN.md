# 娱乐新闻自动化内容生产系统 — 技术方案

## 一、系统架构总览

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  数据采集层   │───▶│  数据处理层   │───▶│  内容生成层   │───▶│  审核发布层   │───▶│  监控运营层   │
│  Collector   │    │  Processor  │    │  Generator  │    │  Publisher  │    │  Monitor    │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

## 二、技术选型

| 模块 | 推荐技术 | 备选 |
|------|---------|------|
| 语言 | Python 3.11+ | |
| 新闻采集 | httpx + BeautifulSoup | Playwright（JS渲染页面） |
| 任务调度 | APScheduler | Celery + Redis / Linux cron |
| 数据存储 | SQLite（MVP）→ PostgreSQL | Redis 缓存 |
| AI生成 | Claude API (anthropic SDK) | 本地部署 Qwen/DeepSeek |
| 微信发布 | 微信公众号 API | |
| 运维监控 | 日志 + 邮件告警（MVP） | Grafana + Prometheus |

## 三、MVP 范围

**最短链路**：微博采集 → 数据处理 → Claude 生成 → 微信公众号发布

### 3.1 数据采集层

**数据源（MVP 阶段仅微博）**：

| 来源 | 采集方式 | 频率 |
|------|---------|------|
| 微博热搜 | `weibo.com/ajax/side/hotSearch` | 每30分钟 |
| 微博话题详情 | `weibo.com/ajax/statuses/topic` | 按需 |

**数据模型**：

```python
class NewsItem:
    source: str          # 来源平台
    title: str           # 标题
    summary: str         # 摘要
    content: str         # 正文
    url: str             # 原文链接
    hot_score: int       # 热度值
    category: str        # 分类标签
    published_at: datetime
    collected_at: datetime
    keywords: list[str]  # 关键词
```

### 3.2 数据处理层

```
原始新闻 → 去重(相似度) → 关键词提取(jieba/TF-IDF) → 话题聚类 → 热度排序 → 选题输出
```

选题评分公式：
```
score = hot_score * 0.4 + source_count * 0.3 + recency * 0.2 + engagement * 0.1
```

### 3.3 内容生成层

- 调用 Claude API，基于聚合素材生成 800-1500 字原创文章
- 事实校验：提取人名、时间、事件，与素材交叉验证
- 查重：确保与素材原文相似度 < 30%

### 3.4 审核发布层

- MVP 阶段：AI 生成 → 人工审核（终端确认） → 微信公众号发布
- 通过微信公众号 API 创建草稿 → 群发

## 四、项目目录结构

```
news-bot/
├── collectors/          # 各平台采集器
│   ├── __init__.py
│   ├── base.py
│   └── weibo.py
├── processor/           # 数据处理
│   ├── __init__.py
│   └── topic_selector.py
├── generator/           # 内容生成
│   ├── __init__.py
│   └── writer.py
├── publisher/           # 多平台发布
│   ├── __init__.py
│   └── wechat.py
├── monitor/             # 监控（后续）
├── models/              # 数据模型
│   ├── __init__.py
│   └── news.py
├── config/              # 配置
│   └── settings.py
├── main.py              # 主入口
├── scheduler.py         # 定时调度
├── requirements.txt
├── .env.example
└── TECH_PLAN.md
```

## 五、每日工作流时间线

```
06:00  微博热搜全量抓取
06:30  数据处理 → 话题聚类 → 选出 Top 3 娱乐主题
07:00  AI 生成 3 篇文章
07:30  自动质检（查重/事实核验）
08:00  推送至审核（终端通知）
09:00  审核通过后发布（错峰：9:00 / 12:00 / 18:00）
```

## 六、成本估算（月度）

| 项目 | 费用 |
|------|------|
| 服务器（2C4G） | ~100 元 |
| Claude API（约100篇/月） | ~200 元 |
| 代理IP（采集用） | ~50 元 |
| **合计** | **~350 元/月** |

## 七、后续扩展方向

- [ ] 更多数据源：百度热点、头条、网易、豆瓣、抖音
- [ ] 更多发布平台：头条号、百家号、知乎、小红书
- [ ] 自动化审核（降低人工介入）
- [ ] 运营数据回收和分析
- [ ] 选题模型优化（基于历史表现数据）

## 八、注意事项

1. **合规**：文末标注信息来源；不搬运原文；涉及未证实信息要标注"据传"
2. **反爬**：采集频率不要太高，带合理间隔和 UA 轮换
3. **账号安全**：发布账号做好隔离，避免关联封号
