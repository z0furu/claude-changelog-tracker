# 隆重推出 Claude Enterprise 的模型路由器

適用於[整合式 Claude 體驗](https://claude.com/resources/articles/unified-claude-enterprise)的模型路由器即日起以 beta 版形式在 Claude Enterprise 推出；整合式 Claude 體驗將 chat 與 Cowork 結合在一起。

- 類型：產品更新
- 發布日期：2026-12-14
- 原文網址：<https://claude.com/resources/articles/auto-model-router>

---
適用於[整合式 Claude 體驗](https://claude.com/resources/articles/unified-claude-enterprise)的模型路由器即日起以 beta 版形式在 Claude Enterprise 推出；整合式 Claude 體驗將 chat 與 Cowork 結合在一起。管理員啟用後，Auto 會成為模型選擇器中的預設選項。之後，Claude 會讀取每段新對話的第一則訊息，據此選擇要使用的模型（Claude Haiku 5.5、Sonnet 5.5 或 Opus 5.5）以及 effort 等級。

大家使用 Claude 處理各式各樣的工作，從修正文法到擬定策略規劃都有，但該選哪個模型往往不容易判斷。為了控管成本，有些組織會替所有使用者設定同一個預設模型，或限制使用最先進的模型（frontier models）。然而，這樣做也可能讓員工在工作確實需要時，無法使用能力更強的模型。

模型路由器的設計目標，是讓模型與任務互相匹配：複雜的工作交給能力更強的模型，簡單的工作則不會用上超出所需的資源。這有助於在成本與智慧之間取得平衡，團隊成員也不必每次開啟對話都自己選擇模型。

*Dan Powell，Tourplan 平台負責人*

### 依任務匹配模型

![Auto 會依任務匹配模型：簡單任務用 Haiku，日常工作用 Sonnet，複雜工作則用 Opus。](https://assets.claude.com/49436b0427f69626795eb4fd531b08038f0c4fab.png)

在推出初期，Auto 會根據第一則訊息中的工作類型來選擇模型：

- Haiku 5.5 負責簡短、簡單的任務，例如摘要電子郵件往來內容、擷取資料或修正文法。
- Sonnet 5.5 處理日常工作，例如撰寫文件草稿、在已連接的應用程式之間更新紀錄，以及完成財務與會計相關任務。
- Opus 5.5 負責多步驟或高風險的工作，例如資料分析，以及策略與規劃。

Auto 匹配模型與任務的方式未來可能會調整，包括在新模型推出時。

Auto 會在出現具體任務時才選擇模型，例如撰寫文件草稿或分析資料。如果對話是以「Hi, Claude」這類問候語或一般性問題開頭，通常會先使用 Sonnet 5.5，直到出現可匹配的任務為止。一旦選定模型，對話的其餘部分通常都會維持使用該模型，以保留 prompt cache。透過 Prompt Caching，Claude 可以重複使用先前的對話內容，成本通常約為標準輸入費用的 5–10%，而不必在每則訊息時重新處理整段對話。每個模型都有各自的快取，因此在對話中途切換模型，就代表要以較高的成本重新處理整段對話。

管理員啟用 Auto 後，對於有權使用的成員，它會成為模型選擇器中的預設選項。團隊成員仍可切換到自己可使用的任何其他模型。

## 成本管理

Auto 對成本的影響，取決於組織的工作組合以及目前使用的模型。工作較複雜的組織，Opus 的使用量可能會增加；工作較簡單的組織，則可能會更常使用 Sonnet 和 Haiku。在 Anthropic 的測試中，Auto 整體上大致不會增加成本，但結果因組織而異。先前預設使用較小模型（例如 Sonnet 或 Haiku）的組織，在啟用 Auto 後的費用往往會略為增加。

組織可以用模型路由器取代其他模型管控方式，例如讓所有人預設使用較小的模型，或限制使用最先進的模型。雖然 Auto 的設計目標並不是比這些管控方式更省錢，但它能幫助你把花在最先進模型上的預算，導向最能從中受益的工作。

使用路由器不需額外付費，每個對話階段都會依 Auto 所選模型的標準費率計費。

## 衡量成效

管理員可以在 Analytics 的新頁面查看 Auto 在組織中的運作情形，包括有多少成員和對話使用 Auto、這些對話由哪些模型處理，以及啟用 Auto 以來使用量與支出的變化。

## 管理 Auto 存取權

Auto 僅採選擇加入（opt-in）方式。管理員可以為整個組織或自訂角色啟用 Auto，啟用後，它會成為這些團隊成員模型選擇器中的預設選項。

啟用 Auto 後，你在整合式 Claude 體驗中為 Haiku 5.5、Sonnet 5.5 和 Opus 5.5 設定的任何模型與 effort 限制都會被覆寫，因此可使用 Auto 的成員能夠使用這三個模型。你為其他模型（包括 Fable）設定的限制則不會改變。

使用 Efficient 模式的成員無法使用 Auto。此外，部分組織目前還無法使用 Auto，包括採用零資料保留（zero data retention）、HIPAA-ready 設定或客戶自管加密金鑰的組織。

## 開始使用

請前往[說明中心](https://support.claude.com/en/articles/18415222-model-router-in-unified-claude-beta)，了解如何為你的組織啟用 Auto。
