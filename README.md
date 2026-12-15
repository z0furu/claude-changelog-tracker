# Claude Changelog Tracker（Claude 更新日誌繁體中文追蹤站）

自動化靜態網站與同步管線：每日定時透過 Anthropic 官方 RSS（`https://claude.com/changelog/rss.xml`）與官方清單頁（`https://claude.com/changelog`）抓取最新更新，呼叫 **Anthropic Claude API**（Structured Tool Use）產出繁體中文深度摘要並寫入 `data.json`，自動部署至 **GitHub Pages**；若有新更新，主動透過 **Telegram Bot** 發送通知。

---

## 目錄結構

```text
.
├── index.html                  # 單頁前端介面（純 HTML/CSS/JS，免打包）
├── data.json                   # 結構化更新紀錄與同步中繼資料
├── scripts/
│   └── sync_changelog.py       # 抓 RSS / 官網清單 → 抓詳細頁 → Claude API 摘要 → 更新 data.json → Telegram 通知
├── requirements.txt            # Python 套件相依清單
├── README.md                   # 設定、本機開發與部署說明
└── .github/
    └── workflows/
        └── daily-sync.yml      # 每日 08:45 CST (00:45 UTC) 自動同步並部署 GitHub Pages
```

---

## 官方資料來源

- **官方更新日誌首頁**：`https://claude.com/changelog`
- **官方 RSS Feed**：`https://claude.com/changelog/rss.xml`
- 去重鍵值：以正規化後的官方詳細頁 `url` 作為唯一鍵（fallback 為 `guid`），連續執行具備完整冪等性，不會寫入重複項目。

---

## 本機開發與測試

### 1. 建立虛擬環境並安裝相依套件

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 設定環境變數

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
# 選填：指定模型（預設 claude-sonnet-5-5，亦可改用 claude-haiku-5-5 降低成本）
export ANTHROPIC_MODEL="claude-sonnet-5-5"

# 選填：Telegram Bot 每日新更新通知
export TELEGRAM_BOT_TOKEN="123456789:AA..."
export TELEGRAM_CHAT_ID="-1001234567890"
export SITE_URL="https://<your-username>.github.io/<your-repo>/"
```

### 3. 執行同步腳本

```bash
# 乾跑預覽（不呼叫 LLM、不寫入 data.json、不發送通知）
python scripts/sync_changelog.py --since 2026-12-04 --dry-run

# 首次回補 2026-12-04 起至今所有官方更新
python scripts/sync_changelog.py --since 2026-12-04

# 日常增量同步（若無新項目會輸出 "No new updates found." 並僅更新 last_synced_at）
python scripts/sync_changelog.py
```

### 4. 本機預覽靜態網站

```bash
python3 -m http.server 8000
```

開啟瀏覽器訪問 `http://localhost:8000`。

---

## GitHub Actions 與 GitHub Pages 設定

### 1. 啟用 GitHub Pages

1. 前往 GitHub Repo 的 **Settings → Pages**。
2. **Build and deployment → Source** 選擇 **GitHub Actions**。

### 2. 設定 Repository Secrets

前往 **Settings → Secrets and variables → Actions → Secrets**，新增以下項目：

| Secret 名稱 | 必填 | 說明 |
| --- | :---: | --- |
| `ANTHROPIC_API_KEY` | ✅ | Anthropic Console 取得的 API Key |
| `TELEGRAM_BOT_TOKEN` | 選填 | 由 `@BotFather` 建立 Bot 後取得的 Token |
| `TELEGRAM_CHAT_ID` | 選填 | 接收通知的個人或群組 Chat ID（可透過 `@userinfobot` 或 `getUpdates` API 查詢） |
| `SITE_URL` | 選填 | 部署後的 GitHub Pages 網址（例如 `https://<user>.github.io/<repo>/`），會附帶於 Telegram 通知底部 |

> **選填 Repository Variable**：如需覆寫摘要模型，可在 **Variables** 新增 `ANTHROPIC_MODEL`（預設為 `claude-sonnet-5-5`，低成本選項可設為 `claude-haiku-5-5`）。

### 3. 自動排程與手動觸發

- **自動排程**：每天 UTC `00:45`（台灣時間 `08:45`）自動執行同步，若有變更自動 commit `data.json` 並重新部署 GitHub Pages。
- **手動觸發**：前往 **Actions → Daily Sync & Deploy Claude Changelog → Run workflow**；可選填 `since`（例如 `2026-12-04`）執行指定日期區間回補，留空則執行標準增量同步。
