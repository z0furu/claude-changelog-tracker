# 打造 Claude Code 的經驗分享：我們如何使用 Skills

我們在 Anthropic 內部打造並擴展數百個 skills 的過程中學到的事。

- 作者：Thariq Shihipar（Member of Technical Staff）
- 發布日期：2026-06-03
- 網址：<https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/>

---

Skills 已經成為 [Claude Code](https://claude.com/product/claude-code) 中最常被使用的擴充點之一。它們有彈性、容易製作，也容易散布。

但這樣的彈性也讓人很難知道怎麼做效果最好。哪些類型的 skills 值得製作？skill 該如何組織？什麼時候該分享給其他人？

我們在 Anthropic 大量使用 Claude Code 的 skills，目前有數百個正在實際使用中。以下是我們運用 skills 加速開發所學到的經驗。

## 什麼是 skills？

Skills 是由指令、腳本與資源組成的資料夾，agent 可以探索並使用它們，把事情做得更準確、更有效率。本文假設你已經熟悉 skills 的基礎知識；如果你是新手，請先從我們在 [Claude Academy 上的 Introduction to agent skills 課程](https://academy.claude.com/courses/introduction-to-agent-skills)開始。

我們常聽到一個對 skills 的誤解，就是認為它們「只是 markdown 檔案」。實際上，它們是資料夾，裡面可以包含腳本、素材、資料等等，供 agent 發現、探索與操作。

在 Claude Code 中，skills 還有[各式各樣的設定選項](https://code.claude.com/docs/en/skills#frontmatter-reference)，包括註冊動態 hooks。

我們發現，Claude Code 中一些最有效的 skills，正是善用了這些設定選項與資料夾結構。

## Skills 的類型

在盤點 Anthropic 內部所有的 skills 之後，我們注意到它們可以歸納為九個類別。最好的 skills 能明確歸入其中一類；而那些想做太多事的 skills 則會橫跨好幾類，讓 agent 感到混淆。這並不是一份絕對的清單，但它是個實用的框架，能幫你找出自己的 skills 庫還缺少什麼。

![一個三乘三的 skill 類別方格圖，附有範例 skill 名稱：函式庫與 API 參考、產品驗證、資料與分析、業務自動化、鷹架與範本、程式碼品質與審查、CI/CD 與部署、事故 Runbook、基礎架構維運。](https://claude.dev/media/8c0b43b7a1f0aefab9af8990f3d69eb961d4c5eef12c1e72584828787e57cb5f.png)

*Claude Code 團隊將我們的內部 skills 分類後，發現它們可以歸入九個不同的類別。*

### 1. 函式庫與 API 參考

這類 skills 說明如何正確使用某個函式庫、CLI 或 SDK。對象可以是內部函式庫，也可以是 Claude Code 有時難以妥善處理的常見函式庫。這些 skills 通常包含一個存放參考程式碼片段的資料夾，以及一份 Claude 撰寫腳本時應避免的陷阱（gotchas）清單。

範例包括：

- `billing-lib` — 你的內部計費函式庫：邊界案例、容易踩到的地雷等等。
- `internal-platform-cli` — 內部 CLI 包裝工具的每一個子指令，並附上使用時機的範例。
- `sandbox-proxy` — 為開發工作設定組織的對外流量閘道（egress gateway）：哪些主機可以連線、如何對「connection refused」錯誤除錯、如何新增允許清單項目。

### 2. 產品驗證

這類 skills 描述如何測試或驗證你的程式碼是否正常運作。它們通常會搭配 playwright、tmux 或其他外部工具來進行驗證。

在我們內部，[驗證類 skills](https://claude.com/resources/articles/building-verification-loops-in-claude-code-with-skills) 對 Claude 輸出品質的影響，是可衡量的效果中最顯著的。讓一位工程師花上一整週，專門把你的驗證類 skills 打磨到極好，可能都是值得的。

可以考慮一些技巧，例如讓 Claude 把它的輸出錄成影片，讓你能確切看到它測試了什麼；或是在每個步驟強制對狀態進行程式化斷言。這些通常是透過在 skill 中加入各種腳本來達成。

範例包括：

- `signup-flow-driver` — 在無頭瀏覽器中跑完註冊 → 電子郵件驗證 → 新手引導流程，並提供 hooks 以便在每個步驟斷言狀態
- `checkout-verifier` — 使用 Stripe 測試卡操作結帳 UI，驗證發票確實進入正確的狀態
- `tmux-cli-driver` — 用於互動式 CLI 測試，適合你要驗證的對象需要 TTY 的情況

### 3. 資料擷取與分析

這類 skills 會連接到你的資料與監控技術堆疊。它們可能包含使用憑證擷取資料的函式庫、特定的儀表板 ID 等等，以及常見工作流程或取得資料方式的說明。

範例包括：

- `funnel-query` — 「我要 join 哪些事件才能看到註冊 → 啟用 → 付費」，再加上真正存有標準 user_id 的資料表
- `cohort-compare` — 比較兩個世代（cohort）的留存率或轉換率，標示出具統計顯著性的差異，並連結到區隔定義
- `grafana` — 資料來源 UID、叢集名稱、問題 → 儀表板對照表
- `datadog` — 欄位參考（@request_id 與 trace_id 的對照）、服務清單、指標前綴慣例

### 4. 業務流程與團隊自動化

這類 skills 將重複性的工作流程自動化為單一指令。它們的指令通常相當簡單，但可能對其他 skills 或 MCP 有較複雜的相依關係。對這類 skills 來說，將先前的結果儲存在記錄檔中，有助於模型保持一致，並回顧該工作流程過去的執行情況。

範例包括：

- `standup-post` — 彙整你的工單追蹤系統、GitHub 活動與先前的 Slack 內容 → 格式化的站立會議報告，只列出有變動的部分
- `create-<ticket-system>-ticket` — 強制套用 schema（有效的列舉值、必填欄位），再加上建立後的工作流程（通知審查者、在 Slack 中貼上連結）
- `weekly-recap` — 已合併的 PR + 已關閉的工單 + 部署紀錄 → 格式化的每週回顧貼文

### 5. 程式碼鷹架與範本

這類 skills 會為程式碼庫中的特定功能產生框架樣板程式碼。你可以將這些 skills 與可組合的腳本搭配使用。當你的鷹架包含無法純粹以程式碼涵蓋的自然語言需求時，它們特別有用。

範例包括：

- `new-<framework>-workflow` — 以你的標註（annotations）建立新服務／工作流程／處理器的鷹架
- `new-migration` — 你的資料庫遷移檔案範本，加上常見陷阱
- `create-app` — 新的內部應用程式，預先接好你的身分驗證、日誌記錄與部署設定

### 6. 程式碼品質與審查

這類 skills 在你的組織內落實程式碼品質，並協助審查程式碼。它們可以包含確定性的腳本或工具，以達到最高的穩健性。你可能會想透過 hooks 或在 GitHub Action 中自動執行這些 skills。

- `adversarial-review` — 產生一個以全新視角審視的 subagent 來提出批評、實作修正，並反覆迭代，直到發現的問題只剩下吹毛求疵的小細節
- `code-style` — 強制執行程式碼風格，特別是 Claude 預設做得不好的風格。
- `testing-practices` — 說明如何撰寫測試以及該測試什麼。

### 7. CI/CD 與部署

這類 skills 協助你在程式碼庫中擷取、推送與部署程式碼。它們可能會引用其他 skills 來收集資料。

範例包括：

- `babysit-pr` — 監控 PR → 重試不穩定的 CI → 解決合併衝突 → 啟用自動合併
- `deploy-<service>` — 建置 → 冒煙測試 → 逐步放量並比較錯誤率 → 發生退化時自動回滾
- `cherry-pick-prod` — 隔離的 worktree → cherry-pick → 解決衝突 → 使用範本建立 PR

### 8. Runbooks

這類 skills 會接收一個症狀（例如 Slack 討論串、警報或錯誤特徵），逐步進行跨多種工具的調查，並產出結構化的報告。

範例包括：

- `<service>-debugging` — 針對流量最高的服務，將症狀對應到工具 → 查詢模式
- `oncall-runner` — 擷取警報 → 檢查常見的嫌疑對象 → 將發現整理成固定格式
- `log-correlator` — 給定一個 request ID，從每個可能處理過它的系統中拉取相符的日誌

### 9. 基礎架構維運

這類 skills 執行例行維護與維運程序，其中有些涉及破壞性操作，因此適合加上防護機制。它們讓工程師在關鍵操作中更容易遵循最佳實務。

範例包括：

- `<resource>-orphans` — 找出孤立的 pods/volumes → 發布到 Slack → 觀察期 → 使用者確認 → 連鎖清理
- `dependency-management` — 你組織的相依套件核准工作流程
- `cost-investigation` — 「為什麼我們的儲存／對外流量帳單暴增」，並附上具體的儲存貯體（buckets）與查詢模式

## 製作 skills 的訣竅

決定好要製作哪個 skill 之後，該怎麼撰寫呢？以下是 Claude Code 團隊製作 skills 的一些最佳實務、訣竅與技巧。

### 不要陳述顯而易見的事

Claude 已經知道如何寫程式，也能閱讀你的程式碼庫。如果一個 skill 只是重述 Claude 預設就會做的事，那只會增加上下文，卻沒有增加價值。如果你要發布的 skill 主要是關於知識，請把重點放在能讓 Claude 跳脫慣常思考方式的資訊上。

[frontend design skill](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) 就是一個很好的例子；它是由 Anthropic 的一位工程師打造的，過程中與客戶反覆迭代，改善 Claude 的設計品味，避開像 Inter 字型與紫色漸層這類老套的模式。

### 建立 Gotchas 區段

![同一個 Billing Lib skill 檔案在第 1 天、第 2 週與第 3 個月的樣貌。Gotchas 區段出現後，從一行（按比例計費會無條件捨去）增加到四行。](https://claude.dev/media/16acf64a5f80810ad01275e7a7de64b689ff947b145ee1b188f328e614cdfe98.png)

任何 skill 中訊號價值最高的內容，就是 Gotchas（陷阱）區段。這些區段應該根據 Claude 使用你的 skill 時常遇到的失敗點逐步累積而成。理想情況下，你會隨著時間持續更新 skill，把這些陷阱記錄下來。

例如：

- 「`subscriptions` 資料表是僅供附加（append-only）的。你要的那一列是 version 最高的那一列，而不是 `created_at` 最新的那一列。」
- 「這個欄位在 API gateway 中叫做 `@request_id`，在計費服務中則叫做 `trace_id`。它們是同一個值。」
- 「即使 Stripe webhook 實際上沒有處理成功，Staging 環境仍會回傳 200。請查看 `payment_events` 以取得真正的狀態。」

### 善用檔案系統與漸進式揭露

![一個佇列除錯 skill 資料夾，其中 SKILL.md 是中心樞紐，stuck-jobs.md、dead-letters.md、retry-storms.md 與 consumer-lag.md 則是輪輻。SKILL.md 內有一張症狀對應檔案的表格，告訴 Claude 該讀取哪個檔案。](https://claude.dev/media/d70d147c4c600c297d350ebd7a76f110c879ca670f9e40adb83b05882f71dd8c.png)

*SKILL.md 檔案指向其他幾個檔案，供 Claude 在特定情況下參考。例如，如果某個工作處於等待中（pending），就應該參考 stuck-jobs.md。*

如同先前所說，skill 是一個資料夾，而不只是一個 markdown 檔案。你應該把整個檔案系統視為一種[上下文工程與漸進式揭露](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)的形式。告訴 Claude 你的 skill 中有哪些檔案，它就會在適當的時機讀取。

漸進式揭露最簡單的形式，就是指向其他 markdown 檔案供 Claude 使用。例如，你可以把詳細的函式簽章與使用範例拆分到 `references/api.md`。

另一個例子：如果你的最終輸出是一個 markdown 檔案，你可以在 `assets/` 中放一個範本檔案，供其複製使用。

你可以設置參考資料、腳本、範例等資料夾，幫助 Claude 更有效地工作。

### 避免把 Claude 綁死

Claude 通常會盡力遵循你的指令，而由於 skills 的重複使用性很高，你要小心別把指令寫得太過具體。提供 Claude 所需的資訊，但也給它因應情況調整的彈性。

例如：

![兩個版本的 cherry-pick 指令。過度規範的版本：六個編號步驟，逐一寫出每個 git 指令。較好的版本：「將該 commit cherry-pick 到乾淨的分支上。解決衝突時保留原意。如果無法乾淨地合入，請說明原因。」](https://claude.dev/media/f634d39724ba5a2785fa6a8aa5614a1e4654c1d278a2d73b0e3b7ce0a74d84c4.png)

*說明目標與限制，而不是每一個步驟。*

### 仔細規劃初始設定

![一個 standup-post 的 SKILL.md，其中「Your config」區段會執行一個 shell 指令來讀取 config.json，若檔案不存在則輸出 NOT\_CONFIGURED；指令告訴 Claude 在尚未設定時詢問 Slack 頻道與一份站立會議報告範例，然後儲存答案。](https://claude.dev/media/c24d1f6d68756396e649a2a1ee89dcde197dad5675e9b75cf17099064345486e.png)

*上面這個 skill 的寫法是：如果設定中沒有包含 Slack 頻道，就會提示使用者提供。*

有些 skills 可能需要使用者提供上下文來完成設定。例如，如果你要製作一個將站立會議報告發布到 Slack 的 skill，你可能會希望 Claude 詢問要發布到哪個 Slack 頻道。

一個不錯的做法，是像上面的範例那樣，將這些設定資訊儲存在 skill 目錄中的 config.json 檔案裡。如果尚未完成設定，agent 就可以向使用者詢問相關資訊。

如果你希望 agent 呈現結構化的多選題，可以指示 Claude 使用 AskUserQuestion 工具。

### 描述是寫給模型看的，不是寫給人看的

當 Claude Code 啟動一個 session 時，它會建立一份清單，列出每個可用的 skill 及其描述。Claude 就是掃描這份清單來判斷「有沒有適合這個請求的 skill？」這代表 description 欄位並不是摘要，而是[關於何時該觸發這個 skill 的描述](https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills)。

![babysit-pr 的兩種 SKILL.md 描述。左：「一個用於在整個開發生命週期中監控 pull request 狀態的全方位工具。」右：「監控 PR 直到合併為止。在出現『babysit』、『watch CI』、『make sure this lands』時觸發。」](https://claude.dev/media/1debbf1fd04f39bcfeb62bcb458574268414bd0f519c4390d708bbac8f1b724e.png)

*在描述中加入 skill 的觸發詞（例如「babysit」）會很有幫助。*

### 幫助 Claude 記住事情

![一個 \~/.claude/standups.log 檔案，內含連續三天標有日期的項目；其中新手引導重新設計的討論脈絡在各天的項目中都被標示出來。](https://claude.dev/media/829d6345a17c88a8eb51d616918194402492d1afaba783b00e8b5fdf06b89edf.png)

*這個文字記錄檔幫助 Claude 記住過去的事件，例如審查 Sarah 的 auth PR。*

有些 skills 可以透過在其中儲存資料，來具備某種形式的記憶。你可以用很簡單的方式儲存資料，例如僅供附加的文字記錄檔或 JSON 檔案，也可以用複雜如 SQLite 資料庫的方式。

例如，一個 `standup-post` skill 可以保留一份 standups.log，記錄它寫過的每一篇貼文；這樣下次你執行它時，Claude 會讀取自己的歷史紀錄，並能判斷從昨天到現在有哪些變化。

你可以使用環境變數 `${CLAUDE_PLUGIN_DATA}` 取得一個穩定的目錄來儲存資料，關於在 skills 中持久化資料的更多資訊請見：<https://code.claude.com/docs/en/plugins-reference#persistent-data-directory>。

### 儲存腳本並產生程式碼

你能給 Claude 最強大的工具之一就是程式碼。提供 Claude 腳本與函式庫，能讓 Claude 把它的回合花在組合上，決定下一步該做什麼，而不是重新建構樣板程式碼。

例如，在你的 `data-science` skill 中，你可能有一個從事件來源擷取資料的函式庫。為了讓 Claude 進行複雜的分析，你可以提供它一組像這樣的輔助函式：

![lib/signups.py，內有三個輔助函式 fetch、by\_referrer 與 by\_landing\_page，其 docstring 記錄了資料上的陷阱，例如 user\_id 在註冊完成之前都是 null。](https://claude.dev/media/9306b89148d50e676d639a58b675a7461b8df96079f41db272558651be023f5f.png)

*提供 Claude 一個小型的輔助函式庫，並將陷阱寫進 docstring 中。*

接著，Claude 就可以即時產生腳本來組合這些功能，針對像「星期二發生了什麼事？」這樣的提示進行更進階的分析。

![由 Claude 產生的 investigate.py，匯入這些輔助函式，依推薦來源與到達頁面比較星期一與星期二的註冊數，並得出首頁在星期二出了問題的結論。](https://claude.dev/media/58c7ef840b2a94594f712995ad204a05360a28f0a02c74931a5c238c11426fa5.png)

*Claude 將這些輔助函式組合成一次性腳本，來回答眼前的問題。*

### 使用隨需 hooks

Skills 可以包含只在該 skill 被呼叫時才啟用、且只在該 session 期間有效的 hooks。這適合用於那些主張較強烈、你不會想一直執行，但有時極為有用的 hooks。

例如：

- **`/careful`** — 透過 Bash 上的 PreToolUse matcher 封鎖 rm -rf、DROP TABLE、force-push、kubectl delete。你只會在知道自己正在動到正式環境時才需要它——如果一直開著，會把你逼瘋。
- **`/freeze`** — 封鎖任何不在特定目錄中的 Edit/Write。在除錯時很有用：「我想加上日誌，但我老是不小心『修正』了不相關的程式碼。」

## 散布 skills

Skills 最大的好處之一，就是你可以與團隊的其他成員分享。

你可以透過兩種方式與他人分享 skills：

- 將你的 skills 簽入儲存庫（放在 `./.claude/skills` 之下）
- 製作一個 **plugin**，並建立一個 Claude Code Plugin marketplace，讓使用者可以上傳與安裝 plugins（詳情請閱讀此處的[文件](https://code.claude.com/docs/en/plugin-marketplaces)）

對於在相對較少儲存庫中協作的小型團隊來說，將 skills 簽入儲存庫的效果很好。但每個簽入的 skill 也會為模型的上下文增加一點負擔。隨著規模擴大，內部 plugin marketplace 能讓你散布 skills，並由團隊自行決定要安裝哪些，同時還能納入設定流程。

## 管理 skills marketplace

你要如何決定哪些 skills 可以進入 marketplace？大家又該如何提交？

在 Anthropic，我們沒有一個負責決定的中央團隊；相反地，我們試著以自然發展的方式找出最有用的 skills。如果有人有一個想讓大家試用的 skill，可以把它上傳到 GitHub 的 sandbox 資料夾，並在 Slack 或其他論壇中引導大家去看。

一旦某個 skill 獲得了足夠的關注（由 skill 擁有者自行判斷），他們就可以提交 PR，將它移入 marketplace。

## 組合 skills

你可能會想讓 skills 彼此相依。例如，你可能有一個負責上傳檔案的檔案上傳 skill，以及一個製作 CSV 並將其上傳的 CSV 產生 skill。這類相依性管理目前尚未原生內建於 marketplace 或 skills 中，但你只要以名稱引用其他 skills，模型就會在它們已安裝的情況下呼叫它們。

## 衡量 skills

為了了解某個 skill 的表現如何，我們使用一個 PreToolUse hook，讓我們能在公司內部記錄 skill 的使用情況（[範例程式碼在此](https://gist.github.com/ThariqS/24defad423d701746e23dc19aace4de5)）。這代表我們可以找出受歡迎的 skills，或是觸發次數低於我們預期的 skills。

## 開始使用

Skills 的最佳實務仍在持續演進。我們大多數最好的 skills，一開始都只有幾行文字和一個陷阱，之後隨著 Claude 遇到新的邊界案例，大家不斷補充內容，才變得越來越好。

了解 skills 最好的方式，就是動手開始、進行實驗，看看什麼適合你。

- 查看[我們的 skills 文件](https://code.claude.com/docs/en/skills)
- [尋找可供自訂的範例 skills](https://github.com/anthropics/skills)

*本文由 Thariq Shihipar 撰寫，Thariq 是 Anthropic 的 member of technical staff，負責 Claude Code 相關工作。*
