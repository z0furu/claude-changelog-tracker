# Claude Enterprise 支援 Microsoft Purview 敏感度標籤（MIP）

將貴公司用於檔案與電子郵件的分類，套用到員工使用 Claude 的方式上。

- 類型：Product updates
- 發布日期：2026-12-09
- 原文網址：<https://claude.com/resources/articles/microsoft-purview-sensitivity-labels>

---
Claude Enterprise 現已支援 Microsoft Purview 敏感度標籤（MIP），讓您能將公司原本用於檔案與電子郵件的分類，套用到員工使用 Claude 的方式上。您可以在 Microsoft 365 connector 與 Claude for Microsoft 365 中封鎖帶有標籤的內容；透過 inference hooks 即時檢查上傳到對話與專案的檔案；並可在 Compliance API 中回溯查看已上傳檔案的標籤。

此外，security center 現已正式向 Claude Enterprise 推出，管理員也能透過 Admin API 與 Compliance API（beta）檢視組織內的 connectors。

### 在 Microsoft 365 connector 與 Claude for Microsoft 365 中封鎖帶有標籤的檔案與電子郵件

Owner 現在可以選擇要封鎖哪些 Microsoft Purview 敏感度標籤。只要在 Organization settings 中連結您的 Microsoft Entra 租用戶並選取標籤，Claude 就不會在 Microsoft 365 connector 或 Claude for Excel、PowerPoint、Word 與 Outlook 中處理帶有這些標籤的檔案與電子郵件。同一份清單同時適用於 Microsoft 365 connector 以及各個 Office 應用程式的增益集。

當 Claude 嘗試透過 Microsoft 365 connector 開啟遭封鎖的檔案或電子郵件時，Claude 收到的會是一則通知，而不是內容本身。在增益集中，使用者會看到一則訊息，說明 Claude 無法用於該文件或電子郵件。封鎖標籤並不會變更任何人在 Microsoft 365 中的存取權限。

標籤封鎖仰賴 Microsoft 所回報的標籤，並未涵蓋所有檔案或介面，因此請參閱 [Help Center](https://support.claude.com/en/articles/18549037-block-files-and-email-from-claude-by-sensitivity-label) 以進一步了解其限制。

### 使用 inference hooks 檢查上傳到對話與專案的檔案

[Inference hooks](https://support.claude.com/en/articles/16059458-inference-hooks-overview) 能將 Claude 連接到貴組織既有的資料安全工具。透過目前處於 beta 階段的檔案檢查（file checks）功能，當有人在對話或專案中附加檔案時（包括統一 Claude 體驗中的對話），您的工具就能根據檔案的 Microsoft Purview 敏感度標籤或其內容，決定允許或拒絕該檔案。遭拒絕的檔案不會被儲存，也不會傳給 Claude。

規則由您在自己的工具中設定。對於既有的 inference hook 客戶，檔案檢查預設為關閉，而傳送檔案內容則是另一項獨立設定，因此您可以只檢查標籤，而不必傳送檔案本身。檔案檢查並未涵蓋所有檔案或所有 Claude 介面。關於哪些會檢查、哪些不會，請參閱我們的[說明文件](https://platform.claude.com/docs/en/manage-claude/inference-hooks-file-checks)。

### 在 Compliance API 中查看已上傳檔案的標籤

您的團隊也能在使用者上傳檔案後查看其標籤。對於 Word、Excel、PowerPoint 與 PDF 檔案，Compliance API 的 Activity Feed 中的上傳事件，現在可以包含從檔案讀取到的敏感度標籤 ID。並非所有標籤或上傳都在涵蓋範圍內。這些 ID 會出現在上傳事件的一個新欄位中，因此您的 SIEM 可以從同一個 feed 讀取，不需要新的端點。舉例來說，您可以針對 Highly Confidential 標籤的 ID 設定警示。

### 在 security center 中檢視您的安全態勢

除了敏感度標籤之外，security center 現在也已正式向 Claude Enterprise 客戶推出。它會將貴組織的 Claude Enterprise 設定與 Anthropic 的組態最佳實務進行比對。您可以查看每項控制措施的狀態、為 Claude 無法檢查的控制措施記錄證明（attestations），並下載 PDF 報告。透過角色型存取控制，您現在可以建立自訂角色（例如安全稽核員），讓相關人員能檢視 security center，而不必將他們設為 Owner。[進一步了解](https://support.claude.com/en/articles/18246629-review-your-organization-s-security-posture-with-the-security-center) security center。

### 在 Admin API 與 Compliance API 中檢視組織的 connectors

管理員現在可以使用 Admin API 與 Compliance API，查看組織中每個 connector 的設定方式、建立者，以及最後更新者。此功能以 beta 形式提供給 Claude Enterprise，但不包含符合 HIPAA 規範（HIPAA-ready）的組織。

### 開始使用

標籤封鎖已正式向 Claude Enterprise 推出；而[檔案檢查](https://platform.claude.com/docs/en/manage-claude/inference-hooks-configuration)、[Compliance API](https://platform.claude.com/docs/en/manage-claude/compliance-content-data#sensitivity-labels) 中的標籤 ID，以及 [connector 可見性](https://platform.claude.com/docs/en/api/beta/organization/connectors)則處於 beta 階段，實際可用情況因組織而異。
