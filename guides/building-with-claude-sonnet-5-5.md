# 使用 Claude Sonnet 5.5 進行開發

何時該選 Sonnet 而非 Opus、費用多少，以及如何調校。

- 作者：Addy Osmani（Member of Technical Staff）
- 發布日期：2026-09-28
- 網址：<https://claude.dev/blog/building-with-claude-sonnet-5-5/>

---

Claude Sonnet 5.5 是 Claude 5.5 系列中繼 [Opus 5.5](https://claude.dev/blog/getting-the-most-out-of-opus-5-5/) 之後的第二款模型。它相較 Sonnet 5 有明顯升級，更聰明、更有效率，速度也快了 30%。每 token 的價格維持不變，而由於 Sonnet 5.5 完成同樣工作所需的 token 通常少得多，因此在大多數工作上，費用最多可降低 30%。

[影片：Lance Martin 的「程式碼轉繪畫」示範：每個模型各自撰寫程式碼，重新繪製同一張照片。由左至右：照片、Claude Sonnet 5、Claude Sonnet 5.5 與 Claude Opus 5.5。](https://claude.dev/media/63c0bb81af17992642b05cdd8eb1d21a252a79c897ada4de85aeb93b6afc0aed.mp4) — 兩張分別標示為 Claude Sonnet 5 與 Claude Sonnet 5.5 的空白畫布，隨著各模型所寫的程式碼執行，一筆一筆畫出夕陽下的城市天際線空拍景象，下方各有筆刷引擎呼叫次數的即時計數。影片最後並排呈現四個畫面：照片，接著是 Claude Sonnet 5、Claude Sonnet 5.5 與 Claude Opus 5.5 的畫作。

*感謝 [@jkeatn](https://x.com/jkeatn) 提供程式碼轉繪畫的相關構想，以及 [@IceSolst](https://x.com/IceSolst) 提供參考圖片。*

本指南的主題是如何使用這款模型進行開發。想試用的話，請直接執行以下請求：

```python
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=4096,
    messages=[
        {
            "role": "user",
            "content": "Analyze the trade-offs between microservices and monolithic architectures",
        }
    ],
    output_config={"effort": "medium"},
)

for block in response.content:
    if block.type == "text":
        print(block.text)
```

這個迴圈會依類型讀取每個區塊，因為 Sonnet 5.5 預設會進行思考，回應可能以 `thinking` 區塊開頭，直接讀取 `content[0].text` 的程式碼就會出錯。

## 在 Sonnet 5.5 與 Opus 5.5 之間做選擇

在 Claude 5.5 系列中，Opus 5.5 是為需要審慎判斷的複雜工作而打造。Sonnet 5.5 則適合範圍明確的日常任務，例如修正錯誤和快速迭代功能。它也能製作精美的文件、簡報與試算表，並具備出色的設計眼光。它的速度使其非常適合快速迭代。[Claude Haiku 5.5](https://claude.dev/blog/which-claude-model-should-you-build-with/) 將在未來幾週加入這個系列，用於高用量、低延遲的工作流程。

| 你的工作負載 | 建議起點 |
| --- | --- |
| 範圍明確的日常程式開發：修正錯誤、快速迭代功能、對照需求進行驗證 | Sonnet 5.5 |
| 高用量的日常開發 | Sonnet 5.5 |
| 精美的文件、簡報與試算表，例如單頁摘要、圖表、摘要投影片、文件編修與試算表整理等，設計眼光能派上用場的工作 | Sonnet 5.5 |
| 需要重複執行、定義明確的 agent 任務：調查、審查、撰寫草稿 | Sonnet 5.5 |
| 需要審慎判斷的複雜工作，包括長時程的 agentic coding 與知識工作 | Opus 5.5 |
| 需要最高智慧的最困難問題 | Opus 5.5 |

> 「在 Epic 的早期測試中，Claude Sonnet 5.5 達到了你會期待更高階模型才有的品質標準，在系統設計稽核與資料流審查中都表現穩健。這款新模型能處理數萬行的遊戲玩法系統架構程式碼，維持俐落的回應速度，應付長達數小時的任務，而且不需要那麼鉅細靡遺的提示就能交出成果。」（Daniel Vogel，Epic Games 營運長）

當任務有清楚的規格，也有檢查結果的方法時，最適合使用 Sonnet 5.5。正如[提示指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)所說：「對於最困難的長時程工作，Opus 模型是更好的選擇。」

## 定價

| 每百萬 token | Sonnet 5.5 | Opus 5.5 |
| ---------------------- | ---------- | -------- |
| 輸入 | $2 | $4 |
| 輸出 | $10 | $20 |
| 快取寫入，5 分鐘 | $2.50 | $5 |
| 快取寫入，1 小時 | $4 | $8 |
| 快取讀取 | $0.20 | $0.20 |

Sonnet 5.5 的所有價格，包括批次處理與 Prompt Caching，都與 Sonnet 5 相同，因此替換模型 ID 不會改變你的每 token 費率。僅限美國的推論（`inference_geo: "us"`）費用為標準價格的 1.1 倍。

雖然每 token 的價格不變，但整體帳單會有所變動，因為如前所述，Sonnet 5.5 每項任務使用的 token 通常比 Sonnet 5 少。

請注意，不同的使用介面可能為 Sonnet 設定不同的預設 effort，例如 Claude Platform 上為 high，[Claude Code](https://claude.com/product/claude-code) 中則為 medium。

Sonnet 5.5 採用高解析度影像層級，長邊最高可達 2576 像素，而一張 2000×1500 的圖片所耗用的 token 約為 Sonnet 4.6、Sonnet 4.5 或 Haiku 4.5 的 2.5 倍。如果不需要那麼多細節，請先縮小圖片再傳送。

## 模型詳細資訊

| 項目 | Sonnet 5.5 |
| --- | --- |
| **模型 ID** | 在 Claude API、Claude Platform on AWS、Google Cloud 與 Microsoft Foundry 上為 `claude-sonnet-5-5`；在 Amazon Bedrock 上為 `anthropic.claude-sonnet-5-5` |
| **Context window** | 1M token，原生支援，不需 beta 標頭 |
| **最大輸出** | 128k token；在 Message Batches API 上搭配 `output-300k-2026-03-24` beta 標頭最高可達 300k |
| **知識截止日期** | 2026 年 6 月 |
| **思考** | 預設開啟（adaptive thinking）；`between_tools` 可關閉前置思考 |
| **Effort 等級** | `low`、`medium`、`high`、`xhigh`、`max` |
| **預設 effort** | Claude API 上為 `high`；Claude Code 中為 `medium` |
| **Tokenizer** | 與 Sonnet 5 相同 |
| **可快取提示的最小長度** | 512 token（Sonnet 5 為 1,024） |
| **速率限制** | 與 Sonnet 5 分開計算，預設層級數值相同 |
| **Priority Tier** | 可於 Claude API 使用 |
| **資料保留** | 符合資格的客戶可採用零資料保留 |

Claude API 預設為 `high`，讓你一開始就能獲得優異的結果。請從這裡開始，進行評估，再選擇工作負載所需的 effort 等級。如果你想使用 `xhigh` 或 `max` effort，請記得 Sonnet 5.5 會思考更久，費用也更高。在某些任務上，你可能會失去 Sonnet 的部分實用之處，也就是它在品質、速度與成本之間的平衡。在這種情況下，請考慮使用 Opus 5.5。

## 從 Sonnet 5 遷移

思考功能預設為開啟。如果你先前在關閉思考的情況下執行 Sonnet 5，可以使用 `between_tools` 關閉前置思考。下方的步驟 1 會說明做法。

將模型 ID 改為 `claude-sonnet-5-5`，然後逐一處理五項破壞性變更與一項回應結構的變更。[Sonnet 5.5 遷移指南](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide)對每一項都有完整說明。

Claude Code 也可以替你完成遷移。執行 `/claude-api migrate this project to claude-sonnet-5-5` 即可叫用內建的 [Claude API skill](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/claude-api-skill#migrating-to-a-newer-claude-model)，它會在整個程式碼庫中替換模型 ID，並套用破壞性的參數變更。

### 1. 使用 between_tools 關閉前置思考

在 Sonnet 5.5 上，沒有 `thinking` 欄位的請求會以 adaptive thinking 執行，而 `thinking: {"type": "disabled"}` 會回傳 400 錯誤。請改為傳送新的 `between_tools` 設定。使用 `between_tools` 時，思考只會發生在工具呼叫之間，總回應時間則持平或更快。

```python
# Before: Claude Sonnet 5
client.messages.create(
    model="claude-sonnet-5",
    max_tokens=16000,
    thinking={"type": "disabled"},
    output_config={"effort": "xhigh"},
    messages=[{"role": "user", "content": "..."}],
)

# After: Claude Sonnet 5.5
client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=16000,
    thinking={"type": "between_tools"},
    output_config={"effort": "high"},
    messages=[{"role": "user", "content": "..."}],
)
```

這個範例也將 effort 從 `xhigh` 降為 `high`，因為 `between_tools` 有以下限制：

- `between_tools` 可在 `low`、`medium` 與 `high` effort 下運作。在 `xhigh` 或 `max` 下會回傳 400 錯誤；若要在這些等級執行，請使用 adaptive thinking。
- 它不接受其他欄位。同時傳送 `display`、`budget_tokens` 或 `block_binding` 會回傳 400 錯誤。
- 使用 `between_tools` 時，effort 無法在對話途中變更。若要逐輪調整 effort，請使用 adaptive thinking。
- 模型在工具呼叫之間撰寫的簡短進度更新，仍會以 `thinking` 區塊的形式回傳，並附有摘要文字。請依類型讀取內容區塊，並將這些區塊連同 assistant 該輪的其餘內容原封不動地傳回。若沒有使用工具，回應就只會包含文字。
- 它可在所有提供 Sonnet 5.5 的平台上使用，不需 beta 標頭。如果你的 SDK 版本尚未定義 `between_tools`，請更新 SDK。

如果你用 `between_tools` 關閉了前置思考，對於不使用工具、但需要幾個步驟推演的請求，請改用 adaptive thinking。

### 2. 以 auto 加上 strict 工具取代強制的 tool_choice

類型為 `any` 或 `tool` 的 `tool_choice` 會回傳 400 錯誤，在 token 計數端點上也是如此。請傳送 `auto`，將工具標記為 `strict: true` 使其輸入符合 schema，並在提示中說明何時該使用它：

```python
weather_tool = {
    "name": "get_weather",
    "description": "Get the current weather in a given location",
    "input_schema": {
        "type": "object",
        "properties": {"location": {"type": "string"}},
        "required": ["location"],
        "additionalProperties": False,
    },
    "strict": True,
}

client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1024,
    tools=[weather_tool],
    tool_choice={"type": "auto"},  # was {"type": "tool", "name": "get_weather"}
    messages=[
        {"role": "user", "content": "What's the weather in Paris? Use the get_weather tool."}
    ],
)
```

使用 strict 工具時，每個物件都需要設定 `additionalProperties: false`。

### 3. 讓對話維持僅能附加

Sonnet 5.5 的思考區塊會與模型及對話綁定。Sonnet 5.5 能讀取 Sonnet 5 的思考區塊，因此從 Sonnet 5 切換到 Sonnet 5.5 的對話會保留其推理內容。其他模型都無法讀取 Sonnet 5.5 的區塊。

### 4. 將 computer use 移至工具集

在 Claude API 與 Google Cloud 上，Sonnet 5.5 僅透過 `{"type": "computer_toolset_20260801"}` 支援 computer use；宣告 `computer_20251124` 的請求會回傳 400 錯誤。請從請求中移除 `anthropic-beta: computer-use-2025-11-24` 標頭；在 SDK 中，則移除 `betas` 參數，並透過標準用戶端而非 beta 命名空間呼叫 Messages API。請替換 `tools` 項目，並更新你的 agent 迴圈，以處理成員 `tool_use` 區塊、批次動作，以及結果中的 `toolset_name`。如果你有傳送 `fine-grained-tool-streaming-2025-05-14` beta 標頭，也請一併移除，因為它與工具集項目並用時會回傳 400 錯誤；請改為在每個需要的工具上設定 `eager_input_streaming: true`。Amazon Bedrock 仍接受 `computer_20251124`。

### 5. 檢查你的 advisor 配對

使用 advisor 工具時，Sonnet 5.5 executor 會拒絕以 Opus 4.8、Opus 4.7 與 Sonnet 5 作為 advisor。可接受的 advisor 包括 Opus 5.5、Opus 5 以及 Sonnet 5.5 本身。所有可接受的 advisor 所提供的建議都會以加密形式回傳，即 `advisor_redacted_result` 區塊，因此你的程式碼無法讀取建議的文字內容。

### 6. 從思考區塊讀取工具呼叫之間的文字

這項變更不會造成錯誤，但 UI 可能會不再顯示模型在工具呼叫之間的說明。這些說明若超過一兩句話，就會以進度更新的 `thinking` 區塊回傳，而在預設的 `display` 下，這些區塊是空的。

使用 adaptive thinking 時，請將 `thinking.display` 設為 `"updates"`（beta，需搭配 `thinking-display-updates-2026-08-18` 標頭）或 `"summarized"`，並將每個非空的 `thinking` 區塊呈現在其後的 `tool_use` 區塊之前。使用 `between_tools` 時，不需設定 `display` 就會回傳文字。

Sonnet 5.5 還新增了逐訊息 effort（beta）、對話途中的系統訊息，以及對話途中的工具變更（beta）。如果你是從 Sonnet 4.6 或更早版本，或從 Haiku 4.5 遷移，[遷移指南](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide)為每個起始模型都準備了檢查清單。

## 調校

### 重新執行 effort 掃描測試

Effort 等級已重新校準，因此同一等級產生的思考量與 Sonnet 5 不同，你的舊設定無法直接沿用。除非你的工作負載屬於 agentic 或對延遲敏感，否則請從 `high` 開始。對於 agentic coding 與多步驟工具使用，規格明確的任務請從 `medium` 開始，較困難或較長的任務則提高到 `high`。對於聊天及其他對延遲敏感的工作，請從 `medium` 或 `low` 開始。只有在你的 eval 顯示品質有所提升時，才使用 `xhigh` 或 `max`。

思考會計入 `max_tokens`，因此請預留空間。對於 agentic coding，請將 `max_tokens` 設為 128,000，也就是模型的上限，並以串流方式接收回應。若要減少思考，請降低 effort 等級，因為在系統提示中要求模型少思考，並不能穩定地減少思考量。

### 移除 Sonnet 5 的權宜做法

現有的 Sonnet 5 提示應該不需修改就能有良好表現。如果你的提示中帶有權宜做法，例如拒答引導、工具呼叫重試的墊片程式，或「不要偷懶」之類的語句，請先移除它們並重新執行 eval，再進行其他調校。

### 在低 effort 下要求實際檢查

Sonnet 5.5 通常會先檢查自己的工作，再回報變更已完成，但在 `low` effort 下，它有時會略過能實際驗證該變更的檢查。如果你看到變更被回報為已完成，卻沒有附上測試或建置輸出，提示指南建議在系統提示中加入這段文字：

```text
When you change code that can be run, built, or type-checked, run a real
check that exercises the change before reporting it done: the project's
tests, type-checker, or build, or the changed command itself. A syntax-only
check, or a check command that failed to start, does not count; if all
that is missing is the project's declared dependencies, install them with
its own package manager and lockfile (e.g. npm install, pip
install -r requirements.txt), never via sudo or the system package manager,
unless told not to. Only if no real check can run here, say which one you
did not run and why instead of reporting the change as done.
```

### 使用 thinking.display 顯示進度

不要要求模型在回應中寫出它的推理過程，因為這容易引發 `reasoning_extraction` 拒答。請改為讀取摘要後的思考內容：

```python
thinking={"type": "adaptive", "display": "summarized"}
```

若只需要面向使用者的進度說明，請使用 `display: "updates"`（beta）。如果你希望在可預期的時間點收到更新，例如在第一次工具呼叫前先寫一行說明，並在結尾附上簡短回顧，請在系統提示中說明。

### 快取更多提示內容

可快取提示的最小長度降至 512 token，因此較短的系統提示與工具定義現在也符合條件。快取讀取的費用是輸入價格的十分之一。在請求之間變更頂層 effort 會[使快取失效](https://claude.dev/blog/lessons-from-building-claude-code-prompt-caching-is-everything/)；若要以不同等級執行某一輪，請使用逐訊息 effort（beta），這樣可以保留快取。

## 拒答與備援

在我們的自動化行為稽核中，Sonnet 5.5 在大多數對齊與誠實指標上都優於或持平於 Sonnet 5。它也是第一款具備與我們最強大模型類似之網路安全防護措施的 Sonnet 模型。大多數例行的軟體開發工作不受影響。

遭拒絕的請求會回傳 HTTP 200 與 `stop_reason: "refusal"`，而 `stop_details` 會指出五個類別之一：`cyber`、`bio`、`frontier_llm`、`reasoning_extraction` 或 `general_harms`。伺服器端備援（`fallbacks: "default"`，beta，Claude API）會以 Sonnet 5 重試 `cyber` 與 `frontier_llm` 類別的拒答，但不會重試其他三類。你也可以使用 SDK middleware 或自己的重試機制。

對於正當的資安工作，Cyber Verification Program 即將擴大範圍，納入 Sonnet 5.5。

## 供應情況

Claude Sonnet 5.5 即日起可在下列平台使用。在開發者平台上，請使用以下模型 ID：

- Claude API：`claude-sonnet-5-5`
- Amazon Bedrock：`anthropic.claude-sonnet-5-5`
- Claude Platform on AWS：`claude-sonnet-5-5`
- Google Cloud：`claude-sonnet-5-5`
- Microsoft Foundry：`claude-sonnet-5-5`，僅限 Global Standard 部署

### 在 Claude Code 中

從 Claude Code v2.1.284（Agent SDK for TypeScript v0.3.284 或更新版本）起，`sonnet` 別名在 Claude API 上會解析為 Sonnet 5.5。它預設以 `medium` effort 執行，並原生支援 1M context window。在 Claude Code 中無法關閉 Sonnet 5.5 的思考功能，模型的思考量由 effort 決定。Sonnet 5.5 沒有 fast mode。`default` 模型仍為 Opus 5.5，因此處理範圍明確的任務時，請用 `/model sonnet` 切換。

希望你會喜歡試用 Sonnet 5.5，也一如既往歡迎分享你的意見回饋。
