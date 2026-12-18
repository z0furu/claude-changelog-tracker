# 將 QuickBooks 財務平台帶進 Claude

Intuit 推出 QuickBooks 與 Accountant Suite 兩款 plugin，讓企業和會計師可以在 Claude 中管理帳務，並在變更儲存前先行審核。

- 類型：產品更新
- 發布日期：2026-12-08
- 原文網址：<https://claude.com/resources/articles/intuit-quickbooks-in-claude>

---
今天，我們推出 [QuickBooks in Claude](https://claude.ai/plugins/id/0be2c5a5-bebd-4f0d-b854-4637f5d25f16%40anthropic-plugin-directory) 與 [Intuit Accountant Suite](https://claude.ai/plugins/id/6e25549e-5a3e-491e-88c5-2ea0e502a4b1%40anthropic-plugin-directory) 兩款 plugin。它們是我們和 Intuit 合作打造的，服務對象是小型企業主，以及為這些企業提供服務的會計師。透過 QuickBooks plugin，企業主可以請 Claude 替交易分類、核對帳戶、管理帳單，並為逾期發票草擬催款提醒，再於變更儲存前審核並核准。Intuit Accountant Suite plugin（beta）則讓會計師在同一個地方管理所有客戶的帳務，並套用自家事務所的作業標準。

現有的 QuickBooks connector 涵蓋報表、開立發票與薪資查詢。新的 plugin 則進一步提供總帳（general ledger）的讀寫權限。總帳是記錄企業所有交易的主要帳冊。這是 Intuit 首度讓客戶透過 AI 合作夥伴直接在總帳中作業。你透過 QuickBooks in Claude plugin 執行的操作都會記錄在 QuickBooks 中，所有資料都集中在同一處。

## QuickBooks in Claude 能做什麼

**設定帳戶。** 如果你是 QuickBooks 新手，這個 plugin 可以引導你在幾分鐘內建立帳戶。接著，它會協助你連結銀行帳戶和信用卡，並匯入 Shopify、PayPal、Stripe、Square 等系統的銷售資料。從 Claude 開始使用的 QuickBooks 新客戶中，有 62% 在第一週內就連結了銀行帳戶。

**補齊落後的帳務。** 如果你已經落後了好幾個月，可以請 Claude 使用 QuickBooks in Claude plugin 逐筆處理銀行交易明細（bank feed），把累積未處理的交易分類，將交易與發票和帳單配對，並依據銀行對帳單核對帳戶。

**教它了解你的業務運作方式。** 如果某個供應商的款項總是歸在同一個類別，可以告訴 Claude 把它記下來當作規則。每條規則都要經過你核准才會生效。

**收款。** 你可以詢問哪些客戶的發票逾期未付，它會幫你草擬提醒信件。你也可以確認手上的現金是否足以支付薪資和各項帳單。

**掌握經營狀況。** 你可以要求查看損益表或現金流量，再深入追查任何看起來不對勁的地方。「為什麼這個月的支出增加了？」就是個不錯的起點。

**管理客戶的帳務。** 透過 Intuit Accountant Suite plugin，會計師可以依照自家事務所的標準，在同一個地方管理所有客戶。Claude 可以協助處理交易分類、對帳單核對等例行工作，會計師則在變更儲存前加以核准。這個 plugin 目前在美國以 beta 版提供。

## 你的帳務與資料，始終由你掌控

工作由 Claude 執行，所有變更都要經過你審核並核准才會儲存。每項變更都有一個可追溯的 ID，連結到產生它的那段對話，讓你看得到 Claude 提出了哪些建議、你又核准了哪些。你的帳務始終保存在 QuickBooks 中。要與 Claude 分享哪些資料由你決定，你也可以隨時中斷 plugin 的連線。

## 企業如何使用 QuickBooks in Claude

單靠使用者自行發現，就已經有超過 85,000 家企業用過 QuickBooks in Claude，其中 80% 是回頭使用者。許多企業用它來管理財務，客戶已完成超過 120,000 次對帳。對帳是每月都要做的工作，必須把帳冊和銀行往來紀錄逐筆核對，非常講究準確度。
