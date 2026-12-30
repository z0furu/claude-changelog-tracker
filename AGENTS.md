---
description: 本專案的 UI 原型溝通規範、實作設計決策紀錄（Design Decision Log）與驗證、自動 Commit、部署交付流程規則
---

# UI／版面設計溝通規則（Prototype First）

凡使用者提出 UI 設計、版面調整、RWD／手機體驗優化或改版建議提問時：
- **必須優先提供可視化 Prototype**（例如互動式 HTML Prototype Artifact 或視覺設計圖／前後對照圖），讓使用者直接看畫面比較，不可只用純文字方案要使用者腦補。
- 若有多個改版選項（如方案 A／B），Prototype 應清楚呈現各方案的版面差異與關鍵互動（支援點擊切換或並排對照佳）。
- 待使用者看完 Prototype 確認方向後，再進入實際程式碼修改與下方交付部署流程。

# 實作設計決策紀錄規則（Design Decision Log）

凡進行實作或設計變更（包含 UI／版面、互動與功能開發、架構重構、圖解或內容排版調整）時：
- **實作中持續追蹤**：記錄所有「**未在使用者提示詞中明確指定、但實作中途自行拍板**」的品味（taste）、視覺、互動與設計決策，並保留當時考慮過的其他替代方案。
- **完成後附上決策表**：在最終回報末尾附上 **Design decision log** 三欄表格：
  - `Decision`：實際採用的設計或品味決定
  - `Other options considered`：當時考慮但未採用的替代方案
  - `Why`：採用此方案的簡短理由（讓使用者能一眼審視並直接指定改換）
- **聚焦與省略原則**：僅列 AI 自行補完的灰色地帶，不重複提示詞已明訂的需求；單純問答、資料查詢或極小錯字／例行修正可省略，避免冗長洗版。

# 交付與部署規則（Verify, Commit & Deploy）

在本專案完成任何程式碼、設定或素材變更後，必須遵守以下交付流程：

## 1. 先驗證，確認無誤再提交
- 不可跳過驗證直接 commit。
- 凡涉及網站前端（`index.html`、`data.json`、`site.webmanifest`、`assets/`、`guides/`）或測試變更，必須先於本機執行 `.venv/bin/pytest` 通過完整資料完整性與 Playwright E2E 測試（桌機＋手機 RWD）。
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
