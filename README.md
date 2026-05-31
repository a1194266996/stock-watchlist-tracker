# Stock Watchlist Tracker

记录自选股走势、银行股股息率、科技股估值合理性，并通过飞书自定义机器人推送。

## 安装

服务器上使用你已经创建好的 conda 环境：

```bash
cd /data/work/stock-watchlist-tracker
source ~/miniconda3/etc/profile.d/conda.sh
conda activate myenv
pip install -e '.[dev]'
```

飞书配置有两种方式。

方式一：直接写死到代码里，编辑：

```bash
vim src/stock_watchlist_tracker/hardcoded_settings.py
```

填入：

```python
HARDCODED_FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/xxxx"
HARDCODED_FEISHU_SECRET = "你的签名密钥"
```

如果飞书机器人没有开启签名校验，`HARDCODED_FEISHU_SECRET` 留空字符串即可。

方式二：使用 `.env`：

```bash
cp .env.example .env
```

填写 `.env`：

```text
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxxx
FEISHU_SECRET=
```

如果飞书机器人开启了签名校验，填写 `FEISHU_SECRET`。

## 使用

初始化银行自选股：

```bash
stock-watch seed
```

默认加入：

- 兴业银行 `601166.SS`
- 招商银行 `600036.SS`
- 农业银行 `601288.SS`
- 交通银行 `601328.SS`

默认银行股的股息率按 `src/stock_watchlist_tracker/dividends.py` 里的年度每股现金分红除以最新价计算。后续分红方案更新时，改这个文件即可。

添加其他股票：

```bash
stock-watch add AAPL --name Apple --sector tech --market US
stock-watch add 0700.HK --name 腾讯控股 --sector tech --market HK
```

采集走势和指标：

```bash
stock-watch collect --interval 30m
stock-watch collect --interval 1h
stock-watch collect --interval 1d
stock-watch collect --interval 1wk
stock-watch collect --interval 1mo
stock-watch collect --interval 1y
```

查看报告：

```bash
stock-watch report --interval 1d
```

发送到飞书：

```bash
stock-watch send --interval 1d
```

持续运行调度器：

```bash
stock-watch run
```

默认调度会在交易时段采集 `30m`、`1h`，每天收盘后推送 `1d`，每周五推送 `1wk`，每月初推送 `1mo`。

服务器 cron 定时推送：

```bash
chmod +x scripts/push_watchlist.sh
crontab -e
```

添加：

```cron
30 9 * * 1-5 /data/work/stock-watchlist-tracker/scripts/push_watchlist.sh >> /data/work/stock-watchlist-tracker/data/cron.log 2>&1
0,30 10-11 * * 1-5 /data/work/stock-watchlist-tracker/scripts/push_watchlist.sh >> /data/work/stock-watchlist-tracker/data/cron.log 2>&1
0,30 13-14 * * 1-5 /data/work/stock-watchlist-tracker/scripts/push_watchlist.sh >> /data/work/stock-watchlist-tracker/data/cron.log 2>&1
0 15 * * 1-5 /data/work/stock-watchlist-tracker/scripts/push_watchlist.sh >> /data/work/stock-watchlist-tracker/data/cron.log 2>&1
```

## 说明

行情和基本面数据来自 Yahoo Finance 生态数据源，可能有延迟、缺字段或 A 股覆盖不完整的情况。这里的“合理性”只是辅助观察信号，不构成投资建议。
