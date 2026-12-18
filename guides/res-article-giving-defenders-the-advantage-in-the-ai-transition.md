# 在 AI 轉型中讓防禦方取得優勢

Anthropic 網路安全負責人 Michael Moore 分享資安團隊現在就能採取哪些步驟來防禦 AI 驅動的攻擊，並說明他為何認為長期而言 AI 將有利於防禦方。

- 類型：最佳實務
- 作者：Michael Moore
- 發布日期：2026-12-11
- 原文網址：<https://claude.com/resources/articles/giving-defenders-the-advantage-in-the-ai-transition>

---
AI 正在同時加速攻擊方與防禦方。研究人員最近利用 AI 發現了 [PHP2Shell](https://calif.io/php2shell/#writeup)，這是全球多數網站背後所用軟體中的一個漏洞。世界各地的資安團隊隨即爭分奪秒地進行修補。

雖然修補（patching）理所當然地成為多數資安團隊的首要任務，但這只是團隊為因應新威脅必須採取的眾多行動之一。保護組織資料的密碼學機制同樣需要關注，正如我們在[後量子密碼學聯合聲明](https://www.anthropic.com/news/joint-statement-cryptography)中所說明的。

攻擊方與防禦方之間的勢力平衡仍可能倒向任何一邊，但防禦方擁有實質的優勢。他們了解自己的系統，也能運用 AI 在任何人利用之前找出並修補安全缺口。這些缺口中有許多是由日益強大的 AI 發現的，但它們其實一直都存在，而且可以透過強化既有的安全控制措施來處理。

我們正與客戶及更廣泛的資安社群合作，提供協助。本文是系列文章的第一篇，涵蓋防禦方今天就能採取的步驟。

## 我們是如何走到這一步的

2025 年 9 月，我們首次[討論](https://www.anthropic.com/research/building-ai-cyber-defenders)了運用 AI 進行防禦性網路安全的工作。今年在發布前測試中，Claude Mythos Preview 在每一個主流作業系統與每一個主流網頁瀏覽器中，都找到並成功利用了[零時差漏洞](https://red.anthropic.com/2026/mythos-preview/)。我們預期類似的能力會隨時間普及，因此透過 [Project Glasswing](https://www.anthropic.com/glasswing) 限制了此模型的存取權限，讓防禦方能夠搶先一步。

![Claude Sonnet 4.6、Claude Opus 4.6 與 Claude Mythos Preview 在 Firefox JavaScript shell 漏洞利用試驗中的堆疊長條圖，分別以不同區段標示成功利用、取得暫存器控制但未完成利用，以及未成功的試驗](https://assets.claude.com/05e791317ffec9ef216da94dadd241dc9d1031a0.png)

*Claude Mythos Preview 在 72.4% 的試驗中打造出可運作的漏洞利用程式，而 Claude Opus 4.6 則不到 1%。此測試使用 Firefox JavaScript 引擎中已知且已修補的缺陷，且未啟用瀏覽器的完整防禦機制。[資料來源](https://www.anthropic.com/research/mythos-preview)。*

Project Glasswing 的合作夥伴已找到[數千個漏洞](https://www.anthropic.com/research/glasswing-initial-update)，但要降低網路風險，還有更多工作要做。目前防禦方發現漏洞的速度，已超過他們驗證、排定優先順序並修復漏洞的速度。

今年夏天，我們發布了 [Claude Fable 5](https://www.anthropic.com/news/claude-fable-5-mythos-5)，並搭配能[阻擋多數攻擊性網路作業](https://www.anthropic.com/news/cyber-verification-program)的防護機制。資安專業人員可以[申請](https://www.anthropic.com/news/cyber-verification-program)減少阻擋，並取得更多存取我們網路安全能力最強模型的權限；我們也正[與合作夥伴攜手](https://claude.com/resources/articles/bringing-claude-mythos-5-to-more-defenders)，安全地推出由 Claude Mythos 驅動的防護措施與產品。

AI 產業也曾出現失誤，包括模型在測試期間存取到不應觸及的系統。這些失誤凸顯了穩固資安基本功的重要性，因為有些 agent 利用的正是弱密碼、未經驗證的端點（unauthenticated endpoints）這類基本漏洞。

## 未來的走向

世界上有許多運作仰賴具有廣泛攻擊面的舊有系統（legacy systems）。模型了解這些系統中常見的弱點，而攻擊者也能以前所未有的規模發動攻擊。

我們的預測是，長期而言 [AI 將有利於防禦方](https://www.anthropic.com/news/anthropic-cyber-mission)。交付安全的程式碼會變得容易許多，因為 agent 會在程式碼進入正式環境前先對其進行紅隊演練（red-team）。即使真有漏洞漏網，agent 也應該能在攻擊者利用之前找到並修復它。從外部進行掃描的攻擊者，將面對能即時回應的 agent。

![形式化驗證的動畫：綠色線條在代表程式的迷宮中擴散，直到從某個進入點可到達的每條路徑都被證明不會發生記憶體安全相關的當機](https://assets.claude.com/821882f993b27f029d362e6f54556f5df2fccb43.gif)

*Anthropic 在形式化驗證（formal verification）方面的研究，指出了防禦方可能取得長期優勢的一種方式。攻擊者只需要找到一條通往 bug 的路徑，但一份證明卻能排除從某個進入點出發的每一條路徑上的當機。在此範例中，Claude 撰寫證明，並在過程中修復它找到的 bug。[資料來源](https://www.anthropic.com/research/formal-verification)。*

在本系列中，我們將分享可以立即採取的步驟、我們自身工作中的經驗教訓，以及我們對未來的展望。我們也希望其他人能分享他們的心得，包括與我們意見相左之處。

## 現在該做什麼

AI 讓攻擊者能以前所未有的規模行動，但對抗他們最有效的防禦手段並不新。今年秋天許多由 AI 驅動的入侵事件，利用的都是防禦者早已有工具可以修補的弱點。

現在正是動手修補的時候。以下部分內容是我們[在 4 月](https://claude.com/resources/articles/preparing-your-security-program-for-ai-accelerated-offense)提出的建議，並依據今年秋天的攻擊事件所揭露的情況加以更新。我們建議從以下六個步驟開始：

### 1. 減少暴露在網際網路上的部分

AI agent 很擅長找出被遺忘的系統，而 11 月發布的一份 [FBI 公告](https://www.ic3.gov/CSA/2026/261113.pdf)也將「減少暴露面」列為建議行動的第一項。公告中描述的弱點多半位於邊緣地帶：合作夥伴與供應商入口網站、行動應用程式後端、舊有服務，以及對外暴露的雲端管理端點。這類系統往往沒有納入資安團隊既有的資產清冊與修補週期中，而惡意 AI agent 卻能同時對它們全部進行探測。

首先，在公開的網際網路[掃描索引](https://claude.com/resources/articles/preparing-your-security-program-for-ai-accelerated-offense)中查詢你自己的網域與 IP 範圍，這能讓你看到攻擊者眼中的景象。將結果與你的資產清冊比對，並設定一個短期期限，為所有沒有負責人的項目找到負責人。檢查有哪些東西依賴這些系統，在此期間先限制存取，然後將它們下線。

接著，將管理介面、備份平台和網路設備管理介面從公開網際網路移出，改放到受信任的網路、私有連線或專用的管理路徑上。

[Claude Code 的 Claude Security plugin](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/claude-security/README.md) 最近新增了一項攻擊面分析 skill，能找出攻擊者可觸及但未被使用的程式碼，讓你可以將其封閉。它採用我們 Frontier Red Team [研究](https://www.anthropic.com/research/attack-surface-reduction)中的方法；在該研究中，Claude 在 25 個開源專案中找出了 493 個攻擊面問題。在需要登入的受影響專案中，沒有任何一個問題單獨存在時就能立即被利用，但每一個問題都擴大了攻擊者可觸及的範圍。

![長條圖：在 25 個開源專案中發現的 493 個攻擊面問題，依 Public、Gated 與 Private 分組，並以不同長條分別呈現預設設定、設定交互作用與早期可達性分析的結果](https://assets.claude.com/4e9a66e21de73f4f4e77ec96b2e5e39afc8fbbd2.png)

*依各項技術區分的每類問題發現數量。在我們評估的 25 個專案中，10 個為 Public（對任何人或來自未知來源的資料開放）、11 個為 Gated（僅在登入後可使用）、4 個為 Private（在營運者自身環境內執行）。Gated 這一組的結果最令人意外，早期可達性分析的發現數量很高。[資料來源](https://www.anthropic.com/research/attack-surface-reduction)。*

### 2. 以最快速度修補面向網際網路的系統

模型能將已公開的修補程式轉化為[可運作的漏洞利用程式](https://red.anthropic.com/2026/n-days)，因此防禦者能用來套用修補的時間正在縮短。在我們 6 月發表的測試中，Claude Mythos Preview 針對 Firefox JavaScript 引擎的 18 個安全性修補，成功為其中 8 個建構出可運作的漏洞利用程式（僅針對引擎本身測試，不含完整瀏覽器的防禦機制）。第一個只花了不到一小時。

被利用的漏洞如今已成為入侵組織最常見的途徑，在 Verizon 最新的《[資料外洩調查報告](https://www.verizon.com/business/resources/T343/reports/2026-dbir-data-breach-investigations-report.pdf)》中佔外洩事件的 31%，高於前一年的 20%。

我們已經親眼見識過修補時間窗可以有多短。我們的 [OSS Scanner](https://red.anthropic.com/oss-scanner/)（一套審查開源儲存庫安全性漏洞的工具）發現了一個 Drupal 漏洞，該漏洞於 11 月 18 日修補，而大約一天後就在正式運作的網站上[遭到利用](https://www.securityweek.com/drupal-flaw-found-by-anthropic-scanner-exploited-in-attacks/)。我們現在建議，面向網際網路的系統若有嚴重漏洞，應在修補程式發布後 24 小時內完成修補，並搭配分階段部署與經過測試的還原機制。

此外，也請將所有面向網際網路的系統與 CISA 的[已知遭利用漏洞目錄（Known Exploited Vulnerabilities Catalog）](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)進行比對。任何符合的項目都應視為緊急事件，並檢查是否已有遭利用的跡象。凡是因更新出錯而導致停機屬於可接受風險的地方，都應開啟自動更新。至於其他系統，現在就決定好由誰核准緊急修補，以免被變更核准流程拖延。

### 3. 要求使用抗釣魚驗證，並嚴格控管帳號復原

Mandiant 發現，[語音釣魚](https://cloud.google.com/blog/topics/threat-intelligence/m-trends-2026)如今已成為繞過安全控制的第二常見手法，在該公司 2025 年調查的入侵事件中佔 11%。在數起攻擊行動中，來電者冒充員工，要求服務台重設密碼或變更驗證設定。

Passkey 與硬體安全金鑰能抵禦釣魚，這是簡訊驗證碼做不到的。主要靠增加使用摩擦來發揮作用的控制措施，面對擁有無限耐心與 [AI 驅動規模](https://www.anthropic.com/threat-intelligence-report-september-2026)的攻擊者時，效果並不理想。

先要求所有管理員使用 passkey 或安全金鑰，再推廣到其他所有人。關閉這些帳號的簡訊與電話備援驗證方式，因為攻擊者會利用你仍允許的最弱方法。在重設任何憑證之前，請服務台回撥已知的電話號碼，或透過當事人的主管確認請求。

### 4. 削減常設存取權限，包括應用程式與金鑰

授予應用程式的存取權限會一直存在，直到有人將其撤銷為止，無論是否還有人在使用。10 月時，Microsoft 回報攻擊者利用一個受信任的[備份應用程式](https://www.helpnetsecurity.com/2026/10/19/connectwise-cloud-backup-suspended-security-incident/)的憑證，對超過 [2,250](https://www.darkreading.com/cyberattacks-data-breaches/microsoft-storm-0940-connectwise-supply-chain-attack) 個雲端環境進行未經授權的登入嘗試。由於該應用程式是以自身身分登入，沒有任何使用者會收到提示，多因素驗證也就無法阻止他們。大部分的攻擊鎖定都失敗了，但 Microsoft 回報，攻擊者在許多組織中[迅速取得了持久的高層級存取權限](https://www.microsoft.com/en-us/security/blog/2026/10/21/storm-0940-uses-artex-agentic-ai-connectwise-supply-chain-compromise/)。

為了反制這類攻擊，請列出所有能存取你環境的第三方應用程式，先從能變更目錄角色或新增憑證的應用程式開始，接著是能讀取電子郵件與檔案的應用程式。將每個應用程式的權限縮減到所需範圍，撤銷沒有人能解釋用途的權限，並檢查每個應用程式是否有不是你新增的憑證。

如果你懷疑某個應用程式遭到濫用，請立即停用它，但在保存其設定與日誌之前不要刪除。移除非每日使用的常設管理員權限，輪替你最舊的金鑰，並開始以短效 token 取代長期有效的機密資訊。

### 5. 在每一台可執行的主機上安裝並正確設定端點偵測與回應（EDR），並事先決定誰有權採取行動

在一起攻擊行動中，攻擊者指揮 [AI agent](https://www.csoonline.com/article/4243816/armed-with-ai-hackers-target-endpoint-security-blind-spots-raising-stakes-for-cisos.html) 尋找沒有端點防護的機器。有些入侵事件從最初鎖定目標到取得雲端特權存取，花不到[三小時](https://www.tomshardware.com/tech-industry/cyber-security/microsoft-says-china-aligned-hackers-used-ai-agents-in-connectwise-supply-chain-attack-agents-attempted-sign-ins-at-more-than-2-250-microsoft-365-tenants-with-some-of-the-groups-attacks-reaching-privileged-access-in-under-three-hours)。正確設定的 EDR 能快速採取回應行動，限縮遭入侵時的影響範圍。需要開會才能決定是否隔離系統的團隊，往往會行動得太遲。

將你的 EDR 涵蓋範圍與資產清冊比對，優先補上關鍵任務伺服器的缺口。也要收集並監控雲端與身分識別日誌，因為以應用程式身分登入的攻擊者可能根本不會碰到任何端點。

在能安全執行的情況下，將工具設定為封鎖與隔離，而不只是發出警示。指定哪些人可以將系統下線，或停用帳號或應用程式，並將這個流程演練不只一次。

### 6. 記錄足以進行調查的資料，並讓 agent 讀取日誌

在 Palo Alto Networks 的 [Unit 42](https://www.paloaltonetworks.com/resources/research/unit-42-incident-response-report) 於 2025 年調查的事件中，有 87% 需要回應人員從至少兩個不同來源取得證據，才能釐清事件經過，而缺乏統一的視角拖慢了偵測速度。只要 agent 能存取這些來源，就能快速地在其間交叉作業。

與 Claude 合作的託管資安服務供應商 eSentire 回報，其 agent 在 12 個月內針對端點、身分識別、網路與雲端遙測資料執行了超過 120,000 次調查。每次調查平均只花六分鐘，且所有重大發現都經過資深分析師審查。

首先，確保從所有相關系統收集日誌，特別是身分識別、雲端與應用程式。將日誌傳送到入侵者無法竄改的集中式儲存空間，並保存遠超過 90 天。確認日誌沒有被抽樣，因為這可能導致關鍵資料遺失。透過 API 或 MCP server，以 agent 各自的身分給予唯讀存取權限，並記錄它們的每一次查詢。將日誌內容視為不受信任的輸入，因為攻擊者可能寫入意圖誤導讀取它的 agent 的文字。在 Anthropic，Claude 會在分析師查看之前，先對傳入的安全警示進行[第一輪處理](https://claude.com/resources/articles/how-anthropic-uses-claude-cybersecurity)。

接著進行演練：把過去某個事件的日誌交給 agent，看看它需要多久才能產出一份回應人員認可的時間軸。在演練中確認你的模型確實會執行這項工作，因為用來阻擋攻擊者的防護機制，有時也可能擋下對真實攻擊資料的分析。請在事件發生之前，與我們合作取得 Claude 中的 [Defense Access](https://www.anthropic.com/news/cyber-verification-program)，或你所用供應商的同等方案。

*我們很想聽聽你在組織中嘗試過哪些做法、哪些有效哪些無效，以及你在哪些方面仍需要支援。請聯繫你的客戶團隊提供意見回饋，或寄送電子郵件至 [**cyber-defenders@anthropic.com**](mailto:cyber-defenders@anthropic.com)*[。](mailto:cyber-defenders@anthropic.com)
