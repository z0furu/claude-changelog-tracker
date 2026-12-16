# 為 Claude 5 世代模型設計的 Context Engineering 新規則

針對更先進的模型，我們移除了 Claude Code 超過 80% 的系統提示詞。本文說明如何把我們學到的經驗，應用到你在 Claude Code 與自有 agent 中的 context engineering。

- 作者：Thariq Shihipar（Member of Technical Staff）
- 發布日期：2026-07-24
- 網址：<https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/>

---

我先前寫過文章，介紹如何以最佳方式[對最新世代的 Claude 5 模型下提示詞](https://claude.com/blog/a-field-guide-to-claude-fable-finding-your-unknowns)，以及如何與它們反覆協作，逐步找出你想打造的東西。

但當你傳送訊息給 Claude 時，提示詞只占它所收到 context 的一小部分。你的 context 大多是由系統提示詞、Skills、CLAUDE.md 檔案、記憶以及其他來源組合而成。我們稱之為 [context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)，無論你是使用 Claude Code 還是打造自己的 agent，它都會大幅影響產出的結果。

與提示詞不同，context 會廣泛用於許多請求，因此無法寫得那麼具體。那麼，你要如何為 Claude 撰寫這些通用的提示詞與指引，尤其是在你不知道使用者會輸入什麼提示詞的時候？

隨著 Claude 自身能力不斷演進，這件事可能出乎意料地困難。最近，我們注意到對最新世代 Claude 模型下提示詞的方式有了大幅轉變。針對 Claude Opus 5 與 Claude Fable 5 這類模型，我們移除了 [Claude Code](https://claude.com/product/claude-code) 超過 80% 的系統提示詞，而在我們的程式開發評估中，並未測得任何效能損失。

以下是我們在為這類新模型下提示詞時學到的經驗，以及你可以如何運用這些經驗來更新自己的 context engineering。我們已將這些最佳實務納入 `claude doctor`；在 Claude Code 中使用 `/doctor` 指令，即可將你的 skills 與 CLAUDE.md 檔案調整到合適的規模。

## 為 Claude 鬆綁

整體而言，我們發現自己對 Claude Code 施加了過多限制，這些限制既來自系統提示詞，也來自我們的 CLAUDE.md 檔案與 skills。

舉例來說，當我們閱讀內部使用 Claude Code 的對話紀錄時，會在單一請求中看到好幾則互相矛盾的訊息，例如「視情況留下文件說明」或「**不要**加註解」，因為我們的系統提示詞、skills 與使用者請求彼此衝突。

![一份組合而成的 context，其中包含一行系統提示詞「視情況留下文件說明」、一行 skill 內容「不要加註解」，以及一則使用者請求「讓它跟舊的一樣運作就好」。](https://claude.dev/media/a0c1f3923f1e92004785e35257d3feed5081264767d0a99fa5eb397e2fb6f2e2.png)

一般來說，Claude 能夠解讀使用者的意圖並得出正確答案，但在決定該怎麼做之前，Claude 必須更仔細地思考這些重疊且互相衝突的訊息。

雖然這些限制過去確實是避免最壞情況所必需的，但我們後來發現，[其中許多都可以刪除](https://claude.dev/blog/unhobbling-agent-harnesses/)，改讓模型運用周遭的 context 與自身的判斷力。

此外，Claude Code 現在擁有的工具也多了許多。Claude 過去仰賴 CLAUDE.md 作為記憶、資訊與指引的來源。現在我們有了記憶、artifacts 與 skills，Claude 可以利用它們，以新的方式跨 session 載入與分享 context。

## 過去與現在

有不少過去的 context engineering 最佳實務，如今已成為迷思，包括：

![六條被劃掉的舊規則，各自指向取代它的新做法：給 Claude 規則 → 給 Claude 判斷空間；給 Claude 範例 → 設計介面；把所有內容放在最前面 → 使用漸進式揭露；重複叮嚀 → 簡潔的工具描述；把記憶放在 CLAUDE.md 檔案 → 自動記憶；簡單的規格 → 豐富的參考資料。](https://claude.dev/media/aaa82d5934e084f1e509ac1679c26d0d2338d6c995c1c2f349fc12b8a0fd1a9c.png)

### 過去：給 Claude 規則

### 現在：讓 Claude 運用判斷力

我們最初推出 Claude Code 時，必須確保 Claude 能避開最壞的情況，例如刪除檔案。這代表我們會給出特別強硬的指引，而這些指引未必總是正確。例如，我們過去在系統提示詞中會這樣寫：

*在程式碼中：預設不寫註解。絕不撰寫多段落的 docstring 或多行註解區塊——最多一行簡短說明。除非使用者要求，否則不要建立規劃、決策或分析文件——請根據對話 context 工作，而不是依靠中間檔案。*

但對某一部分的提示詞來說，這項指引會是錯的。以文件說明為例，使用者可能有自己的偏好，或者非常複雜的程式碼中，某些特定部分可能需要多行註解區塊。

儘管如此，對較舊的模型來說，如果沒有這些護欄，Claude 寫出的註解在許多情況下都會不正確，因此我們不得不接受這項取捨。但較新的模型判斷力更好，不需要明確的規則也能妥善處理這些決定。

在新的系統提示詞中，我們這樣寫：*寫出讀起來與周遭程式碼一致的程式碼：比照其註解密度、命名方式與慣用寫法。*

### 過去：給 Claude 範例

### 現在：設計介面

過去，工具使用的首要規則就是提供範例，告訴 Claude 如何使用這些工具。但對於我們最新的模型，我們發現提供範例反而會把它們限制在特定的探索空間裡。

![之前：TodoWrite 工具描述約有 9,100 個字元，內容包含使用時機清單與完整示範範例。之後：一段簡短描述「建立並更新目前 session 的任務清單」，搭配由 pending、in\_progress 與 completed 組成的 status 列舉，以及一條規則：同一時間只能有一項任務處於 in\_progress。](https://claude.dev/media/8bb6f9365532bb8b19443ad00f230444087a452f776232d05045f1c6c63c3de8.png)

與其使用範例，不如多思考工具、腳本與檔案的設計：Claude 有哪些參數可用？如何讓這些參數更具表達力？

例如，在 Todo 工具的例子中，光是把 status 列為 pending、in_progress 與 completed 的列舉值，就已經提示 Claude 該如何使用它。而「只讓一個項目維持在 in_progress」這項指示，則有助於定義我們所要求的行為。

### 過去：把所有內容放在最前面

### 現在：使用漸進式揭露

由於 Claude Code 專注於程式開發，我們的系統提示詞過去包含如何進行程式碼審查與驗證的詳細資訊。這些資訊並非總是需要，但在需要時卻至關重要。

從那之後，Claude Code 已變得非常擅長運用漸進式揭露，也就是在對的時機載入對的 context。例如，我們把驗證與程式碼審查移到各自獨立的 skill 中，讓 Claude Code 可以選擇性地呼叫。

但漸進式揭露不只適用於 skills，我們也將它用在工具上。我們有些工具採用「延遲載入」，也就是 agent 必須先使用 ToolSearch 搜尋這些工具的完整定義，才能使用它們。這讓我們能擁有更多工具（例如我們的 Task 工具），而且在需要用到之前都不會占用 context。

同樣的做法也能應用在你自己的 CLAUDE.md 與 Skill.md 檔案上。一個常見的迷思是，應該把這些檔案當成集中存放處，收錄你*可能*遇到的每一項已知實務，因為 Claude 否則就找不到這些資訊。其實，你可以[考慮建立一個樹狀的檔案結構，在適當的時機載入](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/#use-the-file-system-and-progressive-disclosure)。

### 過去：重複叮嚀

### 現在：簡潔的工具描述

較早期的 Claude 模型有時需要重複的指示，或者比起 context window 開頭的指示，更容易遵循結尾處的指示。這代表我們的系統提示詞有時除了在工具描述中寫有指示，也會在主要系統提示詞中提及這些工具。

我們發現可以刪除這些重複的範例，並將工具的使用指示放在工具描述中，而不是放在系統提示詞裡。

### 過去：把記憶放在 CLAUDE.md 檔案

### 現在：自動記憶

我們過去鼓勵使用者透過 # 快速鍵自動寫入 `CLAUDE.md`，把內容儲存到 Claude 的記憶中。現在則改由 Claude 自動儲存與工作及你本人相關的記憶。

### 過去：簡單的規格

### 現在：豐富的參考資料

在 plan mode 中，Claude Code 一直高度仰賴記載計畫的 markdown 檔案。將這些檔案儲存為計畫，有助於 Claude 在需要時回頭參考。另一項類似的最佳實務，是把規格存放在程式碼庫中，供 Claude 在進行較長期的專案時參考。

但我們發現，Claude 能處理越來越複雜的參考資料。除了簡單的 markdown 檔案，Claude 還可以參考由我們全新 artifacts 功能所建立的 [HTML artifacts](https://claude.dev/blog/using-claude-code-the-unreasonable-effectiveness-of-html/)。

你也可以用程式碼的形式提供參考資料給 Claude。規格也可以是一套詳細的測試套件，或是另一個程式碼庫中可供 Claude 移植的函式。

評分準則（rubric）是另一種形式的參考資料。透過評分準則，Claude 可以使用 [dynamic workflows](https://claude.com/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code)，並啟動採用這些準則的驗證 agent，嘗試驗證成果是否符合你在特定領域的品味（例如，好的 API 設計應該是什麼樣子）。

## 將這些原則應用到你的 context

綜合以上所述，當你組合自己的 context 時，實際上會是什麼樣子？

![以堆疊方式呈現的 context window：最上方是你的提示詞，接著是參考資料，例如以 @ 提及的檔案、規格、mockup、程式碼庫與 artifacts，再來是系統提示詞、CLAUDE.md 檔案、skills 與記憶。](https://claude.dev/media/6c6b396594b664244e31fe5ba0c37619accc4777be823e699906c7a641dfcc60.png)

### 系統提示詞

系統提示詞與產品情境緊密相關。它會告訴 Claude 自己正在哪個產品中運作，以及正在做什麼。就 Claude Code 而言，你大概永遠不會修改它；但如果你正在[打造自己的 agent harness](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)，這就是你應該投入大量時間的地方。

### CLAUDE.md

讓你的 CLAUDE.md 保持輕量，簡短描述 repo 的用途即可，並將大部分 token 用在說明程式碼庫中容易踩到的陷阱。例如，你的程式碼組織方式可能是把型別全部放在單一的大型檔案中，而不放在其他任何地方。避免陳述那些「顯而易見」、Claude 只要查看你的檔案系統或 repo 就應該知道的事情。

請大量運用漸進式揭露。例如，如果你有好幾項關於如何驗證工作成果的獨特指示，可以建立一個驗證 skill，並在 CLAUDE.md 中引用它。

### Skills

請把 [skills 視為輕量的指南](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/)，讓 Claude 在需要時能找到資訊。除了極為重要的領域之外，避免讓它們受到過多限制。

對於較長的 skill，請盡可能運用漸進式揭露，將內容拆分成多個檔案。

當 skills 記錄的是你、你的團隊或產品所特有的觀點、知識或最佳實務時，效果最好。

### 參考資料

你可以用 @ 提及檔案，將它們納入作為參考資料。參考資料讓 Claude 能夠查閱與目前計畫相關的深入資訊。

這些參考資料可能是規格檔案、mockup，甚至是整個程式碼庫。一般而言，你應該優先選擇以程式碼形式呈現的檔案，因為它能以 Claude 非常熟悉的語言，提供清楚且高保真的指示。例如，設計的 HTML mockup 通常會比設計的文字描述或螢幕截圖帶來更好的結果。

## 試著簡化

在你的系統提示詞、skills 與 CLAUDE.md 檔案中，你可能也需要像我們一樣進行簡化。我們推出了名為 `claude doctor` 的新指令，它也能協助你自動完成這項工作。若想進一步了解如何針對更先進的模型下提示詞，請參閱我們的 [Fable 實戰指南](https://claude.com/blog/a-field-guide-to-claude-fable-finding-your-unknowns)。

*本文由 Anthropic 的 Member of Technical Staff Thariq Shihipar 撰寫。*
