# heartopia-town-bot

自動每星期日下午 3 點（香港時間）發送「本星期溜溜木及螢石位置」到 Discord 群組。

- `bot.py`：50 天循環資料（基準日 2026-09-01 為 Day 1），計星期日至星期六共 7 日位置，砌表格 embed 經 `requests.post()` 發去 Discord Webhook。非星期日觸發會自動跳過，唔會重複發。
- `.github/workflows/main.yml`：只接受 `workflow_dispatch`，本身冇排程。
- 排程由 [cron-job.org](https://cron-job.org) 負責：每星期日 15:00（Asia/Hong_Kong，crontab expression `0 15 * * 0`）POST 去 GitHub Actions dispatch API 觸發 workflow。

## 設定

1. Discord 目標頻道 → 頻道設定 → 整合 → Webhooks，建立 Webhook，複製 URL。
2. GitHub repo → Settings → Secrets and variables → Actions，新增 secret：Name `DISCORD_WEBHOOK`，Secret 貼 Webhook URL。
3. cron-job.org 建立 job，URL 用 `https://api.github.com/repos/scottmanpro/heartopia-town-bot/actions/workflows/main.yml/dispatches`，排程 `0 15 * * 0`，時區 Asia/Hong_Kong。

## 手動測試

GitHub Actions 頁面 Run workflow：

- 勾 `dry_run`：只喺 log 印 payload，唔會發去 Discord，安全測試用呢個。
- 唔勾任何嘢喺星期日行，或者勾 `force_send`：會真係發訊息去 Discord。

本地測試：`python bot.py --dry-run --date 2026-12-27`
