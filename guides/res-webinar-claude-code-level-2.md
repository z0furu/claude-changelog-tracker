# Claude Code, Level 2：從單一變更到完整專案

為期 90 分鐘的線上工作坊。你會帶著一個工程專案，從規劃一路走到經過審查的 pull request，主要工作都交給 Claude Code 完成。

- 類型：Webinar
- 活動時間／狀態：多個場次
- 發布日期：2026-12-23
- 原文網址：<https://claude.com/resources/webinars/claude-code-level-2>

---
## 研討會簡介

**交辦整個專案，而不只是一項任務。**

在 Level 1，你把一張 ticket 做到經過審查的 pull request。這場由 Anthropic 舉辦的免費 90 分鐘線上工作坊，對象是工程、IT、資料、AI 與產品領域的技術個人貢獻者（IC）與主管。這次你要把自己的一整個專案交給 Claude Code。你會把目標寫成 spec，讓 Claude Code 先寫測試，再持續實作到測試通過；接著用 subagents 分工處理，依你自己的標準審查 pull request，最後把例行工作排進排程，讓你一上線就有成果等著你。現場會有 Claude Code 專家回答問題，在你卡關時協助排除。

**你將會做到：**

- 為整個專案寫 spec：Claude Code 會訪談你，把你的目標整理成 spec，並拆成多個部分，每個部分都附上驗收標準（acceptance criteria）
- 先寫測試，再放手交辦：讓 Claude Code 依 spec 寫出會失敗的測試，再持續實作到測試通過，過程中需要你核准的次數更少
- 拆分工作：用 subagents 平行處理各個部分，最後再整合起來
- 依你的標準審查：撰寫 REVIEW.md，再對你的 pull request 執行 /code-review，讓 Claude 在任何人合併之前先依你的標準檢查
- 在你上線前就完成工作：把例行工作排進排程，讓 Claude Code 在夜間分類新的 issue，並為小型 issue 開好 draft pull request

**適合參加的對象：**

- 技術個人貢獻者與主管，從工程師、資料科學家到工程經理、總監與 CTO，領域涵蓋工程、IT 與基礎架構、資料、AI 或產品
- 已完成 Claude Code, Level 1，或已經實際動手使用過 Claude Code
- 已經用 Claude Code 嚐到初步成果，準備好把整個專案交給它

**參加前的準備：**

你應該熟悉 Level 1 涵蓋的內容：CLAUDE.md、plan mode、skills、subagents、hooks 與 /code-review，不論是從 Level 1 學到的，還是來自你自己的使用經驗。加入前請先設定好筆電：安裝 Claude Code，並用任一付費 Claude 方案登入（如果公司有方案，請用公司的），另外還要安裝 git 與 Node。你也需要一個 GitHub 帳號，請在課程開始前把它連結到 Claude，讓排程執行時能存取你的 repo（如果是公司帳號，可能需要管理員允許）。請在課程開始前先執行第一個 prompt，這樣從第一分鐘就能開始實作。請帶一個你想交辦出去的工程專案，並在公司允許的情況下使用自己的 repo。如果公司不允許，可以使用我們的練習用 repo，就不需要用到任何公司程式碼。

本工作坊免費參加，但需要任一付費 Claude 方案才能跟著實作。請報名保留名額，我們會寄送參加連結給你。

## 你將學到什麼

參加後，你將帶走：

- 你自己的專案 spec，且第一個部分已經實作、測試完成，並送進經過審查的 pull request
- 一份寫有你的標準的 REVIEW.md，往後每次執行 /code-review 都能直接使用
- 一個排程執行任務，每天早上都有工作成果等著你
- 下一個要交辦的專案，以及一項要持續追蹤 30 天的指標
