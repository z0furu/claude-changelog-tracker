# Claude × AI 開發脈動（Claude × AI 日誌）

自動化靜態網站與同步管線：每日定時整合 Anthropic 五大官方來源——主站更新日誌（`https://claude.com/changelog` 與 RSS）、Claude Code 版本更新、Claude Code Docs 新文件、`claude.dev` 實戰教學與 `https://claude.com/resources` 官方資源（Articles / Guides / Webinars），並精選 AI 開發實戰工作流、深度文章與演講，產出繁體中文深度摘要、完整繁中翻譯與「一張圖看懂」SVG 圖解並寫入 `data.json`，自動部署至 **GitHub Pages**；若有新更新，主動透過 **Telegram Bot** 發送通知。

- **線上網站**：https://z0furu.github.io/claude-changelog-tracker/

---

## 運作模式（$0 API 費用：本機 Claude Pro 訂閱 + GitHub Pages）

本專案支援兩種摘要後端（預設自動偵測）：

1. **`claude-cli`（推薦、$0 API 費用）**：使用本機已登入 Claude Pro / Max 訂閱的 Claude Code CLI（`claude -p --output-format json --json-schema`）產出結構化繁體中文摘要。
   - 搭配 macOS `launchd` 排程每天 **08:45** 自動執行 `scripts/run_local_sync.sh`（若電腦休眠錯過，喚醒後會自動補跑），更新 `data.json` 並推送至 `origin/main`。
   - GitHub Actions 偵測到 `main` 的 `data.json` 變更後，自動建置並重新部署 GitHub Pages。
2. **`anthropic-api`（選配、純雲端）**：若未來想改由 GitHub Actions 雲端執行，可在 GitHub Secrets 設定 `ANTHROPIC_API_KEY` 並取消 `.github/workflows/daily-sync.yml` 中的 `schedule` 註解。

---

## 目錄結構

```text
.
├── index.html                  # 單頁前端介面（純 HTML/CSS/JS，免打包）
├── data.json                   # 結構化更新紀錄與同步中繼資料
├── .env.example                # 本機環境變數範本（複製為 .env 使用）
├── scripts/
│   ├── sync_changelog.py       # 抓 RSS / 官網清單 → 抓詳細頁 → LLM 摘要 → 更新 data.json → Telegram 通知
│   └── run_local_sync.sh       # 本機排程用腳本：pull → 同步 → commit & push 觸發部署
├── requirements.txt            # Python 套件相依清單
├── README.md                   # 設定與操作說明
└── .github/
    └── workflows/
        └── daily-sync.yml      # 推送自動部署 GitHub Pages（亦可選配雲端 API 同步）
```

---

## 本機設定與手動執行

### 1. 設定 `.env`（Telegram 通知與模型偏好）

複製 `.env.example` 為 `.env`（已被 `.gitignore` 排除，不會提交到 Git）：

```env
SITE_URL=https://z0furu.github.io/claude-changelog-tracker/
CLAUDE_CLI_MODEL=sonnet   # 可改為 opus（使用 Claude Pro 訂閱額度）
TELEGRAM_BOT_TOKEN=123456789:AA...
TELEGRAM_CHAT_ID=-1001234567890
```

### 2. 手動執行指令

```bash
# 乾跑預覽（不呼叫 LLM、不寫入 data.json、不發通知）
.venv/bin/python scripts/sync_changelog.py --dry-run

# 使用本機 Claude Pro 訂閱同步並推送觸發部署
./scripts/run_local_sync.sh

# 指定日期回補
.venv/bin/python scripts/sync_changelog.py --backend claude-cli --since 2026-12-04
```

### 3. macOS `launchd` 排程管理

排程檔位於 `~/Library/LaunchAgents/com.z0furu.claude-changelog-sync.plist`（每日 08:45 執行，日誌寫入 `logs/sync.log`）：

```bash
# 立即手動觸發一次排程任務
launchctl kickstart -k gui/$(id -u)/com.z0furu.claude-changelog-sync

# 查看排程狀態與執行日誌
launchctl list | grep claude-changelog-sync
tail -n 50 logs/sync.log

# 暫停／移除排程
launchctl bootout gui/$(id -u) ~/Library/LaunchAgents/com.z0furu.claude-changelog-sync.plist
```
