# 推進 Claude for Microsoft 365

Claude for Outlook 現已在所有付費方案中正式推出，與 Claude for Excel、PowerPoint 和 Word 並列。

- 類型：產品更新
- 發布日期：2026-12-16
- 原文網址：<https://claude.com/resources/articles/claude-for-microsoft-365-enterprise>

---
[Claude for Outlook](https://marketplace.microsoft.com/en-us/product/WA200010724?tab=Overview) 現已在所有付費方案中正式推出，加入既有的 [Claude for Excel、PowerPoint 和 Word](https://marketplace.microsoft.com/en-us/product/WA200010725) 行列。

我們也重新設計了 Word 中的修訂標註（redlining）功能，並改善 Claude 在 PowerPoint 中製作簡報的方式。

### Outlook、Word 與 PowerPoint 的新功能

**Outlook 中的郵件與會議。** Claude 能協助你快速掌握未讀郵件並草擬回覆。這次更新後，當草稿不符合你的寫作風格時（例如太正式或太冗長），你可以直接告訴它，並將這些意見儲存下來，套用到之後的郵件草稿。我們也新增了對週期性會議的支援。

**Word 中的修訂標註。** 我們希望讓 Claude 所做的編輯更容易追蹤，尤其是處理合約的法務團隊。現在，它的追蹤修訂會集中列在同一處，讓你逐一接受或拒絕。另外還有一個擴充側邊欄，會將這些編輯顯示在你的對話旁邊，方便你針對任何一項修改提出疑問。

![顯示追蹤修訂的螢幕截圖](https://assets.claude.com/5e911ef188dcd5372ad34a3fab6a625252e2e868.png)

*Claude 現在會將所有追蹤修訂集中列在同一處，並在對話旁的擴充側邊欄中顯示編輯內容。此螢幕截圖使用示範資料產生，僅供說明之用。*

**PowerPoint 中的簡報製作。** Claude 現在更能遵循你公司的範本，並為你的資料挑選合適的圖表。它也能同時處理多張投影片，以它製作的第一張投影片作為整份簡報其餘頁面的風格指南。

![顯示 Claude 在 PowerPoint 中運作的螢幕截圖](https://assets.claude.com/64fc467f059229331bce9025e993c389d5c23b60.png)

*示意螢幕截圖，呈現 Claude 正在製作 PowerPoint 簡報。*

*Abhirath Sharma，Bain & Company TSG 產品管理經理*

*Sanjay Subramanian，PwC US Anthropic 聯盟負責人暨執行董事（Principal）*

### 為資安團隊提供的管控功能

在 Enterprise 方案中，你的資安團隊可以透過 [Compliance API](https://support.claude.com/en/articles/13015708-access-the-compliance-api) 檢視增益集（add-in）的工作階段，或將活動紀錄串流至你自己的 [OpenTelemetry collector](https://support.claude.com/en/articles/14447276-configure-a-custom-opentelemetry-collector-for-office-agents)。他們也可以使用客戶自管金鑰（customer-managed keys）加密增益集資料。如果你使用 [Microsoft Purview](https://claude.com/resources/articles/microsoft-purview-sensitivity-labels)，還可以選擇哪些敏感度標籤（sensitivity labels）禁止存取。

### 開始使用

管理員可以從 Microsoft 365 系統管理中心安裝這些增益集。其中一個上架項目涵蓋 [Excel、PowerPoint 和 Word](https://marketplace.microsoft.com/en-us/product/WA200010725)，另一個則是 [Outlook](https://marketplace.microsoft.com/en-us/product/WA200010724?tab=Overview)。如需協助規劃部署，請[與業務團隊聯繫](https://claude.com/contact-sales)。

透過 Amazon Bedrock、Google Cloud Vertex AI、Microsoft Foundry 或自有閘道（gateway）使用 Claude 的客戶，現在也能從 [Enterprise Admin Console](https://claude.com/docs/office-agents/admin-console)（beta）管理這些增益集。
