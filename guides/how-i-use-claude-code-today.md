# 我現在如何使用 Claude Code（This is how I use Claude Code today）

Claude Code 創辦人 Boris Cherny 分享他在 2026 年底最新、最真實的 Claude Code 日常工作流。相較於一年前開多個終端機分頁與本地 git worktree 的做法，如今他已全面轉向 **Projects 專案編排、雲端無人值守執行、Auto mode、端對端 `verify` 技能、每週 Routines 維護，以及自動化 Code Review 與效能優化**，共整理出 12 項具體實戰心法。

- 作者：Boris Cherny（Claude Code 創辦人／負責人）
- 發布日期：2026-12-23
- 原文網址：<https://x.com/bcherny/status/2135821781680509089>

---

我在 2024 年打造了 Claude Code。自那之後，團隊推出了大量新功能，模型的能力也變得強大許多。

距離我上一次分享自己如何使用 Claude Code，已經有了很大的變化。我現在的使用方式，和一年前截然不同。

那麼就開始吧——以下是我**今天**使用 Claude Code 的 12 個方式。

---

## 1. 我 95% 的工作在 Projects，5% 在 Tag

過去，我會開一堆終端機分頁、搭配同一個 repo 的多份本地 checkout，不停在分頁之間切換，只為了讓每個 Claude 不被卡住。但習慣那種工作方式的人都知道，久了其實非常繁瑣：你的注意力會被切得支離破碎，花在切換分頁上的時間比真正做事還多。

**Projects** 解決了這個問題，也是我現在最喜歡的寫程式方式。我會同時進行幾個 Projects，並交給它們大型任務（例如截圖中的「建立本機 egress proxy」或沙盒環境調整）。Claude 會自行編排 subagents 完成工作，只有在需要協助時才會浮現回報給我。它一次能推進的工作量遠大於單一 session，因此我不必一直守在旁邊幫它解除阻塞。

不用 Projects 的時候，我會在 Slack 使用 **Tag**。我現在已經不太常用 CLI 了，不過許多同事依然偏愛 CLI——這沒有單一標準答案，每個人的習慣都不同。

想試試看的話，可以在 Claude 桌面版應用程式（Claude Desktop App）的 **Code** 分頁中建立一個 Project。

![Claude Desktop App 的 Projects 介面，左側呈現多項隔夜完成的變更彙整表，右側 Tasks 面板顯示子任務進度與等待回覆提示](./assets/media/fig-how-i-use-claude-code-today-01-projects.jpg)

*圖：Claude Desktop App 的 Projects 介面——由 Claude 統籌多項子任務與 PR 變更，僅在需要決策或簽核時回報。*

---

## 2. 我把所有工作都跑在雲端

兩年前，Claude Code 最迷人的地方在於它跑在本機端。但隨著時間推移，我遇到了一連串痛點：筆電必須一直開著不能闔上、得維護多份本地 checkout 並記得清理舊的 git worktree，甚至還常因為同時平行跑太多個 `tsc` 把筆電跑當。

大約六個月前，我把所有開發工作全面轉移到**雲端（Cloud）**執行，從此再也沒回頭。經過一點初始設定後，這些痛點全都消失了——Claude 可以無人看管地連續執行數小時、數天甚至數週，完全不需要我在旁邊盯著。

現在我只在處理本機專屬任務（例如除錯 Wi-Fi 變慢、清理硬碟空間）時才會開本機 session，其餘一切都在雲端完成。

![Claude 執行環境選單顯示已切換至 Cloud（雲端）執行模式](./assets/media/fig-how-i-use-claude-code-today-02-cloud.png)

*圖：在執行環境選單（Runs on）中選擇 Cloud，讓工作階段在雲端持續執行。*

---

## 3. 我對所有任務都開啟 Auto mode

如果你已經厭倦了 Claude 每執行一個指令就跳出來問你、害你不停點「yes、yes、yes」，那麼 **auto mode** 就是解答。它會由第二個 Claude 判斷某次工具呼叫是否安全、應不應該放行，讓 Claude 能連續運作更久，不再需要你隨時看顧。

Auto mode 是免費的，並且在所有方案中預設提供。現在它在判斷上已經相當準確，能順利放行你本來就會同意的指令，而不會動不動誤擋。

而且它會越用越聰明：如果 auto mode 真的擋下了不該擋的操作，只要執行 `/permissions`，就能告訴它這一次放行，或以後都直接放行。

延伸閱讀：[Auto mode in Claude Code 官方說明](https://claude.com/resources/articles/auto-mode-default-in-claude-code)

---

## 4. 我會給 Claude 檢查自己成果的方法

這可能是唯一一條在今天依然和一年前同樣重要的建議。

讓 Claude 具備**端對端測試自己成果**的能力至關重要——不論是使用內建於 Claude Desktop App 的 iOS 模擬器、讓它能實際點擊操作網站的 Claude Chrome 擴充功能，或是提供啟動 Docker 容器來跑起完整服務的方法。

只要 Claude 能驗證自己的產出，結果就會好上非常多：它能自己發現 bug、測試各種邊界條件（edge cases），並修正視覺上的不一致。

最推薦的做法是在對應的 `.claude/skills/` 資料夾下建立一個名為 **`verify`** 的 skill，寫明驗證指令。你可以在程式碼庫中放置任意多個 `verify` skill，甚至可以巢狀配置在不同子目錄下——Claude 會自己知道該取用哪一個。

![終端機顯示 .claude/skills/verify/SKILL.md 範例，指示 Claude 先 build CLI 再用各種邊界輸入與旗標嘗試弄壞改動並回報結果](./assets/media/fig-how-i-use-claude-code-today-03-verify.jpg)

*圖：作者實際使用的 `.claude/skills/verify/SKILL.md` 範例。*

> 截圖中的 `.claude/skills/verify/SKILL.md` 內容摘錄：
>
> ```markdown
> ---
> name: verify
> description: "Check a change to the Claude Code CLI by running the built CLI and trying to break it. Use before shipping any change to what the CLI does, but not for docs or tests alone."
> user-invocable: true
> ---
>
> Run everything from apps/cli.
>
> 1. Build: bun run build
> 2. Use a workflow to find edge cases. Run the CLI and try to break your changes: odd or huge input, Escape halfway, the same thing twice, `--resume`, `-p`, the flag off
> 3. Say what you ran and what it showed. If it didn't build or start, give the error.
> ```

---

## 5. 我大量使用 Routines（排程例行任務）

**Routines** 讓 Claude 能按照排程自動執行任務，完全不需要你主動去關心。我每週都會用 Routines 處理一大堆維護性質的工作：

- 刪除無用程式碼（dead code）
- 對應用程式進行模糊測試（fuzzing）以找出當機問題
- 清理並內聯已正式上線的實驗旗標（inlining shipped experiments）
- 修復不穩定的測試（flaky tests）
- 優化 CI 執行速度
- 縮減打包體積（bundle size）
- 讓技術文件保持最新狀態
- 以及其他各種日常維護

要啟動一個 routine，只要直接開口請 Claude 或 Tag 建立即可。你不需要花大把時間雕琢完美提示詞——Claude 聽得懂你的意思。

---

## 6. 我告訴 Claude 我要什麼，但不過度規定步驟

使用早期模型時，你必須一步一步把想做的事鉅細靡遺地寫清楚，還得緊盯進度；只要沒寫細，它就做不出你要的東西。

但現在，只要像交辦同事一樣，給 Claude 一個高層次的目標即可。舉例來說，假設你想請 Claude 修復不穩定的測試（flaky tests）：

- **較差的提示詞（過度指定步驟）**：
  > 「稽核 `tests/unit/` 底下的每一個單元測試，各跑 5 次以找出不穩定的測試。把結果記錄在 `results.txt`。接著啟動新的 agent 逐一檢查每個結果。最後把清單給我確認，再由我告訴你要修哪些測試。」
- **較好的提示詞（聚焦結果與標準）**：
  > 「找出並修復我們所有 flaky test 的根本原因。使用 CI 資料來找出不穩定測試。請徹底檢查，並設定為每週執行。」

---

## 7. 我把自己的工具與 MCP 接給 Claude

很多時候，當 Claude 做出錯誤判斷或沒有顧及全局，往往只是因為它**缺少足夠的上下文**。每當發生這種情況，我都會問自己：「如果是我來做，我需要看到哪些背景資訊才能做得更好？」

久而久之，我整理出一組在每個 Claude Code session 中都會掛載的 **MCP**：GitHub、Datadog、Slack、BigQuery、Google Docs，以及其他幾個日常工具。這些本來就是我們工作上每天使用的工具——把它們交給 Claude，它就能看到和我一模一樣的上下文。

設定 MCP 入口：[claude.ai/code#settings/plugins/yours](https://claude.ai/code#settings/plugins/yours)

---

## 8. 我把產品原則、設計原則與威脅模型寫進程式碼庫

另一類我越來越覺得不可或缺的上下文，是團隊用來打造每個產品的**核心原則**。我已經開始嘗試將這些文件直接放進 repo 裡：

- `docs/PRODUCT.md`（產品原則）
- `docs/DESIGN.md`（設計原則）
- `docs/SECURITY.md`（資安與威脅模型）

這是在團隊成員與 Claude 之間共享原則的好方法，能讓模型依照**我們的標準**行事，而不是憑它對一般產品的預設印象去猜。

其中**威脅模型（threat models）**尤其有用：如果沒有明確寫出來，Claude 往往會假設最壞的情況，因而變得過度保守；只要清楚寫明你在資安上真正在乎哪些邊界，Claude 就能做出好得多的決策。

---

## 9. 我自動化了 Code Review、Stewarding 與 PR 核准

在 Anthropic，我們大部分的程式碼審查（code review）、**stewarding**（自動修復失敗的測試與建置、回應並解決審查意見讓 PR 順利合併）以及 PR 核准，都已經由 Claude 負責。這不僅大幅減輕工程師的審查負擔，更令人意外的是，系統的可靠性與品質反而提升了——因為 Claude 的審查往往比人工還要徹底。

你可以自行決定要投入多少審查力道（effort level），或在工作階段中直接執行 `/code-review medium`（或指定其他 effort 等級）；若想要快速低成本的檢查，就選 `low` effort。我個人習慣把所有審查都跑在 CI 裡，但也有些人偏好在 Code 工作階段中直接執行。

延伸閱讀：
- [Solving Code Review at Anthropic（Anthropic 內部實踐）](https://claude.dev/blog/solving-code-review-at-anthropic/)
- [Claude Code Review 產品介紹](https://claude.com/product/code-review)

---

## 10. 我用 Claude 全面做效能優化

自從 **Opus 4.8** 以來，我發現 Claude 在效能優化方面表現極為出色。我現在到處都在用它做優化：從縮短 CI 建置時間、減小 bundle size，到提升產品互動效能。把這一點和第 4 點（端對端驗證）結合特別關鍵，因為 Claude 必須能實際量測（profile）並驗證自己的改動是否真的達標。

實際提示詞範例：
- 「把 CI 時間的第 90 百分位數（P90）優化到 5 分鐘以內，並且每週持續調校。」
- 「讓我按下那顆藍色按鈕時，頁面載入時間壓在 500ms 以內。請反覆迭代與實測，直到達標為止。」

---

## 11. 我很喜歡請 Claude 製作解說影片與互動式 Artifact

當我接手陌生的程式碼庫，或請 Claude 打造複雜系統時，我很喜歡請它生成**互動式 Artifact 與解說影片**，藉此從高層次快速掌握系統全貌。Claude 非常擅長製作這類內容！體驗起來就像和同事站在白板前一起 pair programming，我可以不斷追問，請它解釋各種設計取捨（tradeoffs）、關鍵決策與核心架構。

我也經常把這些 Artifact 附在 code review 裡，或分享給同事一起討論技術設計。

作者開源專案範例（`json-schema-to-typescript`）：[查看 Claude 互動式 Artifact](https://claude.ai/code/cshk_01VZTty5FLrbx8apND1fHQ1ZV71VoPrsZAZu2qhLPSMsGz)｜[觀看原始解說影片](https://video.twimg.com/amplify_video/2135817256907292672/vid/avc1/1920x1080/tTZjmUU4xNEZ_S6n.mp4)

![Boris Cherny 開源專案 json-schema-to-typescript 的 Claude 生成解說影片封面](./assets/media/fig-how-i-use-claude-code-today-04-artifact-video.jpg)

*圖：由 Claude 為作者開源專案 `json-schema-to-typescript` 生成的系統解說影片。*

---

## 12. 我會刻意請 Claude 做那些「我覺得太難」的事

最後一個建議，也是我覺得最多人搞錯的一點。我們許多人至今仍用剛接觸 LLM 時的方式在使用它——但別忘了，Claude 每隔幾個月就會隨著新模型發佈而變得更聰明！現在你可以交給 **Opus 5.6** 的任務規模，和當年 Opus 4 能處理的小任務早已完全不是同一個層級。

下次寫提示詞時，試著把你原本想交代的事「放大一個等級」：

- 別只叫它修**一個**測試，讓它把**所有**測試都修好並長期維持穩定。
- 別只叫它修**一個** bug，讓它直接監控你的使用者回饋佇列，逐一修復並驗證每個 bug。
- 別只叫它寫系統的一小塊，讓它直接設計並實作**整套系統**，只在關鍵架構決策上讓你參與把關即可。

就算 Claude 現在還做不到，隔一兩個月再試一次——你很可能會感到驚喜。

---

希望這些經驗對大家有幫助！你又是怎麼使用 Claude Code 的呢？
