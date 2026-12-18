---
description: 任務完成後的驗證、自動 Commit 與部署交付流程規則
---

# 交付與部署規則（Verify, Commit & Deploy）

在本專案完成任何程式碼、設定或素材變更後，必須遵守以下交付流程：

## 1. 先驗證，確認無誤再提交
- 不可跳過驗證直接 commit。
- 依變更類型執行對應檢查（例如：HTML／JSON／YAML 語法與引用路徑驗證、圖片尺寸與視覺確認、Python 腳本語法檢查或 `--dry-run`、檢查 `git diff` 與 `git status`）。
- 確認沒有錯誤、缺檔或意外改動後，才進入提交階段。

## 2. 驗證通過即直接 Commit 與部署（不需再次詢問）
- 驗證沒問題後，直接執行 `git add`（僅暫存本次任務相關檔案，避免誤加 `.env`、日誌或無關變更）、撰寫簡潔清楚的 Conventional Commit 訊息，並 `git push origin main` 觸發 GitHub Pages 自動部署。
- 若新增了需要隨網站發佈的根目錄檔案（例如 `site.webmanifest`），需確認 `.github/workflows/daily-sync.yml` 的 `paths` 與 `_site/` 打包步驟已包含該檔案。

## 3. 部署後驗證線上結果
- 推送後追蹤 GitHub Actions（`Sync & Deploy Claude Changelog`）確認執行成功（`success`）。
- 抽驗受影響的線上路徑（如網頁、圖示或設定檔）確認回傳 `HTTP 200`，再向使用者回報結果。

## 4. 例外停止條件
- 若驗證未通過、GitHub Actions 失敗，或變更涉及破壞性操作／敏感憑證風險，必須停止自動 commit／push，先向使用者回報原因。
