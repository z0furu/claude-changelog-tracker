# Claude Tag 現已在 Slack 正式推出

像標記隊友一樣在 Slack 中標記 @Claude，或讓它監看頻道，與你的團隊一起分流、調查並完成工作。

- 類型：Product updates
- 發布日期：2026-12-08
- 原文網址：<https://claude.com/resources/articles/claude-tag-generally-available-in-slack>

---
![Mila 在 Slack 中請 @Claude 彙整本週的回饋，Claude 回覆一份已完成的檢查清單](https://assets.claude.com/2d4ad15aee741526041fa24df17a825b7e721d37.png)

Claude Tag 現已在 Slack 正式推出（generally available）。你可以在討論串中標記 **@Claude**，直接在團隊平常溝通的地方把工作交給它。

邀請 Claude 加入頻道後，它就能理解頻道中的對話和討論串，所以不需要有人說明來龍去脈，它也能直接加入討論或接手工作。Claude 會像團隊的另一位成員一樣參與，並隨著新訊息調整做法。你的團隊可以一起引導它，它也能從別人中斷的地方繼續做下去。

目前全球 100 多個國家、超過 20,000 個組織每週都在使用 Claude Tag。自從 6 月推出最初的 [beta](https://www.anthropic.com/news/introducing-claude-tag) 版本以來，我們又新增了多項功能和管理控制項。使用者現在可以讓 Claude 在處理自己的請求時使用他們的[個人連接器](https://claude.com/docs/claude-tag/concepts/personal-connectors)，也可以把它加入群組私訊。管理員現在可以在 [Slack Connect 頻道](https://claude.com/changelog/claude-tag-slack-connect)中啟用 Claude Tag。Enterprise 方案的管理員還能使用委派管理功能，以及目前為 beta 版的 [Claude Tag API](https://claude.com/changelog/claude-tag-api)，用來管理 Claude Tag 及其存取權限。

## 團隊能在討論串中完成哪些工作

Claude 會根據頻道近期的訊息、它的記憶，以及團隊給它的指示，判斷何時該介入。它會為每個頻道保留筆記，頻道成員可以修正這些筆記。時間一久，它就會累積團隊運作方式的脈絡，並據此判斷是否要在[未被標記的情況下加入討論](https://claude.com/changelog/claude-tag-reads-the-channel)。如果要關閉這項行為，請把頻道設定為「Only when @-mentioned」（僅在被 @ 提及時）。

只要直接跟 Claude 對話、給它具體指示，它就能承擔更多貴組織特有的行為和角色。例如，已連接 GitHub 的工程團隊可以回報一個 bug，然後[收到一份 pull request 草稿](https://claude.com/resources/articles/claude-tag-guide-for-startups)。連接 Snowflake 這類資料倉儲後，頻道中的任何人都能用一般口語提出資料問題，並[取得查詢語法和圖表](https://claude.com/resources/articles/self-service-data-analytics-in-slack-how-anthropic-deploys-claude-tag-for-ad-hoc-questions)，我們自己的團隊就是這樣使用的。

![Theo 在 Slack 中向 @Claude 詢問每週註冊數，Claude 回覆一張連續四週成長的長條圖](https://assets.claude.com/c1d6c7c8e49ddc9d0a9ed0dd6c574e5eeb8608fd.png)

許多團隊已經把 Claude 設定為第一線回應者，負責分流和調查 on-call 警報、bug 回報與支援請求。它的事故調查中，大約每五件就有四件是在沒有人標記它的情況下開始的。

[設定好讓它監看警報](https://claude.com/docs/claude-tag/admins/setup-oncall)之後，Claude 就能用你已連接的工具進行調查。它接手一則警報後，通常會在一分鐘內回覆。

Carvana 工程與分析資深副總裁 Alex Devkar 表示：「我們的團隊正在使用 Claude Tag，從 Slack 中的一則正式環境警報開始，一路進行調查、提出 pull request、經過人工審查，最後解決問題。」由於 Claude 協助團隊處理反覆出現的根本原因，而不是一次又一次清除相同的警報，Carvana 零售科學頻道的警報量[下降了 56%](https://claude.com/customers/carvana)。

Anthropic 內部一項新服務曾有大約 44 個測試停止執行。Claude [追查到原因是當天早上開啟的一個 feature flag](https://claude.com/resources/articles/ai-ci-cd-on-call)，並在團隊還原該設定後，確認錯誤率已回到基準水準。

## 在可控且透明的情況下推廣使用

![指派存取權限的表格，給予 #eng-oncall 和 #incidents 唯讀監看權限](https://assets.claude.com/22fa64d14946379153dbc4b5f754024ee181830a.png)

Claude 一開始沒有任何存取你外部系統的權限，管理員每新增一個連接器，都可以決定要開放給哪些頻道使用。在連接器分頁中，為某項服務儲存的第一組憑證會套用到整個 Slack。每位成員也可以連接自己的帳號，例如行事曆、雲端硬碟或 CRM，讓 Claude 能為他們做更多事。Claude 可以設定為在頻道中以[它自己的服務帳號](https://claude.com/resources/articles/agent-identity-access-model)運作，這些帳號會出現在各工具的稽核紀錄中；而 Claude 使用某位成員自己的連接器所做的任何操作，都會記錄在該成員名下。

由 Anthropic 代管的頻道工作階段會在沙箱中執行，管理員新增的憑證不會放進沙箱裡。在預設情況下，Claude 可以搜尋它沒有加入的公開頻道。Owner 可以限制這項搜尋權限，而且搜尋範圍不包含私人頻道。

在 Owner [加以限制](https://claude.com/docs/claude-tag/admins/restrict-access)之前，已配對工作區中的任何人都能標記 Claude。在訪客頻道和 Slack Connect 頻道中，Claude 預設為關閉，必須由管理員啟用。頻道中的權限檢查器也可以標示或阻止 Claude 即將執行的動作。

把 Claude 加入 Slack 不會按席次收費。在頻道和群組私訊中的工作會依用量計費，並在可用的情況下受[支出上限](https://claude.ai/admin-settings/usage/claude-tag)管控。從已連接帳號發出的一對一私訊，則會計入該使用者的席次，不受上述上限約束。

![相對於全組織上限和各頻道上限的支出狀況，其中 #eng-oncall 已接近上限](https://assets.claude.com/b0c88c2a4f09b887f90cd69a92c7134ae23e1919.png)

## 開始使用

Claude Tag 適用於 Team 和 Enterprise 方案。Owner 只要配對工作區並設定支出上限，就能[設定並啟用 Claude Tag](https://claude.ai/admin-settings/claude-tag)。Team 方案需要先購買用量點數。

採用零資料保留（zero data retention）、客戶管理加密金鑰，或 Claude Code 與 Cowork 的 HIPAA 設定的組織無法使用 Claude Tag，它也不支援資料駐留（data residency）。Claude Tag 不在 BAA 的涵蓋範圍內，因此只能用於不涉及受保護健康資訊（PHI）的工作。詳細內容請參閱[說明中心](https://support.claude.com/en/articles/15594475-what-is-claude-tag)以及[安全與資料文件](https://claude.com/docs/claude-tag/concepts/security-and-data)。

建議從一個繁忙的分流或 on-call 頻道開始：先把 Claude 加進該頻道，然後在下一個請求出現時標記它。
