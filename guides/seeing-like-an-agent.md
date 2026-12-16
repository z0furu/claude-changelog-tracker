# 像 Agent 一樣看世界：我們如何設計 Claude Code 的工具

了解 Claude Code 團隊如何從模型的角度思考，藉此設計、測試並持續演進工具。

- 作者：Thariq Shihipar（Member of Technical Staff）
- 發布日期：2026-04-10
- 網址：<https://claude.dev/blog/seeing-like-an-agent/>

---

打造 agent harness 最困難的部分之一，就是建構它的工具。

Claude 完全透過[工具呼叫（tool calling）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)來採取行動，但在 Claude API 中，你可以用 [bash](https://platform.claude.com/docs/en/agents-and-tools/tool-use/bash-tool)、[skills](https://code.claude.com/docs/en/skills) 和[程式碼執行（code execution）](https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool)等基礎元件，以多種不同的方式建構工具。（想進一步了解 Claude API 上的程式化工具呼叫，可以閱讀 [@RLanceMartin 的新文章](https://x.com/RLanceMartin/status/2027450018513490419)。）

那麼，你該如何設計 agent 的工具？是只給它一個像 bash 或程式碼執行這樣的通用工具？還是給它五十個專用工具，每個使用情境各一個？

要設身處地從模型的角度思考，不妨想像有人給了你一道困難的數學題。你會想要哪些工具來解題？這取決於你自己具備哪些技能！

紙是最低限度的需求，但你會受限於手動計算。計算機會更好，但你得知道如何操作那些比較進階的功能。最快、最強大的選項是電腦，但你必須懂得如何用它來撰寫並執行程式碼。

這是設計 agent 時很實用的思考框架。你要給它的，是符合它自身能力的工具。但你要怎麼知道它有哪些能力？你得用心觀察、閱讀它的輸出、動手實驗。你會學著像 agent 一樣看世界。

如果你正在打造 agent，你會面臨和我們一樣的問題：什麼時候該新增工具、什麼時候該移除工具，以及如何分辨這兩種情況。以下是我們在打造 Claude Code 的過程中找到的答案，也包括我們一開始做錯的地方。

## 用 AskUserQuestion 工具改善需求釐清

![標題為「找到最佳平衡點」的示意圖：一道從「沒有結構」到「過於僵化」的光譜。修改過的 markdown 輸出靠近「沒有結構」（自由但雜亂，難以格式化）。ExitPlanTool 參數靠近「過於僵化」（計畫已經成形，問題來得太晚）。AskUserQuestion 工具在中間醒目標示（有結構、可組合，並具備清楚的 UI 介面）。](https://claude.dev/media/047bf332e6ff4962c8faee154feb4060e1f5a2b0cc73cf5235f9ce8c1d9e3890.png)

在打造 AskUserQuestion 工具時，我們的目標是提升 Claude 提問的能力（通常稱為 elicitation，即需求釐清）。

雖然 Claude 可以直接用純文字提問，但我們發現，回答這些問題總讓人覺得花了不必要的時間。我們該如何降低這種阻力，並提高使用者與 Claude 之間的溝通頻寬？

### 嘗試一：修改 ExitPlanTool

我們嘗試的第一個做法，是在 ExitPlanTool 中新增一個參數，讓它在計畫之外同時附上一組問題陣列。這是最容易實作的修正方式，但它讓 Claude 感到困惑，因為我們同時要求它提出一份計畫，以及一組關於該計畫的問題。如果使用者的回答和計畫內容互相衝突怎麼辦？Claude 需要呼叫 ExitPlanTool 兩次嗎？我們知道這個做法行不通，於是重新構思。（想進一步了解我們為什麼要做 ExitPlanTool，可以閱讀[我們關於 prompt caching 的文章](https://x.com/trq212/status/2024574133011673516)。）

### 嘗試二：改變輸出格式

接著，我們嘗試更新 Claude 的輸出指示，讓它採用一種略為修改過的 markdown 格式來提問。舉例來說，我們可以要求它輸出一份條列式的問題清單，並在方括號中列出備選答案。接著我們就能解析這些問題，並將其格式化為 UI 呈現給使用者。

Claude 通常能產生這種格式，但並不穩定。它會附加多餘的句子、漏掉選項，或是完全捨棄這個結構。於是我們繼續嘗試下一個做法。

### 嘗試三：AskUserQuestion 工具

![Claude Code 終端機中的 AskUserQuestion 工具：上方有 Paradigm、Theme、Snacks、Indentation 和 Submit 分頁，問題為「Which programming paradigm do you prefer for this project?」（這個專案你偏好哪種程式設計典範？），以及編號選項：Functional、Object-Oriented、Procedural、Mixed、Type something 和 Chat about this。](https://claude.dev/media/155e8e285e14309b55a9f5342ffd62d3bfb45be1a66d48c2496818836cb4062a.png)

最後，我們決定建立一個 Claude 隨時都能呼叫的工具，不過我們會特別提示它在 plan mode 期間使用。當這個工具被觸發時，我們會顯示一個對話框來呈現問題，並暫停 agent 的迴圈，直到使用者回答為止。

這個工具讓我們能夠提示 Claude 產生結構化輸出，也幫助我們確保 Claude 會提供使用者多個選項。它也讓使用者能以各種方式組合運用這項功能，例如在 [Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview) 中呼叫它，或是在 skills 中引用它。

最重要的是，Claude 似乎很喜歡呼叫這個工具，而且我們發現它的輸出效果很好。畢竟，如果 Claude 不理解如何呼叫，設計得再好的工具也派不上用場。

這就是 Claude Code 中需求釐清的最終型態嗎？我們認為未必。隨著 Claude 的能力越來越強，為它服務的工具也必須跟著演進。下一節就要介紹一個案例：一個曾經有幫助的工具，後來反而開始礙事。

### 隨著能力更新：tasks 與 todos

![標題為「從 todos 到 tasks」的示意圖：左側是單一 agent 與一份檢查清單（設定專案、撰寫測試、實作功能、部署）。一個標示「模型進步」的箭頭指向右側，Agent A 與 Agent B 在此共用具有相依關係的 tasks：Task 1 和 Task 2 已完成，並銜接到進行中的 Task 3，接著是 Task 4。](https://claude.dev/media/6ec2a2426b22bc0a627a34ed01cf7db43d6b9ea3b67f824363f8b3511e4e52e8.png)

剛推出 Claude Code 時，我們意識到模型需要一份[待辦清單（todo list）](https://platform.claude.com/docs/en/agent-sdk/todo-tracking)才能維持在正軌上。待辦事項可以在一開始就寫好，並隨著模型完成工作逐一勾選。為此，我們給了 Claude TodoWrite 工具，用來寫入或更新待辦事項，並顯示給使用者看。

但即便如此，我們仍經常看到 Claude 忘記自己該做什麼。為了因應這個問題，我們每隔 5 個回合就插入系統提醒，讓 Claude 記得它的目標。

隨著模型進步，待辦清單反而成了一種限制。不斷收到待辦清單的提醒，讓 Claude 以為自己必須死守清單，而不是在意識到需要改變方向時去修改它。我們也看到 Opus 4.5 在使用 subagent 方面大有進步，但 subagent 之間要如何在一份共用的待辦清單上協調呢？

有鑑於此，我們用 [Task 工具](https://x.com/trq212/status/2014480496013803643)取代了 TodoWrite 功能。todos 的重點在於讓模型維持在正軌上，而 tasks 則是幫助 agent 彼此溝通。tasks 可以包含相依關係、在 subagent 之間共享更新，模型也可以修改和刪除它們。

隨著模型能力提升，模型過去需要的工具，現在可能反而限制了它們。[不斷重新檢視先前的假設](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)，思考究竟需要哪些工具，是非常重要的。這也是為什麼只支援少數幾個能力特性相近的模型會很有幫助。

## 設計搜尋介面

在我們打造的工具中，影響最深遠的，是那些讓 Claude 能自行尋找 context 的工具。

Claude Code 最初在內部發布時，我們使用的是 RAG：由向量資料庫預先為程式碼庫建立索引，再由 harness 擷取相關片段，在每次回應前交給 Claude。雖然 RAG 強大又快速，但它需要建立索引和進行設定，而且在各式各樣的環境中可能相當脆弱。最重要的是，這些 context 是*別人給* Claude 的，而不是它自己找到的。

但既然 Claude 可以在網路上搜尋，為什麼不能也搜尋你的程式碼庫呢？只要給 Claude 一個 Grep 工具，我們就能讓它自行搜尋檔案並建構 context。

隨著 Claude 越來越聰明，只要有合適的工具，它就會越來越擅長建構自己的 context。

在推出 [Agent Skills](https://agentskills.io/home) 時，我們將漸進式揭露（progressive disclosure）的概念正式確立下來，讓 agent 能透過探索逐步發掘相關的 context。

如此一來，Claude 就能讀取 skill 檔案，而這些檔案又可以引用其他檔案，讓模型遞迴讀取。事實上，skills 的一個常見用途就是為 Claude 增添更多搜尋能力，例如指示它如何使用某個 API 或查詢資料庫。

在一年之間，Claude 從幾乎無法建構自己的 context，進步到能夠跨越多層檔案進行巢狀搜尋，精準找到它所需要的 context。

漸進式揭露如今是我們常用的技巧，讓我們不必新增工具就能加入新功能。下一節將說明原因。

## 漸進式揭露：Claude Code Guide agent

Claude Code 目前有 \~20 個工具，我們的團隊經常重新檢視，是否真的需要所有這些工具才能讓 Claude 發揮最大效能。新增工具的門檻很高，因為這會讓模型多一個需要考慮的選項。

舉例來說，我們注意到 Claude 對於如何使用 Claude Code 了解得不夠。如果你問它如何新增 MCP，或某個斜線指令的作用是什麼，它會答不出來。

我們大可把這些資訊全部放進系統提示詞，但由於使用者很少問到這類問題，這麼做只會加劇 context rot（上下文劣化），並干擾 Claude Code 的主要工作：撰寫程式碼。

因此，我們改為嘗試漸進式揭露：給 Claude 一個文件連結，讓它在需要時載入並搜尋。這個做法可行，但 Claude 會把大量文件內容拉進 context，只為了找到一個使用者原本一句話就能得到的答案。

於是我們打造了 Claude Code Guide，這是一個 subagent，每當使用者詢問有關 Claude Code 本身的問題時，Claude 就會呼叫它。這個 subagent 在自己的 context 中搜尋文件，依照詳細的指示決定如何搜尋、該擷取哪些內容，最後只交回答案。主 agent 的 context 因此能保持乾淨。

雖然這不是完美的解決方案（當你問 Claude 如何設定它自己時，它仍可能感到困惑），但我們得以在不新增工具的情況下，擴充 Claude 的行動空間。

### 像 agent 一樣看世界是一門藝術，而非科學

為模型設計工具，既是科學，也同樣是一門藝術。這在很大程度上取決於你所使用的模型、agent 的目標，以及它運作的環境。

我們最好的建議是什麼？經常實驗、閱讀輸出、嘗試新事物。而最重要的是，試著像 agent 一樣看世界。

*立即開始使用 [Claude Code](https://claude.com/product/claude-code)。*

***關於作者：*** *Thariq Shihipar 是 Anthropic 的 Member of Technical Staff，負責 Claude Code 相關工作。*
