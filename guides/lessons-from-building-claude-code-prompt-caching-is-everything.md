# 打造 Claude Code 的經驗談：Prompt Caching 就是一切

在 Claude Code 中最佳化 Prompt Caching 的最佳實務，包括如何最有效地組織提示詞、使用工具，以及加入壓縮（compaction）機制。

- 作者：Thariq Shihipar（Member of Technical Staff）
- 發布日期：2026-04-30
- 網址：<https://claude.dev/blog/lessons-from-building-claude-code-prompt-caching-is-everything/>

---

工程界常說「快取主宰我周遭的一切」（cache rules everything around me），這條法則對 agent 同樣適用。

像 Claude Code 這類長時間執行的 agent 產品，正是因為有了 [**Prompt Caching**](https://x.com/RLanceMartin/status/2024573404888911886) 才變得可行。它讓我們能重複利用先前往返請求的運算結果，大幅降低延遲與成本。

在 Claude Code，我們整個 harness 都是圍繞著 Prompt Caching 打造的。高 Prompt Caching 命中率不僅能降低成本，也有助於我們為訂閱方案提供更寬鬆的速率限制，因此我們會針對 Prompt Caching 命中率設定警報，一旦過低就宣告為 SEV（重大事故）。

以下是我們在大規模最佳化 Prompt Caching 的過程中學到的經驗（其中許多並不直觀）。

## 為快取安排提示詞的結構

![系統提示詞的配置，由上至下依序為：基礎系統指令與工具（全域快取）、CLAUDE.md 與記憶（依專案快取）、環境變數、MCP 與輸出風格等 session 狀態（依 session 快取），以及每一輪都會增長的訊息。](https://claude.dev/media/8234c2ef7c2f5624440f380ddbd14ca13d87d3c3827148968c1a83a7d86b73f6.png)

*Claude Code 的系統提示詞經過特別編排，讓穩定的部分持續留在快取中，只有對話本身會隨著每一輪增長。*

Prompt Caching 的運作原理是前綴比對（prefix matching）：API 會快取從請求開頭到每個 `cache_control` 中斷點之間的所有內容。這表示內容的排列順序極為重要，你會希望盡可能讓更多請求共用同一段前綴。

提示詞的結構不只影響快取命中，也會影響輸出品質；[提示詞工程的基礎功](https://claude.com/blog/best-practices-for-prompt-engineering)正是這門學問的另一半。

最好的做法是靜態內容在前、動態內容在後。以 [Claude Code](https://claude.com/product/claude-code) 來說，順序如下：

1. **靜態系統提示詞**與工具（全域快取）
2. **CLAUDE.md**（在專案內快取）
3. **Session 情境資訊**（在 session 內快取）
4. **對話訊息**

如此一來，就能讓最多的 session 共享快取命中。

不過，這種做法可能出乎意料地脆弱。我們過去就曾因為各種原因破壞了這個順序，包括：在靜態系統提示詞中放入過於詳細的時間戳記、以非確定性的方式打亂工具定義的順序，以及更新工具的參數（例如 Agent 工具可以呼叫哪些 agent）。

## 用訊息來傳遞更新

有時候，你放在提示詞裡的資訊會過時，例如其中包含時間，或是使用者修改了某個檔案。這時你可能會很想直接更新提示詞，但這麼做會導致快取未命中，最後可能讓使用者付出相當高的成本。

不妨考慮改在 agent 的下一輪透過訊息傳入這些資訊。在 Claude Code 中，我們會在下一則使用者訊息或工具結果裡加入 \<system-reminder> 標籤，把更新後的資訊提供給模型，這有助於保住快取。

## 不要在 session 中途更換模型

提示詞快取是各個模型獨有的，這會讓 Prompt Caching 的成本計算變得相當不直觀。

舉例來說，如果你與 Opus 的對話已經累積到 100k 個 token，這時想問一個相當容易回答的問題，改用 Haiku 其實會比直接讓 Opus 回答更貴，因為我們得為 Haiku 重新建立提示詞快取。

如果你需要切換模型，最好的方式是使用 Subagent。延續上面的例子，你可以部署一個 Subagent，由 Opus 準備一則「交接」訊息，向另一個模型說明需要完成的任務。我們在 Claude Code 的 Explore agent 上就經常這麼做，這些 agent 使用的是 Haiku。

## 絕對不要在 session 中途新增或移除工具

在對話中途變更工具組，是大家最常破壞 Prompt Caching 的原因之一。這麼做看似符合直覺：你應該只提供模型當下需要的工具。但由於工具屬於快取前綴的一部分，新增或移除任何一個工具，都會使整段對話的快取失效。

### 以 Plan Mode 為例：圍繞快取進行設計

[Plan Mode](https://code.claude.com/docs/en/common-workflows) 是圍繞快取限制來設計功能的絕佳範例。直覺的做法會是：當使用者進入 Plan Mode 時，把工具組換成只包含唯讀工具的版本，但這會破壞快取。

我們的做法則是在請求中始終保留*所有*工具，並把 EnterPlanMode 和 ExitPlanMode 本身也做成工具。當使用者開啟 Plan Mode 時，agent 會收到一則系統訊息，說明它目前處於 Plan Mode，以及相關指示：探索程式碼庫、不要編輯檔案，並在計畫完成時呼叫 ExitPlanMode。工具定義從頭到尾都不會改變。

這還帶來一個額外的好處：由於 EnterPlanMode 是模型可以自行呼叫的工具，當模型察覺遇到困難的問題時，就能自主進入 Plan Mode，而且完全不會破壞快取。

### 使用工具搜尋來延後載入，而非移除工具

同樣的原則也適用於我們的[工具搜尋工具](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)（tool search tool）。Claude Code 可能會載入數十個 MCP 工具，若在每次請求中都全部納入，成本會很高；但若在對話中途移除它們，又會破壞快取。

我們的解法是 `defer_loading`。我們不移除工具，而是傳送輕量的 stub（只有工具名稱，並帶有 `defer_loading: true`），讓模型在需要時透過工具搜尋來「發現」它們。只有在模型選取這些工具時，才會載入完整的工具 schema。由於相同的 stub 始終以相同的順序存在，快取前綴就能保持穩定。

你也可以透過我們的 API 使用[工具搜尋工具](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)，以簡化這項工作。

## 在不破壞快取的前提下進行壓縮

![壓縮如何與 Prompt Caching 搭配運作。壓縮前：系統提示詞與工具，加上許多輪對話，context window 幾乎已滿。分叉出的壓縮呼叫重複使用相同的前綴，以十分之一的價格命中快取，並在後方附加「Summarize this conversation」（摘要這段對話），然後回傳約 20k 個 token 的摘要。壓縮後：系統提示詞與工具、一個 compact\_boundary、對話摘要、重新附加的檔案與情境資訊，以及留給新對話的空間。](https://claude.dev/media/75fb66a792d269a2b47976ee5eda71cdd4e8e17aa3fb7ff4049b836113000dfc.png)

*當 context window 填滿時，Claude Code 會分叉出一個使用快取的呼叫來摘要對話，接著以該摘要取代原始訊息，繼續執行。*

[壓縮](https://platform.claude.com/docs/en/build-with-claude/compaction)（compaction）是在 context window 用盡時所進行的處理。我們會摘要到目前為止的對話，並帶著這份摘要繼續一個新的 session。

壓縮與 Prompt Caching 之間的交互作用很容易出錯。要壓縮一段對話，你必須把完整對話傳送給模型，讓它撰寫摘要。最簡單的做法是另外發出一個 API 呼叫，使用專屬的系統提示詞（類似「請摘要這段內容」），而且不附上任何工具，但成本陷阱正是藏在這裡。只有當請求的前綴從開頭起就與已快取的內容逐位元組相符時，Prompt Caching 才會生效。你的主對話是在某一組系統提示詞與工具之下快取的；摘要呼叫卻使用不同的系統提示詞，而且沒有工具，因此兩者的前綴從第一個 token 就已分歧，完全無法套用快取。結果就是，你得為送入的整段對話支付未快取的全額輸入費率；而且對話越長（也就是你越需要壓縮的時候），這一次呼叫就越昂貴。

### 解決方案：快取安全的分叉

執行壓縮時，我們會使用與父對話*完全相同*的系統提示詞、使用者情境資訊、系統情境資訊和工具定義。我們先在前面放入父對話的訊息，再將壓縮提示詞作為一則新的使用者訊息附加在最後。

從 API 的角度來看，這個請求與父對話的最後一次請求幾乎一模一樣：相同的前綴、相同的工具、相同的歷史紀錄，因此可以重複使用已快取的前綴。唯一新增的 token 就只有壓縮提示詞本身。

不過，這也表示我們需要預留一段「壓縮緩衝區」，讓 context window 有足夠的空間容納壓縮訊息與摘要輸出的 token。

壓縮並不容易處理，但幸好你不必親自重新學習這些教訓：我們根據 Claude Code 的經驗，將[壓縮功能](https://platform.claude.com/docs/en/build-with-claude/compaction#prompt-caching)直接內建到 API 中，讓你可以在自己的應用程式中套用這些模式。

## 經驗總結

以下是我們在打造 agent 時，發現對最佳化 Prompt Caching 很有幫助的幾個模式：

1. **Prompt Caching 是前綴比對。**前綴中任何一處的任何變更，都會使其後的所有內容失效。請圍繞這項限制來設計整個系統。只要把順序安排正確，大部分的快取效果就會自然到位。
2. **使用訊息，而不是變更系統提示詞。**你可能會想透過編輯系統提示詞來進入 Plan Mode、更改日期等等，但更好的做法其實是在對話過程中將這些資訊插入訊息。
3. **不要在對話中途更換工具或模型。**使用工具來表達狀態轉換（例如 Plan Mode），而不是變更工具組。延後載入工具，而不是移除工具。
4. **像監控服務正常運作時間一樣監控快取命中率。**我們會針對快取中斷發出警報，並將其視為事故處理。[快取未命中率只要相差幾個百分點](https://claude.dev/blog/what-a-task-costs-on-opus-5-5/)，就可能大幅影響成本與延遲。
5. **分叉作業需要共用父對話的前綴。**如果你需要執行旁支運算（壓縮、摘要、執行 skill），請使用完全相同的快取安全參數，這樣才能在父對話的前綴上命中快取。

Claude Code 從第一天起就是圍繞著 Prompt Caching 打造的；若想在打造 agent 時獲得最佳成果，我們建議你也這麼做。

[*立即開始使用*](https://code.claude.com/docs/en/overview) *Claude Code。*

*本文由 Claude Code 團隊的 Member of Technical Staff Thariq Shihipar 撰寫。*
