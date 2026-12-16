# 該用哪個 Claude 模型來開發？Fable、Opus、Sonnet 還是 Haiku

該選哪個 Claude 模型、各自的成本，以及如何搭配使用。

- 作者：Addy Osmani（Member of Technical Staff）
- 發布日期：2026-11-09
- 網址：<https://claude.dev/blog/which-claude-model-should-you-build-with/>

---

目前的 Claude 產品線有四個正式推出的模型：Claude Haiku 5.5、Claude Sonnet 5.5、Claude Opus 5.5 與 Claude Fable 5.2。Claude Mythos 5.2 則是我們在網路安全與生命科學研究方面能力最強的模型，需透過我們的驗證計畫取得。

如果你在 Claude Platform 上開發，或使用 [Claude Code](https://claude.com/product/claude-code) 工作，可能會想知道常見的任務該用哪個模型。本文將協助你回答這個問題，並說明如何思考其中的取捨。

[影片：同一張巷弄照片，分別由 Claude Haiku 5.5、Sonnet 5.5、Opus 5.5 與 Fable 5.2 以程式碼繪製。每張圖都是模型自己寫的 Python 程式，呼叫的繪圖引擎也是模型自己寫的，畫面從第一個圖層一路呈現到完成。示範：Lance Martin。](https://claude.dev/media/c5d7df0a1f47ff734b6d8c6e050bbb99217ca37684b34f154e6939b14c06c99d.mp4) — 一張夜間窄巷的照片，旁邊是 Haiku 5.5、Sonnet 5.5、Opus 5.5 與 Fable 5.2 以程式碼繪製的四個版本，各自從第一個圖層逐步堆疊到完成。

## 重點摘要

簡單來說，大多數工作都應該從 Opus 5.5 開始，並使用其預設的 effort 等級 `medium`。

它會成為 Claude Code 的預設模型是有原因的。它每個輸入與輸出 token 的價格都只有 Fable 5.2 的一半，也是我們建議多數程式開發與知識工作優先採用的模型。

接著再依情況調整：

- 範圍明確的日常工作，可以往下改用 Sonnet 5.5，例如修正 bug，或依照規格開發功能。不過，有明確的規格並不代表就該用 Sonnet。遷移或效能最佳化的規格可能很明確，但難度仍高到值得使用 Opus 5.5，若是大型遷移或最佳化，則可用 Fable 5.2。
- 最簡單的大量工作，可以再往下改用 Haiku 5.5，例如分類、路由與擷取。Haiku 5.5 也很適合用在 subagent 上，負責處理較大模型的附帶任務。
- 程式開發、金融與科學領域中最困難的技術專案，則往上改用 Claude Fable 5.2。當 Opus 5.5 在 `high` 仍力有未逮，或需要[長時間無人值守執行](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)時，也該往上換。

在更換模型之前，先試著調整 effort 等級。無論是成本還是能力，它都是更精細的調節鈕。超過 `high` 之後，再提高一級 effort 的花費可能就相當於換用更大的模型，因此請用你自己的工作比較兩者。如果你已經超過 `high`，不妨改為測試上一級模型搭配較低的 effort。反過來說，調低一級也可能以更低的費用得到你需要的結果。

當模型需要思考更久、呼叫更多工具，或更仔細檢查自己的工作時，較高的 effort 會有幫助。只是要記得，這也會增加延遲。此外，提高 effort 等級並不會賦予模型原本沒有的知識或技能。若需要這些，你還是得換用更高階的模型。

## 依任務挑選模型

| 任務 | 起始模型 | 起始 effort | 原因 |
| --- | --- | --- | --- |
| 日常工程與除錯、橫跨多個 PR 的功能開發 | Opus 5.5 | `medium`（預設），再到 `high` | 在日常任務上兼顧成本與能力。 |
| 分類、路由、標記與大量擷取 | Haiku 5.5 | `medium`（預設） | 整個模型家族中成本與延遲最低。 |
| 搜尋檔案、讀取記錄或做摘要的 subagent | Haiku 5.5 或 Sonnet 5.5 | 該模型的預設值 | 錯誤答案很容易發現，而且需要判斷的決定本來就由主模型負責。 |
| 聊天與互動式 session | Sonnet 5.5（大量的簡單聊天可用 Haiku 5.5） | `low` 或 `medium` | Sonnet 5.5 速度快，在 `low` 或 `medium` effort 下尤其明顯。 |
| 範圍明確的程式開發，例如修正 bug、功能迭代與規格驅動的工作 | Sonnet 5.5 | `medium`，較難的任務再到 `high` | 能妥善處理範圍明確的任務，token 價格只有 Opus 5.5 的一半。 |
| 日常文件、簡報與試算表 | Sonnet 5.5 | `high`（預設；在 Claude Code 中為 `medium`） | 迭代快速，而且設計眼光出色。若是複雜的財務模型，或要以大量原始資料彙整成文件，請從 Opus 5.5 開始。 |
| 重複執行的 agent 任務，例如調查、審查或草擬 | Sonnet 5.5 | `medium` | 定義明確、重複執行的任務很少需要更大的模型。 |
| 電腦操作（computer use）與大量仰賴視覺的工作流程 | Opus 5.5 | `medium` | 這類執行是處理大量螢幕截圖與圖片的長時間 agentic loop，正是 Opus 5.5 所擅長的長時間 agentic 工作。 |
| 大型重構與遷移、架構規劃，以及帶領大量 subagent | Fable 5.2 | `medium`，再到 `high`（API 預設為 `high`） | 它是 Anthropic 在技術領域能力最強的正式推出模型。 |
| 深度研究，以及科學或量化分析 | Fable 5.2 | `medium`，再到 `high`（API 預設為 `high`） | 專為程式開發、金融與科學領域中最困難的技術專案打造。 |
| 還不確定 | Opus 5.5 | `medium`（預設） | Claude Code 在 Pro、Max、Ultra、Team、Enterprise 與 Anthropic API 上都預設使用它，平台文件也建議以它為起點。 |

## 四個模型並列比較

| | Haiku 5.5 | Sonnet 5.5 | Opus 5.5 | Fable 5.2 |
| --- | --- | --- | --- | --- |
| **適用情境** | 大量且對成本敏感的任務 | 快速而能幹地協助範圍明確的任務 | 我們處理複雜程式開發與知識工作的日常主力 | 最具企圖心、開放式的技術工作 |
| **相對延遲** | 最快 | 快 | 中等 | 中等 |
| **輸入／輸出，每百萬 token** | 100K token 以內的提示詞為 $0.10 / $0.50，超過 100K 為 $0.50 / $2.50 | $2 / $10 | $4 / $20 | $8 / $40 |
| **快取讀取，每百萬 token** | 100K 以內 $0.01，超過 100K 為 $0.05 | $0.10 | $0.20 | $0.20 |
| **Context window** | 1M token | 1M token | 1M token | 1M token |
| **最大輸出** | 128K token | 128K token | 128K token | 128K token |
| **API 上的思考功能** | 自適應，預設開啟，可以關閉 | 自適應，預設開啟；`between_tools` 會略過一開始的思考 | 自適應，永遠開啟 | 自適應，永遠開啟 |
| **API 上的預設 effort**（Claude Code 可能不同；`/effort status` 會顯示你的設定） | `medium` | `high`（在 Claude Code 中為 `medium`） | `medium` | `high`（在 Claude Code 中為 `medium`） |
| **Fast mode** | 否 | 否 | 是 | 是 |

價格為 Claude API 定價。基準測試結果請參閱 [Fable 5.2 頁面](https://www.anthropic.com/claude/fable)。

[影片：Claude Fable 5.2、Opus 5.5、Sonnet 5.5 與 Haiku 5.5 各自打造同一個作品集網站，並排呈現。示範：Addy Osmani。](https://claude.dev/media/fbb65d6e837fa666cd299a517960de215dab52aaf70d4a59f654d8164383d4c7.mp4) — 由 Fable 5.2、Opus 5.5、Sonnet 5.5 與 Haiku 5.5 打造的四個作品集網站並排呈現。

## 各項取捨

在模型之間做選擇，就是在做取捨。舉例來說，選擇較大的模型，就是選擇能力而犧牲延遲。以下是需要仔細思考的主要取捨。

### 能力與每項完成任務的成本

一般而言，較大的模型每個 token 的成本較高，能力也較強，但若以任務為單位來看，成本與能力之間的取捨並非總是如此。

每個 token 的價格較高，不一定代表每項任務的成本較高，也不一定代表結果更好。如同我們在 [Spending your effort](https://claude.dev/blog/spending-your-effort/) 中所展示的，在 Anthropic 執行的 Terminal-Bench 3.0 中，前一代 Fable（5.1）在 `max` 的得分為 58.0%，而 Opus 5.5 在 `high` 只用了一半的 token，就拿到 58.9%。

在最困難的工作上，價格差距可能會消失。在 FrontierCode 2.0 上，Fable 5.2 在 `high` 的得分與 Opus 5.5 在 `max` 大致相當（45.3% 對 45.5%），每項任務的成本卻只有大約一半。因此，遇到困難的任務時，在把 Opus 5.5 調到 `high` 以上之前，先測試 Fable 5.2。至於日常工作，仍應從 Opus 5.5 的 `medium` 開始。基準測試結果請參閱[發布文章](https://www.anthropic.com/claude-fable-and-mythos-5-2)。

不過，Claude Platform 的[成本與智慧表現量測](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)也顯示了小型模型的極限。這類模型通常在輸出可供檢查的大量工作上表現良好，較不適合長時間的 agentic loop。

比較兩個模型時，除了典型任務之外，也要計算你的任務集中最困難任務的成本，因為大部分的花費都落在最困難的任務上。在一項包含 20 道題目的搜尋基準測試中，其中兩題就占了 43% 的花費。

[影片：Fable 5.2 展示遊戲引擎如何建構世界。它以十六種風格繪製同一個 3D 場景，從線框、像素藝術到光線追蹤，並標示每一種技術。示範：Dan Fein。](https://claude.dev/media/256138a2f0c93acabc4e4c891626530d7df56bf9eca51b6a9b92b100b7af3ccd.mp4) — 一個 3D 湖畔場景以十六種算繪風格重新繪製，從線框、像素藝術到光線追蹤。

### 延遲與準確度

較快的配置會更早完成，但也可能遺漏更多東西。在選擇模型與 effort 等級之前，先想清楚使用者能等多久。如果有人正等著回覆，請從 Sonnet 5.5 的 `low` 或 `medium` 開始。

新一代模型往往比前一代更快。Fable 5.2 產生輸出的速度比 Fable 5.1 最多快 30%。Sonnet 5.5 的執行速度比 Sonnet 5 快 30%。

Effort 等級與延遲大致相關。請判斷所提升的準確度是否值得額外的延遲。舉例來說，在 SWE-bench Pro 上，Opus 5.5 在 `medium` 的得分比 `high` effort 設定低約 2.5 分，成本則約為其 70%。在 `low` 時得分低約 8 分，成本約為三分之一。在 `xhigh` 時得分高約 1.4 分，成本則是 `high` 的 2.5 倍。

相較於調整 effort 等級，提供自我驗證的方法往往更具成本效益，增加的延遲也更少。當模型不足以勝任某項任務時，請依序採取以下步驟：

1. 確認模型能夠[驗證自己的工作](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)，例如透過測試、建置，或呼叫端點的指令碼。
2. 將 effort 提高一級。
3. 換用上一級模型，並從比原本較小模型所用更低的 effort 等級開始。

如果你能自動檢查結果，可以先以低等級執行所有任務，再只針對失敗的任務以高等級重新執行。在同一個 SWE-bench Pro 子集上，Opus 5.5 先以 `low` 執行、失敗者再以 `high` 重跑，通過了約 97% 的任務，每項約 $0.17；相較之下，所有任務都以 `high` 執行時，通過率為 95.3%，每項 $0.29。

如果你需要同一個模型更快回覆，可以付費換取速度，而不必放棄能力。在 Claude API 上，Opus 5.5 與 Fable 5.2 都提供 [fast mode](https://platform.claude.com/docs/en/build-with-claude/fast-mode)，以較高的價格提供更快的輸出速度。

### Context 與成本

目前這一代的每個模型都有 1M token 的 context window。大量的 context 能協助模型完成任務，但每一輪都會產生費用，因為每一輪都會重新傳送這些 context。話雖如此，[在長時間執行中，你的大部分輸入都會以快取讀取計費](https://claude.com/blog/claude-opus-5-5-built-for-coding-sessions-that-use-more-context)。

快取讀取方面，Opus 5.5 每百萬 token 收費 $0.20，Sonnet 5.5 收費 $0.10。Fable 5.2 的收費同樣是 $0.20，因此在大量使用快取的長時間執行中，Fable 與 Opus 的差距就只在於未快取的輸入與輸出，而 Fable 在這部分每個 token 的成本是兩倍。

在 [What a task costs on Opus 5.5](https://claude.dev/blog/what-a-task-costs-on-opus-5-5/) 一文中，context 為 150K token 時，一輪的快取讀取成本約為 $0.03。在 20K 時則約為 $0.004。

由此可得出一個重點：主模型越大，精簡的主 context 就越重要。讓昂貴模型的 context 專門用於決策，並把冗長的閱讀工作交給較便宜的 subagent。

Haiku 5.5 是唯一 token 價格會隨提示詞長度變動的模型。100K token 以內的提示詞以較低的級距計費，超過 100K 的提示詞則以五倍費率計費。即使是長提示詞級距，每個 token 的價格仍只有 Sonnet 5.5 的四分之一。因此 Haiku 5.5 在短提示詞上最划算，此時輸入價格只有 Sonnet 5.5 的二十分之一。

當每次呼叫都需要長提示詞時，請以每項完成任務的成本來比較 Haiku 5.5 與 Sonnet 5.5，而不是比較定價。

## 混用模型

[影片：一個專案、四個模型，各自負責一種工作。Claude Fable 5.2 將一家線上商店從 JavaScript 移轉到 TypeScript，Opus 5.5 打造每月訂閱功能。Sonnet 5.5 撰寫商品頁面，Haiku 5.5 則整理客戶訊息。Opus 5.5 會等 Fable 5.2 的新程式碼就緒後，才開始開發自己的功能。示範：Dan Fein。](https://claude.dev/media/c8e9be266023661b9979d9af80bb8bc3e45766be6f55eb6726c788217b64e6d7.mp4) — 由四個模型同時打造的一家線上咖啡店：Fable 5.2 將程式碼遷移到 TypeScript、Opus 5.5 打造訂閱功能、Sonnet 5.5 撰寫商品頁面，Haiku 5.5 整理客戶訊息。

### 在自然的段落點切換

Prompt cache 屬於寫入它的那個模型。在新模型上的第一輪，整段對話都要支付快取寫入的價格。若要縮小這一輪的規模，可以先在 Claude Code 中執行 `/compact`，或帶著一份簡短的書面計畫開啟全新的 session。在 API 上，請以目前工作進度的摘要作為新模型對話的開頭，而不是附上完整的歷史記錄。

每個 thinking block 都會記錄產生它的模型，而每個模型只能讀取其他部分模型的 block。在 Claude API 與 Claude Models on Google Cloud（由 Google 管理）上，Opus 5.5 能讀取 Sonnet 5.5 與 Haiku 5.5 的 thinking block。Sonnet 5.5 能讀取 Haiku 5.5 的。Fable 5.2 能讀取 Opus 5.5、Sonnet 5.5 與 Haiku 5.5 的。在 Claude API 上，Fable 5.1 能讀取 Opus 5.5 的。

往下換一級會失去先前的推理內容，因為模型絕不會讀取比自己高階的模型所產生的 block。其他的切換方式也可能失去這些內容。當新模型無法讀取先前模型的 thinking block 時，API 會捨棄這些 block，而請求仍會成功。新模型接下來就會在沒有那些推理內容的情況下工作。

[Preserved thinking](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking) 列出了所有情況。從 Fable 5.2 切換到任何其他正式推出的模型，都會捨棄它的推理內容。

### 讓 subagent 使用較小的模型

[Subagent 在自己的 context window 中執行](https://claude.com/resources/articles/subagents-in-claude-code)，並交回一份摘要。它的 token 會依照其所用模型的費率計費。在 Claude Code 中，可在 subagent 的定義裡設定 `model: haiku` 或 `model: sonnet`。環境變數 `CLAUDE_CODE_SUBAGENT_MODEL` 則用來設定未指定模型的 subagent 的預設模型。

將以下內容儲存為 `.claude/agents/log-reader.md`：

```markdown
---
name: log-reader
description: Reads test output and logs, and reports each failing case. Use after a test run.
tools: Read, Grep, Glob, Bash
model: haiku
---

Read the logs you're given. For each failure, report the file, the test name and the first error line. Don't edit any files.
```

讓小型模型專門處理容易發現錯誤的工作，例如尋找檔案、執行測試與讀取記錄。程式碼編輯與需要判斷的決定則留給主模型。當小型模型誤讀搜尋結果時，主模型就會開啟錯誤的檔案，並在上面浪費 token。

[影片：觀眾要求加入某個圖層，例如海拔、自行車路線、霧或氣溫。Opus 5.5 負責規劃工作，多個平行執行的 Haiku 5.5 subagent 則在共用地圖上繪製各個部分。氣溫僅供示意，霧也只是意象呈現，並非天氣預報。地圖資料 © OpenStreetMap 貢獻者；海拔資料來自 USGS 3DEP 光達。示範：Lance Martin。](https://claude.dev/media/950d272911f41476f75100a3b79841d819cb624f5a702082e58e46bae75d3557.mp4) — 舊金山 Presidio 的地圖。使用者輸入的海拔、自行車路線、霧與氣溫請求，分別分派給側邊面板中列出的多個 Haiku 5.5 subagent，由它們將各自的部分繪製到地圖上。

在目前版本的 Claude Code 中，內建的 Explore subagent 會使用你 session 的模型執行，而不再一律使用 Haiku。在 Claude API 上，該模型的上限為 Opus。若要壓低探索的成本，請自行定義一個名為 `Explore` 的 subagent，並設定 `model: haiku`。你可以用 `ANTHROPIC_DEFAULT_HAIKU_MODEL` 固定 `haiku` 別名所使用的模型。

在 Anthropic API 上，`haiku` 別名現在會解析為 Haiku 5.5，這需要 Claude Code v2.1.293 或更新版本。在 Amazon Bedrock、Google Cloud、Microsoft Foundry 與 Claude Platform on AWS 上，它仍會解析為 Haiku 4.5。詳情請參閱 Claude Code 的[模型設定](https://code.claude.com/docs/en/model-config)文件。

Claude Code 另外還有 `opusplan` 別名，會在 plan mode 中以 Opus 規劃，再由 Sonnet 執行計畫。這表示你的程式碼編輯會由 Sonnet 負責。上面的建議則正好相反：程式碼編輯留給主模型，較小的模型只負責容易發現錯誤的工作。在把 `opusplan` 設為預設之前，請先用你自己的任務進行量測。

### 將困難的決策上呈給 advisor

[Advisor tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool)（beta）將較快、較便宜的 executor 模型與較強的 advisor 模型配對。Executor 負責執行任務，並可在過程中向 advisor 請求指引。大部分的 token 都以 executor 的費率計費。只有在 advisor 能補足 executor 所缺乏的能力，而且 executor 有主動請求建議時，advisor 才有幫助；而在低 effort 下，executor 較少請求建議。

可能划算的情況：多數輪次都屬例行性質的 agentic 工作。平台的成本指南對此態度保守：在其 advisor 表格的四組配對中，沒有任何一組明顯優於單獨使用 executor，而且只有在 executor 諮詢 advisor 時，advisor 才幫得上忙。請先量測你的 executor 的諮詢率，並確認你的 executor 接受哪些 advisor。舉例來說，Sonnet 5.5 executor 接受 Fable 5.2、Opus 5.5、Opus 5 與 Sonnet 5.5，而 Fable 5.2 executor 只接受 Fable 5.2 或 Mythos 5.2。

效益有限的情況：其中一組配對是在內部程式開發基準測試中，以 `high` 的 Opus 5.5 為 executor，搭配 Fable 5.1 advisor。它的得分為 90.1%，每次嘗試成本 $2.92。這比單獨使用 `high` 的 Opus 5.5 高出 1.7 分，花費卻約為 2.1 倍。這種幅度的提升已接近各次執行之間的雜訊範圍，也大約等於提高 effort 所能換來的效果。

### 將大量工作委派給較便宜的 worker

前面提到的 subagent 負責處理附帶任務，由一個主模型維持整體脈絡。這裡的模式則適用於超出單一 context window 的工作。由頂級模型帶頭，拆分任務，將各個部分平行交給許多較便宜的 worker，再合併交回的結果。在一項針對約 2,200 萬 token 原始碼的內部缺陷搜尋基準測試中，由 Opus 5.5 帶領 Sonnet 5.5 worker（同時最多 25 個），成本比單獨使用預設 effort 的 Opus 5.5 少約三分之一，得分則大致相同。

在 Claude Platform 上，Claude Managed Agents 的 [multiagent orchestration](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration) 提供一個 coordinator agent 與一組 worker。如果工作是一連串相互依賴的步驟，或能放進單一 context window，就不必使用它。在這些情況下，規劃與合併的成本會高於省下的費用。[When to fold subagents into your main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop) 說明了單一 agent loop 何時優於一組 subagent 團隊。

## 遷移前先檢查相容性

選擇模型主要是能力與成本的問題，但你不一定能只改模型名稱，其他什麼都不動。目前的每個模型都支援工具使用與圖片輸入，但在把請求從一個模型移到另一個模型之前，有些差異需要先測試。

- **Fable 5.2 將 preserved thinking 擴展到所有 API 帳號。** 當 Fable 5.2 thinking block 之前的任何內容有所變更時，包括系統提示詞、工具或較早的訊息，API 會以 400 錯誤拒絕請求，除非你選擇啟用捨棄受影響的思考內容。如果你透過 Claude Code、Claude Agent SDK 或 [Claude Managed Agents](https://claude.com/platform/claude-managed-agents) 建立請求，則不需要做任何變更。如果你自己的程式碼會編輯歷史記錄，請維持只附加（append-only）的方式，並在切換前先測試。
- **思考功能。** Opus 5.5 與 Fable 5.2 一律會思考，若請求關閉思考則會傳回錯誤。Sonnet 5.5 預設會思考，而 `between_tools` 會將思考限制在工具呼叫之間的空檔。Haiku 5.5 預設會思考，在 `high` 或更低的 effort 下可以關閉思考。使用上述任何模型時，都請依 `type` 讀取 content block，因為回應可能以 thinking block 開頭。
- **強制使用工具。** 在 Sonnet 5.5、Opus 5.5 與 Fable 5.2 上，將 `tool_choice` 設為 `any` 或 `tool` 會傳回 400 錯誤。請改傳 `auto`，將工具標記為 `strict: true`，並在提示詞中說明何時使用它。
- **電腦操作（computer use）。** 在 Claude API 與 Claude Models on Google Cloud（由 Google 管理）上，Opus 5.5、Sonnet 5.5、Haiku 5.5 與 Fable 5.2 僅透過 `computer_toolset_20260801` 工具集支援電腦操作。
- **從 Haiku 4.5 到 Haiku 5.5。** 將 `budget_tokens` 換成 effort 等級，並移除非預設的 `temperature`、`top_p` 與 `top_k` 值，因為它們會傳回 400 錯誤。`messages` 要以 user 輪次結尾，因為若以 assistant 輪次結尾讓模型接續，同樣會傳回 400 錯誤。
- **安全 fallback。** Opus 5.5、Sonnet 5.5 與 Fable 5.2 會執行安全分類器，最常標記的是網路安全與生物學內容。在 Claude Code 中，被標記的請求可能會改用較舊的模型重新執行，而對話記錄中的通知會告訴你是哪一個模型。Fable 5.2 沿用 Fable 5.1 的 fallback 模型。被標記的網路安全請求會 fallback 到 Opus 4.8，被標記的生物學請求則會 fallback 到 Opus 5。

如果同一個系統會執行多個模型，請依其中最嚴格的模型來建立每個請求：歷史記錄維持只附加、傳送 `tool_choice: auto` 並搭配 strict 工具、依 `type` 讀取 content block，並將提示詞與工具說明寫得夠精確，讓最照字面解讀的模型也能正確理解。如此一來，任一步驟都能往上或往下換一級，而不需要修改程式碼。當路由規則很簡單時，例如每種步驟類型對應一個模型，就讓程式碼來挑選模型，而不是請模型來決定。

## 用你自己的工作來量測

已發表的結果，例如上面的 SWE-bench Pro 與 Terminal-Bench 數據，能幫你選出起始模型。接著，在做出決定之前，請用你自己的任務測試各個候選模型。

1. 抽取一批真實任務作為樣本。為每項任務撰寫結果檢查，例如測試通過、工單結案或資料列數正確。
2. 以兩到三個 effort 等級執行每個候選模型，每次都使用各自獨立的 session，避免各次執行共用快取。從每個回應的 `usage` 欄位記錄每項完成任務的成本。
3. 將得分對花費繪製成圖表。只有在多模型配置勝過圖表上每一個單一模型的資料點時，才保留它。
4. 在正式切換之前，先以 shadow 模式讓勝出者在一部分真實流量上執行。

若要在 Claude Code 中快速檢查，可以從待辦清單中挑一項任務，用 `/model` 分別在兩個模型上執行，再比較 `/usage` 回報的內容。

## 延伸閱讀

- [Building with Claude Sonnet 5.5](https://claude.dev/blog/building-with-claude-sonnet-5-5/) 說明何時該選擇 Sonnet 而非 Opus，以及定價、遷移與調校。
- [Getting the most out of Opus 5.5 in Claude and Claude Code](https://claude.dev/blog/getting-the-most-out-of-opus-5-5/) 說明如何為 Opus 5.5 撰寫提示詞，以及如何引導長時間執行。
- [What a task costs on Opus 5.5](https://claude.dev/blog/what-a-task-costs-on-opus-5-5/) 計算了 effort、模型選擇與 subagent 的成本。
- 在 Claude 部落格上，[為你的使用情境選擇最佳 Claude 模型](https://claude.com/blog/claude-models-explained-choosing-the-best-model-for-your-use-case)與[在 Claude Code 中挑選模型與 effort 等級](https://claude.com/blog/claude-model-and-effort-level-in-claude-code)有更深入的探討。
- 在文件中，請參閱[選擇模型](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)、[成本與智慧表現最佳化](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)、[Effort](https://platform.claude.com/docs/en/build-with-claude/effort)、Claude Code 的[模型設定](https://code.claude.com/docs/en/model-config)與 [subagent](https://code.claude.com/docs/en/sub-agents)。
