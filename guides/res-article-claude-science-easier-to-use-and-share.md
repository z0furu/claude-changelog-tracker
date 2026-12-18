# 讓 Claude Science 更容易使用與分享

研究人員現在可以在 Claude 中，將 Claude Science 與其他專案和工具搭配使用。

- 類型：產品更新
- 發布日期：2026-12-15
- 原文網址：<https://claude.com/resources/articles/claude-science-easier-to-use-and-share>

---
Claude Science 將從獨立 app 移入網頁版與桌面版 Claude，核心功能也一併移入。你可以搜尋科學資料庫、在自己的運算叢集上執行長達數小時的分析與 GPU 工作，並把原始資料轉成可重現的圖表。每張圖表都附有產生它的程式碼，方便你檢查結果是怎麼得出的。

移入 Claude 之後，[Claude Science](https://claude.com/product/claude-science) 也變得更容易使用。Team 與 Enterprise 方案的使用者現在可以分享自己的工作，讓同事從你停下的地方接手。不需要另外安裝軟體；設定完成後，你也可以從另一台電腦或 Claude 行動 app 查看長時間執行中的分析進度。

Claude Science 已在天文物理、化學與物理等領域使用：

- 天文物理：建立了第一張全天紫外線地圖。它先合併並校準多份各自只涵蓋部分天空的巡天資料，再推測約三分之一從未觀測過的區域。整個過程花了數天，人工處理則需要數週。
- 化學：在 25 分鐘內處理並判讀了一份例行品管樣本的原始資料檔。結果與實驗室自行處理的結果相符：測得純度為 96.4%，實驗室的數值為 96.33%。
- 物理：只用一個簡單的提示就算出九迴圈（nine-loop）散射振幅，比先前的紀錄多一個迴圈。曾參與創下先前紀錄的一位物理學家驗證了這個結果。

我們會持續加入專為科學研究打造的新功能。如同本月稍早已通知 app 使用者與管理員，獨立的 Claude Science app 在 Pro、Max、Ultra 與 Team 方案中可使用至 2026 年 12 月 16 日，在 Enterprise 方案中可使用至 2027 年 1 月 8 日。

## 如何移轉現有工作

app 停止提供存取後，你在 Claude Science app 中的工作不會被刪除。這些工作儲存在安裝 Claude Science app 的電腦或伺服器上，而不是在你的 Claude 帳號中，因此 Anthropic 無法自動移轉。若要將專案、對話、檔案與專案記憶移入 Claude，請在使用過該 app 的電腦上前往 [claude.ai/move-claude-science](https://claude.ai/move-claude-science)。

- Pro、Max 與 Ultra 方案：你可以隨時移轉工作。
- Team 與 Enterprise 方案：可能需要先由管理員允許移轉工作。

如果你曾連接實驗室機器或運算叢集，需要[重新設定](https://claude.com/docs/claude-science-in-claude/your-own-compute)。

## 適用範圍

Claude Science 目前為 beta 版，已包含在付費方案中，價格不變。

- Pro、Max 與 Ultra 方案：前往 claude.ai/science 開啟。
- Team 與 Enterprise 方案：由擁有者在組織設定中開啟，且可能需要管理員允許連線到實驗室的電腦。之後成員即可前往 claude.ai/science 開啟。如果你的組織目前還無法使用，請參閱我們的常見問題。

**生命科學研究**

加入[生命科學 plugins](https://claude.com/docs/claude-science-in-claude/connectors-and-skills)，就能讓 Claude 連接 PubMed、UniProt 與 GEO 等資料庫。從事生物研究的組織也可以[申請](https://claude.com/form/life-sciences-verification-program)加入我們的 [Life Sciences Verification Program](https://www.anthropic.com/news/life-sciences-verification-program)。這項計畫會調整 Claude 使用的安全防護機制，讓組織團隊能進行範圍更廣的工作。
