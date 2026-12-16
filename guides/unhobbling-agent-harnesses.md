# 為 Agent Harness 鬆綁

應避免的常見反模式。

- 作者：Lance Martin（Member of Technical Staff）
- 發布日期：2026-12-08
- 網址：<https://claude.dev/blog/unhobbling-agent-harnesses/>

---

Agent Harness 需要在「*增加結構*」與「*別擋 Claude 的路*」之間取得平衡。

Harness 工程經常需要*增加結構*，例如加入規範性的指示，藉此彌補模型的限制，或修正觀察到的 agent 失敗情形。但隨著 Claude 的能力越來越強，移除不再有幫助的結構、*別擋 Claude 的路*，就變得十分重要（圖 1）。

本文指出幾種會綁手綁腳、拖累前沿模型的 harness 反模式。我們也在 [claude-api skill](https://github.com/anthropics/skills/tree/main/skills/claude-api) 中分享了兩個指令：[harness-audit 與 prompt-audit](https://claude.dev/blog/unhobbling-agent-harnesses/#applying-this-guidance)，協助你找出並修正這些反模式。

[影片：harness 結構「恰到好處」的區間會隨模型而改變。](https://claude.dev/media/ed673d996eff9552dbc1d0c6153c8fd47d3117c597fa7895be4d9cc88924e1a7.mp4) — 效能與 harness 結構多寡的概念關係圖。相較於早期模型，新模型的曲線峰值更高，且出現在結構更少的位置，因此對早期模型恰到好處的 harness，如今對新模型來說反而限制過多。

## 修補 Claude 早已不存在的缺口

Claude 在檢查自身工作成果與處理長時程任務方面都已進步，這也讓昨日的最佳實務變成今日的反模式。以下這些修補手法，如今往往只會增加成本，卻無法帶來任何效能提升。

### 驗證儀式

早期的 Claude 模型[會在未經檢查的情況下就宣稱工作已完成](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)。為了解決這個問題，harness 以規範性指示的形式增加結構，例如「再次檢查你的工作成果」。

從 Opus 5 推出開始，更先進的模型不需要求就會自行檢查工作成果。我們現在已在文件中建議[移除這類驗證儀式指示](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5#task-scope-and-over-verification)。

為了展示其負面影響，我們在一個簡易的客服基準測試中使用了驗證儀式。當我們注入一項儀式，要求 Claude Opus 5.5 在任何退款或升級處理之後再次查詢訂單時，不必要的查詢使成本增加約 23%，效能卻沒有任何提升（圖 2）。

![一個 agent 迴圈，提示詞中的一行「再次檢查」指示導致多出一次重複的訂單查詢。長條圖顯示每張工單的成本上升 23%，從沒有該儀式時的 1.59¢ 增加到有該儀式時的 1.95¢。](https://claude.dev/media/fbc53c0bfb80918044c8b98c55bfa81508b3c8929aa96e10f5ab575d0bac8a46.png)

*在客服基準測試中，一項要求 agent 在任何退款或升級處理後再次查詢訂單的驗證儀式，使全部 44 張工單的每張平均成本上升約 23%。*

### 多餘的審查步驟

早期的 Claude 模型在長時程任務上較不可靠。要緩解這個問題，可以在 harness 中增加結構，例如提示 Claude 審查*中間*動作或工作階段，藉此引導它的下一個決策。舉例來說，使用 Claude Opus 4.5 打造遊戲製作工具時，[我們加入了一個評估 agent](https://www.anthropic.com/engineering/harness-design-long-running-apps)，在每個建置階段之後測試應用程式。

到了 Claude Opus 4.6，我們將這個評估器從中間的建置階段移出，改為只對最終應用程式進行一次完工檢查。現在，你可以使用 harness 功能來執行這些最終完工檢查，例如 Claude Code 中的 [`/goal`](https://code.claude.com/docs/en/goal)，以及 Claude Managed Agents（beta）中的[動態工作流程](https://platform.claude.com/docs/en/managed-agents/workflow-runs)。

在我們的客服基準測試中，一個會檢查每次工具呼叫的審查者使每張工單的成本上升約 89%，而且沒有提升準確率（圖 3）。

![一個 agent 迴圈，審查模型會在每次工具呼叫送達工具之前進行檢查。長條圖顯示每張工單的成本上升 89%，從沒有審查者時的 1.81¢ 增加到有審查者時的 3.42¢。](https://claude.dev/media/4ffaa369fd941d892651004b70f10d8c18b522f423e166ba43e8d024b20b9266.png)

*在我們的客服基準測試中，使用審查模型檢查每次工具呼叫，使每張工單的平均成本比基準 harness 高出約 89%。*

### 推理鷹架

在內建思考功能出現之前，Claude 只能在可見的輸出中進行推理。Harness 因此增加結構，要求 Claude 把思考過程說出來，或在特定的 `<brainstorm>` 標籤中進行腦力激盪。後來，harness 也可以使用專用的[「think」工具](https://www.anthropic.com/engineering/claude-think-tool)，讓 Claude 能在工具呼叫之間思考。

從 Claude 4 模型開始，[交錯思考（interleaved thinking）](https://platform.claude.com/docs/en/build-with-claude/extended-thinking)讓 Claude 原生就能在工具呼叫之間進行推理，專用的 think 工具在大多數情況下已不再必要。使用 [Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5) 時，要求 Claude 寫出推理過程的指示甚至可能導致請求遭到拒絕。

## 告訴 Claude 如何解決問題

結構可以規定 Claude 解決問題的方式，但如今 Claude 往往能自行找到更好的解法（圖 4）。

[影片：harness 若指定解決問題的特定方式，可能會限制 Claude](https://claude.dev/media/be194e02c6999b9f745be927c743ef70c5516f51234b81de6518c56cbce82017.mp4) — 一個 agent 迴圈，其工具呼叫上有一個「固定步驟」方框。旁邊有一條冗長的五步驟路線，以及 Claude 較短的兩步驟路徑，兩者都從「開始」通往「完成」。

### 固定的流程指引

早期的 Claude 模型經常需要有人指引如何執行任務。Harness 以程式碼的形式加入這種結構，例如步驟順序固定的[工作流程](https://www.anthropic.com/research/building-effective-agents)，或是以規則的形式加入。在我們的遊戲製作工具中，Claude Opus 4.5 需要[將漫長的建置工作拆分為多個 sprint](https://www.anthropic.com/engineering/harness-design-long-running-apps) 才能保持連貫，而 Claude Code 則使用規則來防止刪除檔案之類的錯誤。

針對 Claude Opus 5 與 Claude Fable 5 等模型，Claude Code 移除了[超過 80% 的系統提示詞](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)，其中包括許多固定規則，而在程式設計評估中並未出現可測得的退步。這項改變將判斷權從提示詞移交給 Claude。

舉例來說，舊版 Claude Code 系統提示詞要求 Claude 預設避免撰寫註解。這項規則是事先決定的，因此對於含有詳細 docstring 的程式碼庫來說，可能並不正確。取而代之的提示詞則要求 Claude 配合周圍程式碼的「註解密度、命名與慣用寫法」，讓 Claude 根據程式碼庫的脈絡自行決定。

我們對[費馬最後定理](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)（FLT）進行的形式化工作也呈現出類似的轉變。在我們的[第一次形式化](https://www.anthropic.com/research/formalizing-fermats-last-theorem)中，agent 在早期的幾次嘗試裡都失去了對專案的掌握。我們透過改用 Prove2Me 來增加結構，這個平台會規範 agent 如何拆分與追蹤工作。隨後，一個能力大致相當於 Claude Fable 5.1 的內部研究模型完成了證明。在[後來的一次執行](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)中，我們以 git 和 SQL 資料庫等通用工具取代 Prove2Me，並由早期版本的 Fable 5.2 自行選擇如何協調團隊（圖 5）。這個團隊以先前證明的部分內容為起點，不僅更快完成，輸出 token 用量也只有三分之一。

[影片：在 FLT 的形式化工作中，我們給了 Claude 一個資料庫，但沒有告訴它該如何使用。主導 agent 建立了資料表，供 1,000 個 agent 組成的團隊寫入（紅色）與讀取（綠色）。](https://claude.dev/media/996a30494cb2f3ede1c24e67fe2c93f6e9129a71e844fe732131edd6a2acaf38.mp4) — 一次 30 小時執行過程的動畫。資料庫一開始是空的。主導 agent 建立了名為 announce、assign、notes、subtasks 與 landed 的資料表，其他資料表隨後陸續出現。由 1,000 個 agent 組成的團隊會寫入這些資料表，以從團隊向下延伸至各資料表的紅線表示；團隊也會從中讀取，以從各資料表向下延伸至同一團隊的綠線表示。到第 30 小時，累計已有 36,612 次寫入與 311,734 次讀取。notes 是最繁忙的資料表，共有 20,625 次寫入與 177,177 次讀取。

### 用途狹窄的工具

工具決定了 Claude 可以採取哪些動作，從而影響它解決問題的方式。用途狹窄的工具能讓特定動作更容易找到與使用，因此對能力較弱的模型有所幫助。例如，傳訊工具為 agent 提供了明確的溝通方式。

但隨著 Claude 的能力越來越強，[用途狹窄的工具可能會變成天花板](https://claude.dev/blog/seeing-like-an-agent/)，因為工具的作者已事先決定它能做什麼。能力更強的模型更能善用通用工具，這類工具通常兼具 Claude 熟悉的簡單介面與廣泛的用途。

在我們的 [FLT](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/) 工作中，我們提供給 agent 的是共用的 SQL 資料庫，而不是傳訊工具。Claude 為公告、工作指派、筆記、子任務與已完成的工作建立了資料表（圖 5）。

### 校準不當的 Sub-agent

Harness 也可以透過劃分工作來影響 Claude 解決問題的方式。針對早期模型，harness 有時會增加結構，將脈絡拆分給預先定義的 sub-agent 角色，並強制執行 sub-agent 委派決策。

Claude 在脈絡管理方面已有進步，而且[不需指示就會委派工作給 sub-agent](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#subagent-orchestration)。在多個企業部署案例中，我們[發現](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)，使用 skill 管理自身脈絡的單一 agent，表現往往優於預先定義的專家 sub-agent 團隊。

在我們的客服基準測試中，如果強制 Claude 將事實查找工作交給專家 agent，而不只是提供一個可用的專家 agent，每張工單的成本會上升約 55%。專家 agent 會執行自己的查詢，而 Claude 往往還是會再查詢同一筆訂單（圖 6）。

![一個 agent 迴圈，提示詞中的一行「必須委派」指示會將工作交給執行自身查詢的專家 agent，而 Claude 自己的查詢仍持續進行。長條圖顯示每張工單的成本上升 55%，從沒有強制要求時的 1.63¢ 增加到有強制要求時的 2.52¢。](https://claude.dev/media/1b63d7d7ed649d4c7c889027c7753d56e502d66fd4c7e447df8554612f9aa46c.png)

*在我們的客服基準測試中，與提供專家 agent 但不強制使用的相同 harness 相比，強制將事實查找工作委派給專家 agent，使每張工單的平均成本上升約 55%。*

## 隱藏或扭曲資源訊號

在決定如何解決問題時，若能知道自己有多少時間、可以花費多少資源，以及該投入多少心力，通常對 Claude 有所幫助。Harness 可能會隱藏或扭曲這些訊號（圖 7）。

[影片：Claude 無法針對看不見的限制進行規劃，而過小的限制會讓工作提早停止](https://claude.dev/media/9dba267cb8c0784bcc275a54cac28d852db79741caf18053a2f1eaf6b43e43b1.mp4) — 從 Claude 通往「完成」的三條路徑。隱藏的限制會使工作中斷，可見但過小的限制會讓 Claude 提早收尾，而大小符合工作需求的可見限制則能讓它完成工作。

### 過小的 Token 預算

Harness 可能會增加限制 Claude 工作產出的結構，例如固定的 token 預算。Token 用量因模型而異，為某個模型設定的預算，對另一個模型來說可能太小。

例如，思考功能可能會增加[每次請求的](https://platform.claude.com/docs/en/models/opus-5-5/migration-guide)輸出 token 數，而在 Claude Opus 4.8 與更早的 Opus 模型中，這項功能預設為關閉。到了 Opus 5.5，它則一律開啟。

當預算對任務來說太小時，Claude 可能會在工作完成前就停下來。在我們的客服基準測試中，我們為處理 12 張工單的一個班次提供 6,000 token 的預算，並向 Claude 顯示倒數計數。

這項限制並未強制執行，但隨著倒數所剩無幾，Claude 停止工作並寫下交接筆記，而這些筆記根本沒有任何對象會接手處理。它在每個班次的最後五張工單中只解決了 41%，相較之下，使用 40,000 token 預算時則為 100%（圖 8）。

![一個 agent 迴圈，6,000 token 的倒數計數隨工具結果一同傳入，Claude 則寫下無人接手的交接筆記。長條圖顯示班次後段的工單解決率下降 59 個百分點，從使用 40,000 token 預算時的 100% 降至使用 6,000 token 預算時的 41%。](https://claude.dev/media/86ac4a3cbcd02a37894a06307736601a5238ccab6f9a39c66dbcd6bc27839c13.png)

*在我們簡易的客服基準測試中，為處理 12 張工單的一個班次提供 6,000 token 預算時，90 張班次後段工單中只有 37 張獲得解決（41%）；相較之下，採用相同倒數機制但從 40,000 token 開始時，90 張全數解決。班次後段是指最後五張工單，共統計 18 個班次。*

### 缺乏時間感

Harness 可能會增加限制 Claude 工作時間長度的結構，例如逾時限制。如果沒有時鐘顯示相對於該限制的已耗用時間，Claude 可能會誤判自己已工作多久。它可能會著手進行無法在逾時前完成的工作，或是在仍有時間檢查工作成果時就停下來。

當 harness 顯示已耗用時間時，Opus 5.5 會[對其高度敏感並做出反應](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5#time-signals-for-multi-agent-harnesses)。這在管理 sub-agent 時很有用，因為 Claude 必須決定如何運用分配到的時間。有了時間預算，Claude 就能調整工作步調，並讓更多 sub-agent 持續平行工作，以便更早完成。

### 強化用語

早期模型對指示的反應較不靈敏。Harness 因此增加結構來促使 Claude 投入更多心力，包括 IMPORTANT、MUST 或 CRITICAL 等指示強化用語。

此後，Claude 對系統提示詞的[反應已更加靈敏](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#tool-usage)，你也可以使用 [effort 參數](https://platform.claude.com/docs/en/build-with-claude/effort)控制它投入的工作量。強化用語如今成了次要且未經校準的投入程度訊號。在我們的客服基準測試中，「對每張工單都要格外小心」這句話會讓退款工單多出一次客戶退款紀錄檢查，使成本上升約 11%（圖 9）。

![一個 agent 迴圈，提示詞中的一行「格外小心」指示導致多出一次退款紀錄檢查。長條圖顯示每張工單的成本上升 11%，從沒有強化用語時的 1.59¢ 增加到有強化用語時的 1.77¢。](https://claude.dev/media/51df205dfbd50998dd82112ce4bb80eca5065849fb908c0acce8e404f4d9db61.png)

*在我們的客服基準測試中，一句要求 agent 對每張工單都格外小心的強化用語，使每張工單的平均成本上升 11%。*

## 增加與移除結構

### 整體指引

以下是我們目前針對如何解決與避免這些反模式的指引。

**驗證**

- 根據明確的完成標準，對已完成的工作[執行檢查](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)。
- 將具體的驗證失敗結果回傳給 Claude，並限制重試次數。
- 避免多餘的驗證指示或中間的品質審查步驟。

**投入程度**

- 使用 [effort](https://platform.claude.com/docs/en/build-with-claude/effort) 控制 Claude 投入的心力。
- 避免使用強化用語（IMPORTANT、MUST、CRITICAL）與照本宣科的推理方式。
- 如果工作成果看起來流於表面，請先嘗試提高 effort，再考慮增加指示。

**流程指引**

- 向 Claude 提供目標、[目標背後的原因](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#add-context-to-improve-performance)，以及完成標準。
- 除非步驟的順序或完整性很重要，否則避免規定步驟。
- 移除過時的規則。
- 對於保留的規則，說明其適用時機與原因。

**工具設計**

- 為 Claude 提供介面簡單的通用工具（例如 shell 或 SQL）。
- 避免功能重疊的單一用途工具。
- 保留用於強制執行界線，或經測試證明有用的狹窄工具。

**多 agent**

- 告訴 Claude [何時值得委派給 sub-agent](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5#controlling-subagent-spawning)。
- 避免強制委派。
- 讓 Claude [依照各部分所需的脈絡劃分工作](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)。
- 避免固定的 sub-agent 角色（例如照搬組織架構圖的角色）。

**資源訊號與持續性**

- 向 Claude 顯示它在規劃時應納入考量的實際時間與 token 限制。
- 說明應該儘快完成，還是應該充分運用可用資源。
- 如果 Claude [提早停止](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2)，請指明應避免哪些類型的停止，但要保留必要的核准程序。
- 避免設定對任務來說過小的資源限制，但要保留硬性限制作為最後防線。

### 套用這份指引

我們也將這份指引收錄在一個可於 Claude Code 中執行的 [skill](https://github.com/anthropics/skills/tree/main/skills/claude-api)。若要稽核你的 Claude Code 指示，例如 `CLAUDE.md` 與 skill，請在終端機中更新，然後在 session 中執行以下指令：

```text
$ claude update
$ claude
> /doctor prompt-audit
```

對於建構在 [Claude Platform](https://platform.claude.com/) 上的自訂 harness，請在 agent 的工作目錄中執行以下指令，以檢查提示詞、工具說明或 skill：

```text
$ claude update
$ claude
> /claude-api prompt-audit
```

你也可以檢查 harness 程式碼本身是否存在反模式：

```text
> /claude-api harness-audit
```

我們在客服基準測試中逐一植入八種反模式，並針對每一種執行對應的稽核。平均而言，稽核指令使每張工單的成本降低約 23%（圖 10）。這些模式是我們自己植入的，因此請將此結果視為示意性質。

![兩張長條圖。存在反模式時，每張工單的成本為 2.23 美分，稽核後為 1.72 美分，下降 23%。存在反模式時，準確率為 99.1%，稽核後為 99.9%，上升 0.8 個百分點。](https://claude.dev/media/ead32ed2119e1177324bddc8d671a485b83983c76fd2e916a39c7930a767d292.png)

*在我們的客服基準測試中，稽核使每張工單的成本降低約 23%，準確率則上升約 0.8 個百分點。每個長條都是五種提示詞模式與三種 harness 模式的平均值，每種模式皆分別注入與測量。*

我們發現這些指引普遍有用，但未必適用於每一種 harness。若要衡量對你自己的 harness 有何影響，請在套用稽核建議的變更前後分別執行 eval，並比較分數與成本。若要找出本文指引範圍之外的 harness 問題，就讓 Claude 告訴你。

在無人值守的執行過程中，請為 Claude 提供一個工具，用來回報任務或環境的問題，例如缺少檔案、憑證無法使用，或工具失敗卻未顯示錯誤。這些回報可以揭露你原本可能忽略的 harness 問題。對於沒有這類工具的無人值守 harness，`/claude-api harness-audit` 會建議加入。如果你的專案會保留這些回報，稽核也會將其作為證據。

隨著 Claude 的能力越來越強，這份指引以及 harness 結構「恰到好處」的區間也會隨時間改變。這些指令會持續更新，以反映我們當下最佳的指引，因此你可以持續使用它們，依照 Claude 的能力校準你的提示詞與 harness。
