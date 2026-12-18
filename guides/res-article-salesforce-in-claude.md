# 將 Salesforce 帶進 Claude

透過全新的 Salesforce in Claude 外掛，業務人員現在可以研究公司、準備通話、檢視銷售管線（pipeline），以及草擬 CRM 更新內容。

- 類型：Product updates
- 發布日期：2026-12-15
- 原文網址：<https://claude.com/resources/articles/salesforce-in-claude>

---
今天，我們正式全面推出 Salesforce in Claude（generally available）。這是一款與 Salesforce 共同打造的外掛，能在業務人員既有的 Salesforce 權限範圍內，把他們的客戶帳戶（accounts）、商機（opportunities）與銷售管線帶進 Claude。它內含 37 項 [skills](https://claude.com/resources/articles/skills)，涵蓋客戶經理（account executive）每天的工作，包括客戶研究、通話準備、管線檢視與 CRM 更新。

業務人員常常每天要花好幾個小時準備會議，或處理客戶會議後的後續工作，手動彙整分散在 Salesforce、電子郵件、通話錄音與 Slack 裡的資訊。有了這個新外掛，這些行政工作交給 Claude 處理，並在業務人員核准後更新 Salesforce。

這個外掛也內建兩個連接器（connector），只要管理員連接好 Salesforce、業務人員登入後，就能開始使用。透過 Salesforce 連接器，Claude 可以讀取 Salesforce 資料並據以採取行動：摘要某個客戶帳戶的往來歷史、更新商機、記錄通話，或建立後續追蹤任務。Slack 連接器則涵蓋交易頻道（deal channel）摘要與客戶團隊的討論串，skills 都能讀取和寫入。業務人員第一次使用這個外掛時，會有一個設定 skill 辨識他們使用的工具與連接器，並依照他們的職務與負責的客戶組合（book of business），建立一份量身打造的 Claude Artifact。

## 業務人員現在可以如何使用 Salesforce in Claude

**用一份簡報開啟一天。**每天早上，Claude 會送上一份個人化簡報，內容包括當天的會議、即將成交的交易、有風險的商機，以及需要回覆的未讀討論串。排程設定好之後，它會在背景執行，並且可以在任何有 Claude 的地方存取，包括外出時透過 Claude app 查看。業務人員可以直接從簡報中請 Claude 延後成交日期、變更階段或新增後續追蹤任務，Claude 就會在 Salesforce 中完成更新。每逢週五，簡報會總結這一週，並為業務人員的主管草擬一份進度更新。

**準備通話**。業務人員可以請 Claude 為下一場會議做準備，它會從 Salesforce、Slack 與電子郵件彙整出簡報：進行中的商機及各自的進度、客戶團隊本週討論了什麼、尚未回覆的討論串，以及先前通話中仍懸而未決的問題。如果它在這些討論串中發現尚未登錄於 Salesforce 的利害關係人，Claude 會將他們新增為該客戶帳戶的聯絡人。

**檢視交易並擬定成交計畫。** 指定某個商機後，Claude 會依照團隊採用的銷售方法論為這筆交易評分，考量資格審核（qualification）上的缺口、尚未接觸過的利害關係人，以及可能讓成交日期生變的因素。請它繼續往下做，它就會草擬商業論證（business case）與附有日期的雙方成交計畫（mutual close plan）、填寫資格審核欄位，並將缺少的利害關係人新增為聯絡人角色（contact role）。這一切在核准後都會儲存到該商機中。

**每場會議結束時，Salesforce 都已更新完畢。** 每次通話後，Claude 會把逐字稿或業務人員的筆記轉成一封後續追蹤郵件、一份發到 Slack 交易頻道的摘要，並草擬商機更新內容，例如下一步行動、階段與成交日期，供業務人員審閱。

**檢視管線並分享業績預測。** 業務人員可以要求查看管線概況，Claude 會建立一個互動式儀表板，顯示各階段的覆蓋率、最可能延宕的交易及原因，並可依客戶帳戶向下鑽研（drill-down）。業務人員可以直接從儀表板請 Claude 調整成交日期或變更階段，Claude 就會更新 Salesforce 中的紀錄。儀表板可以分享給主管階層或團隊，Claude 也能依照主管階層期望的格式草擬業績預測說明。業務主管則可以對整個團隊執行相同的檢視。

**建立在組織既有的權限之上** 
Salesforce 依然是正式紀錄系統（system of record）。業務人員使用自己的 Salesforce 帳密登入，Claude 只會讀取其權限允許的內容。預設情況下，Claude 在寫入每一項提議的變更之前，都會請業務人員核准。在 Team 與 Enterprise 方案中，我們預設不會使用您的資料訓練模型。

管理員只需為整個組織連接一次 Salesforce，並選擇哪些群組可以使用這個外掛。

## **業務團隊如何使用 Salesforce in Claude**

Anthropic 的客戶 GitLab、Siemens 與 Legora 已在其組織內部署 Salesforce in Claude，另有 14,000 名 Salesforce 業務人員在工作中使用它。以下是他們分享的 Salesforce in Claude 使用心得：

*David Eckstein，Legora 財務長*

*Alexa Vignone，Salesforce 總裁暨營收長*

## **開始使用**

[Salesforce in Claude](https://claude.ai/customize/plugins/id/a8c81f06-e5b9-4327-a57a-11c5fdf89b47%40anthropic-plugin-directory?via=directory) 已在 Team 與 Enterprise 方案中全面推出。要開始使用，先由 Salesforce 管理員在 Salesforce 中啟用，接著由 Claude 管理員新增這個外掛，並為整個組織完成一次連接。之後，業務人員就能用自己的 Salesforce 帳戶登入。我們為管理員準備了一份[設定指南](https://support.claude.com/en/articles/16952184-set-up-salesforce-in-claude-for-your-organization)，內含需求條件與完整操作說明。我們也為業務主管準備了一份[如何運用 Claude 經營高效業務組織的指南](https://claude.com/resources/articles/building-an-ai-native-revenue-organization)。

*本文已於 2026 年 12 月 15 日更新，說明 Salesforce in Claude 現已在 Team 與 Enterprise 方案中全面推出。*
