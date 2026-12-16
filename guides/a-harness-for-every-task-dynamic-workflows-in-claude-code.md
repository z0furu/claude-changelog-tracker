# 為每項任務打造專屬 harness：Claude Code 的動態工作流程

Claude Code 現在可以即時撰寫並調度自己的多代理 harness。本文將說明動態工作流程（dynamic workflows）的運作方式，以及能讓它發揮最大效益的各種模式。

- 作者：Thariq Shihipar 與 Sid Bidasaria（Members of Technical Staff）
- 發布日期：2026-06-02
- 網址：<https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/>

---

上週，我們在 Claude Code 中推出了[動態工作流程](https://code.claude.com/docs/en/workflows)。Claude 現在可以即時撰寫自己的 [harness](https://code.claude.com/docs/en/glossary#agentic-harness)，為手上的任務量身打造。

[Claude Code](https://claude.com/product/claude-code) 預設的 harness 雖然是為寫程式而設計，但對許多其他類型的任務也同樣有用，因為事實證明，許多任務其實都和寫程式很像。不過，有某些類別的任務，我們必須在 Claude Code 之上打造客製化的 harness，才能達到最佳表現，例如 [Research](https://support.claude.com/en/articles/11088861-using-research-on-claude)、[資安分析](https://support.claude.com/en/articles/11932705-automated-security-reviews-in-claude-code)、[agent teams](https://code.claude.com/docs/en/agent-teams) 或 [Code Review](https://code.claude.com/docs/en/code-review)。

工作流程讓你可以在 Claude Code 之上動態建立 harness，使 Claude 能以更原生的方式解決上述所有問題。你也可以把這些工作流程分享給他人並重複使用。

在這篇文章中，我會分享自己初步使用工作流程的經驗與心得，讓你能充分發揮它的優勢。請記住，最佳實務仍在發展中：動態工作流程通常會使用較多 token，最適合用在複雜且高價值的任務上。

## 提示詞範例

在深入技術細節之前，我想先列出幾個提示詞範例，幫助你思考工作流程的各種可能性：

「這個測試大概每跑 50 次會失敗 1 次。設定一個工作流程來重現它。針對這個競爭條件（race）提出幾個互相競爭的理論，在有一個理論經得起證據考驗之前不要停下來。」

「使用工作流程，檢視我最近 50 個 session，從中找出我一再做出的糾正，並把反覆出現的項目轉成 `CLAUDE.md` 規則。」

「使用工作流程深入挖掘 Slack 中 #incidents 過去六個月的內容，找出反覆出現、卻沒有人開過 ticket 的根本原因。」

「拿我的商業計畫書跑一個工作流程，讓不同的代理分別從投資人、客戶和競爭對手的角度把它批得體無完膚。」

「這個資料夾裡有 80 份履歷，使用工作流程針對後端職缺為它們排名，並對前十名再次確認。請使用 AskUserQuestion 工具訪談我，以擬定評分標準。」

「我需要幫這個 CLI 工具取名字。使用工作流程腦力激盪出一堆選項，然後舉辦一場錦標賽選出前 3 名。」

「使用工作流程，把我們的 User model 在所有地方都重新命名為 Account。」

「使用工作流程檢視我的部落格文章草稿，對照程式碼庫驗證每一項技術主張，我不想發布任何錯誤的內容。」

## 動態工作流程如何運作

動態工作流程會執行一個 JavaScript 檔案，其中包含幾個特殊函式，用來協助產生與協調 [subagent](https://code.claude.com/docs/en/sub-agents)：

![agent(prompt, opts) 函式及其選項註解：prompt 是唯一必填的輸入，schema 會回傳經過驗證的 JSON，model 可選擇 opus、sonnet 或 haiku，isolation 為 worktree 或 remote，agentType 用來選擇 subagent。下方的 parallel() 會扇出並等待全部完成；pipeline() 則讓每個項目串流通過每個階段。](https://claude.dev/media/405c8b387ec2cc574e6d48edba5431e02e23e4fca7c31d51184fc9738eaef70b.png)

*工作流程指令碼的三個基本構件：agent() 產生一個 subagent；parallel() 與 pipeline() 則將多個 subagent 組合起來。*

動態工作流程也包含標準的 JavaScript 功能，例如 JSON、Math 和 Array，以協助處理資料。

特別值得知道的是，動態工作流程可以決定代理要使用哪個模型，以及 subagent 是否要在自己的 worktree 中執行，讓 Claude 能夠選擇所需的智慧程度與隔離程度。

如果工作流程被中斷，例如因為使用者操作或關閉終端機，只要恢復 session，工作流程就能從中斷處繼續執行。

## 為什麼要使用動態工作流程

當你要求預設的 Claude Code harness 執行任務時，它必須在同一個 context window 中同時進行規劃與執行。對許多程式開發任務來說，這種做法非常有效，但面對長時間執行、大規模平行、高度結構化及／或對抗性的任務時，就可能會失靈。

這是因為 Claude 在單一 context window 中處理複雜任務的時間越長，就越容易出現以下幾種特定的失敗模式：

- **代理怠惰（Agentic laziness）** 指的是 Claude 在完成特別複雜、包含多個部分的任務之前就停下來，只取得部分進展便宣告工作完成，例如在資安審查的 50 個項目中只處理了 35 個。
- **自我偏好偏誤（Self-preferential bias）** 指的是 Claude 傾向偏好自己的結果或發現，尤其是在被要求依照評分標準驗證或評判這些結果時。
- **目標漂移（Goal drift）** 指的是經過多個回合後，對原始目標的忠實度逐漸流失，尤其是在壓縮（compaction）之後。每一次摘要都會造成資訊損失，像是邊緣案例的需求或「不要做 X」之類的限制等細節，都可能因此遺失。

建立工作流程可以調度多個獨立的 Claude subagent，讓它們各自擁有自己的 context window，以及專注且彼此隔離的目標，藉此對抗上述問題。

## 動態與靜態工作流程的比較

你之前可能曾使用 Claude Agent SDK 或 `claude -p` 建立靜態工作流程，以協調多個 Claude Code 執行個體共同運作。

但由於靜態工作流程必須能應付所有邊緣案例，因此通常比較通用。有了 [Claude Opus 4.8](https://www.anthropic.com/news/claude-opus-4-8) 與動態工作流程，Claude 現在已經夠聰明，能夠針對你的使用情境撰寫量身打造的客製化 harness。

![以兩種方式處理「我們是否應該把結帳服務遷移到新的供應商？」這個問題。靜態 harness 會執行五次網路搜尋、擷取結果、驗證並摘要成一份通用的研究報告。動態工作流程則會閱讀計費程式碼、對照新供應商的文件檢查每項功能、依實際交易量計算價格、安排一位魔鬼代言人提出質疑，最後給出具體的建議。](https://claude.dev/media/fb7abff3846443de3b59b23208f0019bad6eb2555e5dd945594438ce4ee143c1.png)

*靜態 harness 對每個問題都執行相同的步驟；動態工作流程則會依眼前的問題量身塑造。*

## 使用動態工作流程時的實用模式

你只要請 Claude 建立一個動態工作流程，就可以開始使用；也可以使用觸發詞「`ultracode`」，確保 Claude Code 會建立工作流程。

不過，若能對動態工作流程的運作方式建立一套心智模型，將有助於你理解何時該使用它，以及如何透過提示詞引導 Claude。

Claude 在建立工作流程時，可能會使用以下幾種常見模式，並將它們組合在一起：

![以小型圖表呈現的六種工作流程模式：分類後行動、扇出後綜整、對抗式驗證、生成後篩選、錦標賽，以及循環直到完成。](https://claude.dev/media/0a60d2d8c1dbddc23694ead5848908e1f2c9ef9e57ed0fbdbf53a0dc11e9ed16.png)

*Claude 用來組合的六種工作流程模式。*

### 分類後行動（Classify-and-act）

使用分類代理判斷任務類型，再根據任務導向不同的代理或行為。或者，也可以在最後使用分類器來決定輸出。

### 扇出後綜整（Fan-out-and-synthesize）

將一項任務拆分成許多較小的步驟，針對每個步驟執行一個代理，然後綜整這些結果。當小步驟數量眾多，或是每個步驟都能受益於自己乾淨的 context window，以免互相干擾或交叉污染時，這種模式特別有用。綜整步驟是一道屏障（barrier）：它會等待所有扇出的代理完成，再將它們的結構化輸出合併成單一結果。

### 對抗式驗證（Adversarial verification）

針對每個產生的代理，另外執行一個獨立產生的代理，依照評分標準或準則，以對抗的方式驗證其輸出。

### 生成後篩選（Generate-and-filter）

針對某個主題產生多個點子，然後依照評分標準或透過驗證加以篩選、去除重複項目，只回傳品質最高且經過測試的點子。

### 錦標賽（Tournament）

不是把工作分割開來，而是讓代理彼此競爭。產生 N 個代理，讓它們各自以不同的方法嘗試同一項任務。接著由提示詞或模型透過評審代理，以兩兩比較的方式評判結果，直到選出優勝者。

### 循環直到完成（Loop until done）

對於工作量未知的任務，可以循環產生代理，直到符合停止條件為止（沒有新的發現，或是記錄檔中不再出現錯誤），而不是執行固定的次數。

## 使用案例

請發揮創意，思考何時以及如何請 Claude Code 建立動態工作流程。我發現，工作流程有時候對非技術性的工作甚至更有用。

### 遷移與重構

[Bun](https://bun.com/) 就是使用工作流程從 Zig 改寫為 Rust 的。你可以在 [Jarred 的討論串](https://x.com/jarredsumner/status/2060050578026189172)中進一步了解這是如何做到的，或是看看我們如何在數百萬行的程式碼庫中執行 [AI 程式碼遷移](https://claude.com/blog/ai-code-migration)。

關鍵在於將任務拆解成一系列需要處理的步驟，例如呼叫點（callsite）、失敗的測試、模組等。針對每一項修正，在 worktree 中啟動一個 subagent 進行修正，再讓另一個代理以對抗的方式審查，然後合併。可以考慮告訴代理不要使用會耗費大量資源的指令，這樣就能在不耗盡機器資源的情況下，將平行化程度最大化。

### 深度研究

我們在 Claude Code 中發布了一個使用動態工作流程的深度研究 skill（`/deep-research`）。具體來說，它會扇出多個網路搜尋、擷取來源、以對抗的方式驗證其中的主張，並綜整成一份附有引用來源的報告。

但這類研究並不僅限於網路搜尋。例如，你可以請 Claude 根據 Slack 中的脈絡彙整一份狀態報告，或是深入探索程式碼庫，研究某項功能的運作方式。

### 深度驗證

![一份報告流入主張擷取器，再扇出到第 1 至第 N 個主張查核器，每個查核器後方可選擇性地接上一個來源稽核器，最後匯聚成一份經過驗證的報告。](https://claude.dev/media/14981a07d95b7a4f10f6e995e34ea589c6a87836a753f3ffd70047363adb34dd.png)

*深度驗證：每項事實主張由一個查核代理負責，每個查核代理後方可選擇性地配置一個來源稽核器。*

另一方面，如果你有一份報告，想要查核其中引用的每一項事實主張並找出來源，你可以產生一個工作流程，由一個代理找出所有的事實主張，再針對每一項啟動一個 subagent 進行詳細查核。你也可以安排一個驗證代理來檢查負責查找來源的 subagent，確保其來源具有高品質。

### 排序

![1,000 個項目進入對戰表：第一輪將項目兩兩配對，每次比較都使用全新的代理；優勝者在第二輪相遇，最後一次比較決定決賽結果，輸出則是一份排序完成的清單。](https://claude.dev/media/be7b8dc2e6f8a2791efb3c4589fa182f0c90b380bb56d8b41a1f18fc7cb04394.png)

*錦標賽排序：每次比較都使用全新的代理，因此不需要由單一 context 容納全部 1,000 個項目。*

你可能有一份項目清單，想依照某種質性衡量標準來排序，而你相信 Claude Code 擅長評估這種標準，例如：依照 bug 的嚴重程度排序支援 ticket。但如果你試圖在單一提示詞中排序 1000 列以上的資料，品質就會下降，而且 context 也容納不下。你可以改為舉辦一場錦標賽，也就是由兩兩比較代理所組成的 pipeline（比較式判斷比絕對評分更可靠），或是平行進行分桶排名後再合併。每次比較都由各自的代理負責，因此由確定性的迴圈來保存對戰表，只有當下的排序結果會留在 context 中。

### 記憶與規則遵循

![一份新增 142 行、刪除 87 行的 diff 依照五條規則進行檢查，每條規則由一個驗證代理負責。其中兩條規則標記了第 42 行和第 90 行；其餘結果皆無問題。一個懷疑者代理會重新閱讀每個標記，將真正的違規與誤判區分開來，最後只留下經確認的違規。](https://claude.dev/media/fd6d2a8544c5541442fb2df1c24374ff8e2984274cc2bf796fe5e632bfcc400a.png)

*逐條規則審查：每條規則由一個驗證代理在乾淨的 context 中負責，再由懷疑者篩選標記。*

如果你有一組特定規則，發現即使寫進了 `CLAUDE.mds`，Claude 仍會遺漏或難以遵循，可以建立一個工作流程，列出必須由驗證代理檢查的規則清單，每條規則配置一個驗證代理。建立一個具有懷疑者人設的 subagent 來審查這些規則，確保它們合乎要求，將有助於避免過多的誤判。

反過來做也行得通：從你最近的 session 與程式碼審查留言中，挖掘你一再做出的糾正，使用平行代理將它們分群，以對抗的方式驗證每條候選規則（這條規則是否真的能避免一次實際發生的錯誤？），然後將通過考驗的規則提煉回 `CLAUDE.md`。

### 根本原因調查

除錯最有效的方式，是提出數個獨立的假設並加以測試，但如果你只使用一個 context window，Claude 可能會陷入自我偏好偏誤。

工作流程可以從結構上防止這種情況，做法是啟動多個代理，根據互不重疊的證據產生假設。例如，分別由不同的代理處理記錄檔、檔案和資料。接著，每個假設都可以交由一組驗證者與反駁者檢驗。

這不僅適用於程式碼。工作流程也可以用於銷售（為什麼三月的銷售額下滑？）、資料工程（為什麼這個 pipeline 失敗了？），或是任何事後檢討工作。

### 大規模分類處理

![由支援 ticket、bug 回報與使用者意見回饋組成的不受信任待辦清單，進入只有唯讀工具的隔離區，由讀取代理對每個項目進行分類、與已追蹤的項目比對去重，並且只輸出結構化摘要。擁有高權限工具的受信任區內有一個行動代理，會根據摘要採取行動：若可修正則嘗試修正並開 PR，否則上報給人類處理。/loop 會讓它持續執行。](https://claude.dev/media/ebf352766b6bb484729e8a8c08f9a72f918b19f78d02e998fe3384fcf3fd88e3.png)

*先隔離，再行動：讀取代理在沒有任何權限的情況下接觸不受信任的內容；行動代理永遠只會看到它們的摘要。*

每個團隊都有支援佇列、bug 回報，或是其他無法完全由人力處理的待辦清單。

分類處理（triage）工作流程會對每個項目進行分類、與已追蹤的項目比對去重，並採取行動。這可能代表嘗試修正，或是上報給人類使用者處理。

對分類處理工作流程來說，隔離（quarantine）是一種實用的模式。它的做法是禁止讀取不受信任公開內容的代理執行[高權限操作](https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents)，改由負責根據資訊採取行動的代理來執行。

將分類處理工作流程與 /loop 搭配使用，就能讓 Claude 持續執行這項工作。

### 探索與品味

在探索解決方案的不同做法時，工作流程會很有幫助，尤其是設計或命名這類取決於品味、且能受益於評分標準的任務。

試著請 Claude 探索多種解決方案，並提供審查代理一份評分標準，說明好的解決方案應該是什麼樣子。當審查代理認為已經符合標準時，任務就算完成。你也可以根據評分標準，透過錦標賽對解決方案進行排序或選擇。

### 評估（Evals）

你可以針對特定任務執行輕量級評估，做法是在 worktree 中啟動多個獨立的代理，再啟動比較代理，依照評分標準比較並評分各項具體輸出。例如，依照特定標準[評估並改進你所建立的 skill](https://claude.dev/blog/automating-eval-design-and-hillclimbing/)。

### 模型與智慧程度路由

建立一個針對你的任務調校過的分類代理，由它決定要使用哪個模型。當你的任務會涉及大量工具呼叫，而且在執行前先進行研究有助於找出最適合這項工作的模型時，這種做法會很有幫助。

例如，對於「說明 auth 模組如何運作」這項任務，最適合的模型取決於 auth 模組中有多少檔案，以及程式碼庫的樣貌。分類代理可以先進行這項研究，再根據任務的預期複雜度[路由到 Sonnet 或 Opus](https://claude.dev/blog/building-with-claude-sonnet-5-5/)。

## 何時不該使用動態工作流程

工作流程是新的功能。雖然在許多使用案例中，它能創造出超乎預期的成果，但並非每項任務都需要它，而且最後可能會使用明顯更多的 token。

最好能發揮創意運用工作流程，以你過去未曾嘗試的方式拓展 Claude Code 的能力。對於一般的程式開發任務，不妨問問自己：這真的需要更多運算資源嗎？例如，大多數傳統的程式開發任務並不需要由 5 位審查者組成的小組。

同樣的判斷也適用於更上一層的架構層面：[多代理與單一代理](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them)之間的抉擇也遵循類似的邏輯，也就是平行化與專業分工所帶來的效益，必須值得它們的協調成本。

## 建立動態工作流程的訣竅

### 提示詞撰寫

為動態工作流程撰寫詳細的提示詞，並運用我們在上文介紹的特定技巧，能帶來最好的成果。

工作流程並非只適用於大型任務。你可以在提示詞中要求模型使用「quick workflow」（快速工作流程）。例如，你可以針對某項假設建立一個快速的對抗式審查。

### 與 `/goal` 和 `/loop` 搭配使用

使用可重複執行的工作流程時，例如分類處理、研究或驗證，可以搭配 `/loop` 以[固定的間隔執行](https://claude.com/resources/articles/getting-started-with-loops)，並搭配 /goal 設定硬性的完成要求。

### Token 使用預算

你可以為動態工作流程設定明確的 token 使用預算，以限制一項任務使用的 token 數量。你可以在提示詞中指定預算，例如：「use 10k tokens」（使用 10k 個 token），這樣就會設定上限。

### 儲存與分享動態工作流程

你可以在工作流程選單中按下「s」來儲存工作流程。你可以將它們存入 `~/.claude/workflows`，或是透過 skill 散布。

![Claude Code 中的 Dynamic workflows 面板，列出三次執行紀錄及其代理數量、token 總數與持續時間：review-changes（14 個代理、482k 個 token、6 分 12 秒）、find-flaky-tests（6 個代理，仍在執行中）以及 deep-research（22 個代理、1.1M 個 token、11 分 3 秒）。底部按鍵說明：選擇、enter 檢視、s 儲存、esc 關閉。](https://claude.dev/media/c8b4b65c4c43f1d01be880efd0851cdfc50e8bd9c8517a57d16a761ce7d0331a.png)

*動態工作流程面板：按下 s 即可將某次執行儲存為可重複使用的工作流程。*

若要透過 skill 分享工作流程，請將你的 JavaScript 工作流程檔案放進 skill 資料夾，並在 `SKILL.md` 中引用它們。為了保有更多彈性，你可以在提示詞中要求 Claude 將 skill 中的工作流程視為範本，而不是必須一字不差照著執行的指令碼。

![位於 \~/.claude/skills/deep-verify/ 的 skill 資料夾，內含 SKILL.md、verify-claims.workflow.js 與 rubric.md，旁邊則是 SKILL.md 的內容，其中引用 ./verify-claims.workflow.js，以各自獨立的 subagent 查核每項主張。](https://claude.dev/media/d3d1c7dcf59433f5178c509e7510aad3d26c33ab53bddd712a244c00b37e1047.png)

## 探索的新起點

工作流程是擴充 Claude Code 的一種實用新方式。我鼓勵你把它們視為一個起點，探索運用 Claude 協助完成任務的新方法。關於如何善用工作流程，還有許多值得發掘之處。歡迎告訴我你的發現。

*若想了解哪些東西本來就該放進 harness 的相關原則，請參閱我們以 Claude 進行開發的三種* [*harness 設計模式*](https://claude.com/blog/harnessing-claudes-intelligence)*。*

*本文由 Thariq Shihipar 與 Sid Bidasaria 撰寫，兩人皆為 Anthropic 負責 Claude Code 的 Members of Technical Staff。*
