# 邁向 AI 原生 SDLC：從哪裡開始、如何開始

開始前需要具備的前提條件，以及起步的三個步驟：對齊目標、找出最大的瓶頸，再由一個團隊先把它解決。

- 類型：Best practices
- 作者：Louis Claxton, Reshmi Krishna, Bernard Park
- 發布日期：2026-12-17
- 原文網址：<https://claude.com/resources/articles/the-path-to-an-ai-native-sdlc-where-and-how-to-start>

---
Claude.com 上最熱門的文章 [AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)，提出了一套全面又實用的藍圖，說明當企業軟體開發生命週期的每個階段（規劃、設計、建置、測試、部署、維運）都全面由 AI 支援時，會是什麼樣貌。目標是確保某個階段加速之後，不會被另一個階段卡住。

![動態示意圖：工作依序流經 SDLC 的六個階段。程式碼在建置階段幾分鐘就寫好，卻在部署階段等上好幾天，被審查佇列、變更委員會和發布時段卡住。](https://assets.claude.com/e06aa338c47e34675821feb136bfa08c9494c038.gif)

***只加速單一階段是不夠的。** AI 輔助撰寫程式碼讓更多工作動起來，但這些工作會在程式碼審查和發布佐證這兩關塞住。*

那篇文章是根據[我們在 Anthropic 的經驗](https://claude.dev/blog/solving-code-review-at-anthropic/)寫成的（Anthropic 的步調很快），也參考了我們與正在進行大規模轉型、受法規監管的大型企業合作的經驗。治理與可稽核性是每個步驟中不可或缺的要素。

文章發布後，有兩件事促使我們進一步補充其中的指引：

1. 我們合作過更多團隊，他們的成熟度、技術債、預算和組織架構各不相同。
2. 我們推出了 Claude Ship，並大幅更新了 Claude Security，讓團隊多了更多選擇，可以簡化從建置到維運的流程。

若想了解最終樣貌，原文和免費的 [Claude Academy 課程](https://academy.claude.com/courses/ai-native-sdlc-playbook)仍是最好的參考。本文則會深入探討技術與業務主管在這個主題上最常問我們的問題：「我們該怎麼開始？」

我們會介紹這段演進所需的前提條件，以及三個可以幫你決定從哪裡著手的步驟，讓你能做出有感的進展（並持續累積這些成果）。

![示意圖：從第一次使用 Claude Code 到 AI 原生 SDLC 的三個步驟。開始之前：讓它成為團隊習慣。步驟一：對齊目標。步驟二：找出瓶頸。步驟三：解決你挑選的瓶頸。第一項變更上線後，清除一個瓶頸，再找出下一個。](https://assets.claude.com/b4b0f7cccf71c3fe4de56d7b8e7e831746480565.png)

你不必一次改變所有事情。找出工作等待最久的階段，由一個團隊先解決它，再處理下一個。我們先從前提條件談起。

## 開始之前：前提條件

當以下敘述至少對一個團隊成立時，你就可以進入步驟一：

**1. 團隊每週都在實際工作中使用 Claude Code**。**換句話說，先從建置階段開始。**如果你是第一次導入 Claude Code，請讓安裝設定盡量簡單。[Stripe 將 Claude Code 部署給 1,370 名工程師](https://claude.com/customers/stripe)，採用零設定的安裝方式，在每位開發者的電腦上都能立即運作。

**2. Agent 能讀取並檢查你的程式碼庫和工單系統。**先從 Claude 比較容易在完整脈絡下行動的 repo 開始。例如，一個擁有經過修正且已合併的 repo 地圖，以及簡短、共用的 `CLAUDE.md` 的 repo。確保你能在那裡追蹤所有 session，才能產出 eval，供下游持續迭代。Claude 也應該能連接到你的開發團隊所使用的工具，不論是內部工具還是第三方外掛。

你也需要檢視各項功能如何與你的技術堆疊搭配運作。例如，[Code Review](https://claude.com/resources/articles/code-review-is-now-generally-available) 是 [Claude Ship](https://claude.com/product/claude-ship) 的一部分，需要 GitHub repository 以及 Claude Team 或 Enterprise 方案。Claude Ship 無法搭配 Zero Data Retention、HIPAA 設定或客戶自管加密金鑰使用。請確認你的團隊是直接使用 Claude，還是透過雲端供應商使用。找出哪些東西必須留在你的網路內。有些功能[取決於供應商](https://code.claude.com/docs/en/feature-availability)，所以請在選擇工具之前先決定這件事。

![Claude Ship 動態示意圖。Code Review 在 PR 上找出問題，PR Steward（beta）推送修正，Claude Approvals（beta）依團隊政策核准，直到 PR 可以合併。](https://assets.claude.com/661fd2a607b0192047ecec819716174113fd5443.gif)

**3. Claude Code session** [**將遙測資料匯出**](https://code.claude.com/docs/en/monitoring-usage) **到你已在監控的系統。**你可以看到每個團隊的使用量、成本和工具失敗情況。這些資料能幫助你找出瓶頸、建立商業論證，並快速發現技術問題。

**4. 在給予 agent 更多自主權之前，先限制它們能存取的範圍**。Claude Code 的 sandbox 會限制 shell 指令能寫入的位置，以及能連線的網站。在我們的內部使用中，sandbox [讓權限提示減少了 84%](https://www.anthropic.com/engineering/how-we-contain-claude)。Anthropic 的工程師在遠端虛擬機器（VM）上寫程式，agent 在那裡[只能連到核准清單上的目的地](https://claude.com/resources/articles/how-anthropic-secures-its-ai-native-software-development-lifecycle)。[The enterprise guide to securing coding agents](https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents) 提供了詳細的最佳實務指引。

**5. 你在技術上已做好成功的準備。**測試和建置只要一個指令就能執行，讓 Claude 能檢查自己的成果。如果你會手動重複某項程式碼檢查，就把它做成[驗證 skill](https://claude.com/resources/articles/building-verification-loops-in-claude-code-with-skills)。Claude 至少能透過你的團隊設計的工具（例如 [MCP server](https://code.claude.com/docs/en/mcp)）查詢一個內部系統。這能讓 Claude 掌握你的技術堆疊、公司和領域的內部知識。

**6. 由一位直接負責人**（DRI）或特定團隊負責這次導入，並有一位資深主管同意擔任整體計畫的推動者。

## 步驟一：對齊整體目標

工程、資安、產品和發布部門必須對齊相同的目標和期望成果，否則各團隊可能會各做各的、互相牽制。雖然你也可以為各階段設定專屬目標，但整體目標有助於集中力量、界定範圍。

### 設定可衡量的目標

選定一個速度指標和一個品質指標。前者用來找出瓶頸，後者則確保增加的速度不是靠犧牲最終產出的完整性換來的。

### 有效設定目標的範例

在接下來 30 天內，從開立工單到部署的天數中位數將從 20 天降到 15 天，且回歸率（被 revert 的 PR 數除以合併的 PR 總數）不增加。

Claude Code 團隊的目標是讓[大多數 PR 在最多一人參與的情況下合併](https://claude.dev/blog/solving-code-review-at-anthropic/)（包含作者本人），同時 revert 或事故不增加。

從 6 月到 9 月，Claude Code 程式碼庫中合併的 PR 數量成長超過一倍，而需要 revert 的比例下降了 40% 以上。

[Intercom](https://www.intercom.com/blog/ai-is-approving-our-pull-requests-heres-how-we-made-it-safe) 採用的速度與品質指標略有不同：研發部門全員平均合併的 PR 數，以及破壞性程式碼變更造成的停機時間。

### 以 PR 作為指標：優缺點

對大多數團隊來說，PR 是容易取得的指標，可以大致反映生產力的方向，但它並不完美。在速度方面，我們看到越來越多組織開始關注「有效產出」這類指標，目的是更準確地衡量交付程式碼的價值。例如，Salesforce 與 Stanford 共同制定的[有效產出](https://www.salesforce.com/news/stories/agentic-shift-for-salesforce-engineers/)指標，會檢視每個 commit 的品質、複雜度和投入心力。

### 設定風險等級

每個組織衡量與容忍風險的方式各不相同。這是不可或缺的步驟，因為它就像品質目標一樣，為你能移除哪些瓶頸設下必要的限制。

請一位資深工程師和你的控制負責人，將近期的變更分成三份清單並附上理由：探索型、例行型和關鍵型。理想情況下，這些判斷應根據產業法規和影響範圍的審視，以及過去事故、問題、revert 和 fix forward 的資料來決定。

說句可能有點多餘的話：如果團隊不努力讓更多變更所需的人工核准變少，瓶頸就會一直存在。這應該是明確宣告的目標。然而，常見的誤解是以為這代表企業要承擔更多風險。

如果每項變更都接受同樣程度的審查，瓶頸就會一直存在。目標是讓審查者專注於風險最高的變更，並在資料支持的情況下，減輕低風險變更的審查負擔。

要做到這點，得先從強化防護措施開始。在減少核准之前，先建立護欄來監控變更，並運用 AI 減輕審查者的負擔（例如透過程式碼審查）。

如 [Our PRs doubled every 45 days. Here's how code review kept up](https://claude.dev/blog/our-prs-doubled-every-45-days/) 所述，Claude Code 團隊使用分類器，根據他們對產品和風險的描述來辨識有風險的變更（你可以使用目前為 beta 版的 [Claude Approvals](https://code.claude.com/docs/en/approvals-classifiers) 來做到這點）。他們也做了一些設計上的選擇，例如開始精簡 Claude Code CLI 的啟動路徑，把風險隔離在較小的元件中。

### 仍然可以由人來核准每一項變更

這些清單會告訴那個人該看得多仔細。同一項遷移在某個程式碼庫可能是低風險，在另一個程式碼庫卻可能是高風險。在步驟三，你可以測試低風險變更是否能安全地減少核准次數。

舉例來說，Block 可能在一次遷移中合併上千個由 agent 編排的 pull request（PR）。然而，他們的 AI 能力負責人表示：[「合併到 main 和部署到正式環境，我們一律交給人來決定。」](https://claude.com/resources/articles/how-block-orchestrates-claude-fable-across-thousands-of-pull-requests)

![示意圖：團隊程式碼的三個風險等級，由低到高。探索型，例如原型和用完即丟的腳本：由人審查產出。例行型，例如小型且經過充分測試的變更：由人審查測試結果和發現的問題。關鍵型，例如付款和身分驗證：由人審查從規格到發布的每一個步驟。](https://assets.claude.com/e1f48a39ea7300e27e9cc7cde17a246f550807f7.png)

### 建立小型 eval 集

Eval 是為你的團隊定義正確結果的測試案例。可以從你的 repo 中尋找素材。我們[建立審查器的 eval 集](https://claude.dev/blog/solving-code-review-at-anthropic/#how-we-make-the-reviewer-better)時，用的是過去造成事故的 PR，以及相關的 revert 和 fix-forward。熟悉該程式碼的工程師逐一確認了每個 bug。[`/eval-builder`](https://code.claude.com/docs/en/eval-builder)（beta）可以幫你從自己的 PR 建立 eval 集。從以下項目開始：

- 事故、revert 和 fix-forward
- 審查時漏掉的 bug
- 確實找出真正問題的審查留言

如果你有保存 session 對話紀錄，可以讓 Claude 讀取它們，並詢問工程師實際上如何使用你想評估的 skill 或工作流程。它能整理出大家交給它的任務、在哪些地方修正了它，以及涉及哪些模型、設定和成本。這些修正都是很好的測試案例。

先用一小部分樣本作為你的第一個 eval 集。用你自己的程式碼和審查者來測試 Claude 的成果。這個步驟盡量簡短。

### 指派負責人

大多數組織需要：

- 一位負責工程、資安與品質保證的高階主管贊助人。這個人是優先順序的 DRI，並同意讓所有團隊採用同一套做法。
- 一位負責規格與意圖的產品負責人。意圖說明要建置什麼。
- 一位撰寫審查政策的技術主管。
- 一位從一開始就參與的資安負責人。Claude Code 的資安工具會與你現有的掃描工具並行運作。如果你無法使用我們的託管產品，這些做法依然適用。你可以自行執行 /security-review 和開源的 security review GitHub Action。
- 一位平台工程師，以及一位發布或變更經理，負責建置並運作核准關卡。

## 步驟 2：找出你的瓶頸

完成這個步驟時，你應該已經找出一個瓶頸，並為它指定負責人、建立基準值。

### 盤點目前狀態，找出等待最久的環節

找出團隊產出的工作從構想到上線正式環境的路徑。蒐集過去一到三個月每個階段的資料。

| **階段** | **測量從……到……的時間** | **資料來源** |
| --- | --- | --- |
| **規劃（Plan）** | 需求建立 → 需求核准 | 追蹤系統（Tracker） |
| **設計（Design）** | 需求核准 → 規格核准 | 追蹤系統或設計文件 |
| **開發與測試（Build and test）** | 可開始開發 → PR 可供審查 | 追蹤系統與 PR 歷史紀錄 |
| **部署：CI（Deploy: CI）** | CI 觸發 → 最終結果，包含排隊時間與重跑 | CI 歷史紀錄 |
| **部署：審查（Deploy: review）** | PR 可供審查 → 完成所有必要核准 | PR 歷史紀錄 |
| **部署：發布（Deploy: release）** | PR 合併 → 在正式環境上線 | PR 歷史紀錄與部署日誌 |
| **維運（Maintain）** | 偵測到問題 → 修正在正式環境上線 | 事件追蹤系統與部署日誌 |

找出等待時間最長的階段。確認它有一位意願明確、且每週都保留時間投入的負責人。

![說明該先修正哪個階段的圖表。一項變更共花了 20 天，其中 15 天都在等待：規劃 2 天、設計 2 天、開發沒有等待、測試 1 天、部署審查 7 天（等待最久），部署發布 3 天。第二欄依照爬行、步行、奔跑的量表顯示 Agent 在各階段負擔的工作量，其中部署審查往上提升了一級。](https://assets.claude.com/6e87fe684a0d638014ae2a7f9205b4af408c9d37.png)

接著判斷你目前所處的成熟度階段，以及期望達成的最終狀態。大致上：

- 爬行（Crawl）：由人下 prompt
- 步行（Walk）：由人核准
- 奔跑（Run）：由人設定限制和／或政策

### 診斷問題，規劃你的 AI 原生解決方案

![AI 原生 SDLC 中分工的示意圖。Claude 草擬意圖、撰寫規格、先規劃再寫程式碼、執行測試並修正失敗、審查每個 PR，以及診斷事件。人負責接受意圖、簽核規格、核准計畫、檢查結果、核准 PR 與發布，並決定要修正什麼。正式環境的問題會回饋到規劃階段。](https://assets.claude.com/518503145eb631ee8c3c81c423694f0600216e79.png)

各階段與各解決方案的實作細節可以在 [AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook) 中找到，概略來說如下：

| **階段** | **常見問題** | **建議的進程** |
| --- | --- | --- |
| **規劃（Plan）** | 各種構想（包括來自客戶與第一線的構想）在產品負責人做出決定之前，就失去脈絡或卡住不動。 | **爬行**：產品負責人與 Claude 合作草擬 PRD。**步行**：由人請 Claude 使用受控管的 skill 草擬 [`intent.md`](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s1)，再由產品負責人接受或關閉。**奔跑**：你的產品組織定義意圖（intent）應有的樣子，並以 plugin 形式發布這份定義。在產品負責人帶入商業脈絡與需求的同時，Claude 自動草擬 intent.md，並合併進 git repository 的功能分支，讓 Claude Code 當作事實依據（source of truth）來參照。 |
| **設計（Design）** | 規劃與設計階段之間會流失時間與細節。資安、法遵、品牌或 UX 評估曠日費時，而且問題仍會在流程後段才冒出來。團隊在還沒有任何東西可以試用之前，就花太多時間爭論東西該怎麼運作。 | **爬行**：工程師與 Claude 合作產出設計文件。資安、法遵與隱私影響評估各自分開進行。**步行**：Claude 以已接受的 `intent.md` 為觸發條件，撰寫一份涵蓋需求與設計的 [`spec.md`](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s2)。Claude 在撰寫規格時，會套用資安、法遵與隱私團隊維護的政策。**奔跑**：以 Claude Code 為例，[我們現在更多是在 PR 與原型中做規劃](https://claude.com/resources/articles/running-an-ai-native-engineering-org)，較少依賴設計文件。許多內部使用者會試用原型，我們再根據他們的回饋採取行動。如果 Claude 將某次上線評為低風險，團隊就可以自行核准該專案的安全審查。 |
| **開發（Build）** | 工程師必須引導並核准每個步驟，因此一次只能處理少數幾項任務。程式碼品質與一致性參差不齊。 | **爬行**：在寫任何程式碼之前，工程師先與 Claude 就做法達成共識，包括哪些檔案會變更、要跑哪些測試。在 Claude 工作時，工程師逐一審查每次編輯與每個指令。**步行**：Claude 在 auto mode 下依據 `spec.md` 進行開發，使用共用的 skills、hooks，以及維護良好的 `CLAUDE.md`。**奔跑**：工程師[同時執行多個 session](https://claude.com/resources/articles/projects-redesigned)，每個 session 都在各自的環境中、[在你設定的限制範圍內](https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents)運作，並有明確的完成定義（definition of done）。 |
| **測試（Test）** | 缺陷太晚才被發現，因此人必須多次檢查 Claude 的工作成果。 | **爬行**：工程師在開 PR 之前會跑一些檢查，但並不一致，也不成系統。**步行**：`CLAUDE.md` 要求 Claude 在宣告工作完成之前，先執行 [build、測試與 lint](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s4)。Claude 會修正任何問題並呈現結果。當 Claude 卡住或需要做決定時，工程師才介入。**奔跑**：在 PR 開啟之前，Claude 還會運用[驗證迴圈（verification loops）](https://claude.com/resources/articles/building-verification-loops-in-claude-code-with-skills)，搭配 `/code-review` 等 skill 找出 bug，以及用 `/verify` 確認變更在 app 中確實可用。[Evals](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s4) 使用真實任務來顯示 Claude 設定上的變更，會讓它的工作變好還是變差。 |
| **部署（Deploy）** | CI 耗時過長，原因是跑了超出必要的測試，或是工作要排隊等待可用的機器。PR 的數量多到人審查不完。 | **爬行**：CI 在每個 PR 上都跑相同的測試。工程師以人工並搭配 Claude 審查同事的 PR。作者修改後，再請求下一輪審查。**步行**：Claude [協助診斷 CI 失敗](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s5)，並使用團隊的 `REVIEW.md` [審查每個 PR](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s5)。工程師執行像 [`/ship`](https://code.claude.com/docs/en/ship-command) 這樣的 slash command 來開 PR，並讓 Claude 處理審查意見與失敗的檢查。每個 PR 都由一位 code owner 核准。在發布經理核准之前，會由一個 hook 擋下 Claude 透過 Bash 執行的部署指令。**奔跑**：團隊使用[測試影響分析（test impact analysis）](https://claude.com/resources/articles/agentic-coding-is-straining-ci-heres-how-we-scaled-test-impact-analysis-at-anthropic)來決定每個 PR 要跑哪些測試。[PR Steward](https://claude.dev/blog/the-work-after-you-open-a-pr/)（beta）負責處理審查回饋與失敗的 CI 檢查。[Claude Approvals](https://code.claude.com/docs/en/approvals)（beta）依據團隊設定的規則與風險等級，決定每項變更需要由誰核准，以及何時可由 Claude 核准。 |
| **維運（Maintain）** | 緊急事件要等人回應。新的漏洞在兩次掃描之間才被發現。 | **爬行**：人在警示與事件發生時逐一回應。資安掃描在發布或稽核前才執行。**步行**：當某項指標超出正常範圍時，由一支腳本以唯讀權限[啟動 Claude](https://claude.com/resources/articles/the-ai-native-sdlc-playbook#sd-s6)。Claude 進行調查並撰寫一份 `intent.md`，接著由服務負責人或值班工程師決定要立即修正、排入時程，還是駁回。[Claude Security](https://claude.com/product/claude-security)（beta）定期掃描程式碼、檢核自己的發現，並提出修補建議供人審查。**奔跑**：遇到嚴重問題時，Claude 可以開 PR 送審，或啟動預先核准的 runbook。[Claude Tag](https://claude.com/resources/articles/ai-ci-cd-on-call) 在 Slack 中擔任事件的第一線回應者，由人引導它並授權它的行動。團隊每修正一起事件、每發現一種漏洞類型，就新增一個對應的 eval。 |

## 步驟 3：修正你選定的瓶頸

用你自己的程式碼與管控機制，將你選定的解決方案套用在一項真實的變更上。完成這個步驟時，該變更已上線正式環境，你也可以把結果與基準值相比較。

### 為新流程做好準備

其中一個做法是舉辦工作坊，讓團隊一起開發一項功能。以下項目請及早開始準備，因為有些項目所需的時間比工作坊本身還長：

一項建立在既有 repo 上的核心功能，且該功能的產品負責人要在場。一份包含八項功能的產品需求文件（PRD）規模太大；而一人就能完成的變更，對一個 pod（四到六人組成的小組）來說又太小。

真實但經過遮罩處理的系統輸入範例，以及至少 10 個附有預期結果的驗收案例

放在 repo 中的政策與標準，每一項都有具名的負責人

所有參與者都具備 repo 與 CI 的存取權限，並有部署到正式環境的管道

你的工具與系統已取得資安、單一登入（SSO）與 connector 的核准

所有人都到場。只要有人遠端參與，就會變成一個人分享螢幕，平行作業隨之停擺。

在工作坊前兩天一起檢查這份清單。如果缺少文件或測試案例，就換一個使用案例。你在工作坊期間不會有時間另外建立它們。

### 執行這項變更

針對你選定的階段，依照步驟 2 的進程進行。先以手動方式為每個步驟下 prompt，再把運作穩定的步驟自動化。在強制執行一項政策之前，先把它寫成 skill。凡是沒有例外的規則，都各用一個 hook 來落實。

![在自動化之前測試 Agent 的三種方式示意圖。手動：你為每個步驟下 prompt，直到它能抓到你過去遇過的 bug。影子模式：Claude 只審查、不採取行動，直到審查者抓得到的嚴重問題它都不會漏掉。自動化：Claude 在你核准之前進行審查，若回退（revert）增加就暫停。](https://assets.claude.com/5203a5b59b0831064286980f2756027c94051433.png)

**新的 Agent 先以影子模式（shadow mode）執行：**

1. 用你的 eval 集為它評分。
2. 讓它評估線上的實際變更，但不採取任何行動。
3. 將它的產出與團隊的決策互相比對。

在 Anthropic，新的 AI 審查者都[從影子模式開始](https://claude.com/resources/articles/how-anthropic-secures-its-ai-native-software-development-lifecycle)，由人核准它們的評論，直到信任這位審查者為止。[Claude Approvals](https://code.claude.com/docs/en/claude-ship)（beta）也有一個僅觀察（observe-only）模式，用途相同。在你的第一項變更上線之後，影子模式仍可持續進行。每當你變更規則、skill 或模型時，都要重新跑一次 eval 集。

### 比較與擴展

將結果與基準值相比較，並記錄落差。接著，如果你在回退率持平的前提下達成了速度目標，就擴大納入更多團隊。

![上線 30 天後檢查試行是否成功的二乘二矩陣。15 天內上線且回退率未上升：推廣到更多團隊。15 天內上線但回退率上升：為漏掉的 bug 補上測試。花費時間更長但回退率未上升：重新檢視瓶頸。花費時間更長且回退率上升：退回影子模式。](https://assets.claude.com/0cfe6b77599c42167eff7cd77a8772832b014395.png)

**分享第一批團隊建立的標準。**當他們對一套框架達成共識時，主管應該支持它，並協助新團隊導入。沒有單一標準，各團隊就會各用各的方法。

所有團隊都使用相同的意圖格式、審查政策與核准關卡。在這些限制範圍內，各團隊可以自行決定工作方式，並提出對標準的修改建議。

把學到的經驗記錄在全公司都能使用的地方。為此，請將個人筆電上的私有設定，轉移成共用的 skills、plugins 與 managed settings。

為共用的 plugin 指定明確的負責人。我們建議由來自不同團隊的兩三位工程師擔任，負責核准內容並保持內容最新。至少要[指定一個人對設定與 plugin 擁有決定權](https://claude.com/resources/articles/how-claude-code-works-in-large-codebases-best-practices-and-where-to-start)。[Managed settings](https://code.claude.com/docs/en/plugins/org) 可以為所有人安裝這些 plugin。

## 這一切辛苦換來的獎賞？一個新的瓶頸。

修正一個瓶頸之後，往往會出現新的瓶頸。我們的副資安長（Deputy CISO）[寫道](https://claude.com/resources/articles/how-anthropic-secures-its-ai-native-software-development-lifecycle)，就他的經驗而言，對進行這項轉型的工程團隊來說，測試與 CI 是最令人頭痛的瓶頸。

但這並不代表你的努力白費了。每解決一個瓶頸，你就離完成 AI 原生 SDLC 的演進更近一步。

## 致謝

*感謝 Andrei Korchagin、Bernard Park、Morgan Westlee Lunt、Tom Deaney 與 Akshay Surve 審閱並協助完成本指南。*

---

## 附錄：常見問題

### 我們已經用其他工具追蹤工作了，一定要把所有東西都搬到 git 裡的 markdown 嗎？

不需要。目前使用的工具可以和 markdown 搭配使用。規格（spec）、工單（ticket）等產出物，每一項都選定一個 source of truth，再把兩份副本互相連結起來。可以先從每筆紀錄連結到對應的 commit 開始。

### 我們最後會不再閱讀程式碼嗎？

部分程式碼大概會。現在很少工程師會去讀組合語言，有些原始碼也可能走上同一條路。這件事沒有一體適用的答案，每個組織和團隊應該依照自己的需求決定。

### 要怎麼讓程式碼庫更方便 agent 閱讀和檢查？

Agent 需要兩樣東西：一是關於程式碼的脈絡，二是能確認工作是否正確的確定性檢查（deterministic checks），例如測試和 lint 規則。請依照程式碼庫的類型選擇做法。

如果是團隊經常修改的現代應用程式，可以請 Claude 讀過整個 repo，草擬一份地圖（map）。repo 負責人修正後合併進去，供後續步驟使用。這份地圖應該包含：

- 程式碼的主要區塊
- 每個區塊的建置與測試方式
- 團隊的慣例
- 新進工程師常遇到的問題

對舊系統（legacy）應用程式和 monorepo 來說，光有地圖可能不夠。請把最新的技術與非技術文件放在 Claude 存取得到的地方，例如 wiki。內容可以包括：

- API 文件
- 商業規則與邏輯
- 關鍵工作流程的運作方式

另外，也請量一下測試指令要跑多久。如果超過大約兩分鐘，就為打算修改的區塊找出一組跑得更快的子集。

### 我們的程式碼庫已經有幾十年歷史了，該從哪裡開始？

這是我們看過最困難的情況。不要從最脆弱的系統下手。先從小任務開始，例如提高測試覆蓋率、on-call 問題分流，或一次遷移作業。規模更大的工作，可以參考我們的指南〈[為 AI 驅動的程式碼現代化專案做好準備](https://claude.com/resources/articles/how-to-prepare-for-ai-driven-code-modernization-projects)〉。

### 我們只有一個非常龐大的 monorepo，Claude Code 能處理嗎？

可以，但 repo 越大，設定就要越謹慎：

- 先從一個套件或子系統開始。從該目錄啟動 Claude，讓它載入當地的 CLAUDE.md 和共用的根目錄檔案。
- 為每個區塊設定各自的測試和 lint 指令。
- 禁止讀取自動產生的程式碼和 vendored 程式碼。
- 加入程式碼智慧（code intelligence）外掛，讓 Claude 不必掃描檔案就能找到符號。
- 如果變更橫跨多個套件，先規劃好，並在同一個 session 裡完成。
- 共用設定指定一位負責人。

相關設定請見〈[大型程式碼庫指南](https://code.claude.com/docs/en/large-codebases)〉。導入與權責分工則可參考〈[我們談大型程式碼庫的文章](https://claude.com/resources/articles/how-claude-code-works-in-large-codebases-best-practices-and-where-to-start)〉。

### 我們的工作分散在許多 repo 和工具裡，Claude 要怎麼找到需要的資訊？

調整審查流程之前，先把 Claude 連接到一項變更會用到的各個系統：

1. 挑一個真實的變更，列出所有存有相關資訊的地方，例如 repo、追蹤工具和設計文件。
2. 在現有的存取規則下，讓 Claude 查詢每一個地方。
3. 用資深工程師答得出來的問題測試 Claude。如果答錯了，就修正工具，或移除過時的文件。

### 如果一項變更橫跨多個服務和團隊怎麼辦？

為這份規格指定一位負責人。每個團隊撰寫一份子規格，連結回主規格，並寫清楚該團隊負責的部分。開始建置前，比對各份子規格，找出缺漏和重疊之處。[playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook) 建議，只有在意圖（intent）橫跨許多 repo 時，才另外設立專用的 intent repo。
