# 使用 Claude Code：HTML 超乎常理的有效性

Claude Code 團隊成員如何以 HTML 取代 Markdown，產出更豐富、更易讀又方便分享的成果，以及他們為什麼這麼做。

- 作者：Thariq Shihipar（Member of Technical Staff）
- 發布日期：2026-05-20
- 網址：<https://claude.dev/blog/using-claude-code-the-unreasonable-effectiveness-of-html/>

---

Markdown 已經成為 agent 與人類溝通時最主要的檔案格式。它簡單、可攜、具備一定的豐富文字能力，而且容易編輯。Claude 甚至已經變得相當擅長在 Markdown 檔案裡用 ASCII 畫圖表。

但隨著 agent 越來越強大，我發現 Markdown 這種格式的限制也越來越明顯。具體來說，超過一百行的 Markdown 檔案我就很難讀下去；我想用 Claude 產生更豐富的視覺化內容、色彩與圖表；我也希望能更輕鬆地分享這些產出。

此外，我也越來越少親自編輯這些檔案，而是把它們當成規格與參考檔案來用。真的需要修改時，我通常是下提示請 Claude 去改，這也讓 Markdown 最大的優點之一不復存在。

因此，我開始偏好以 HTML 取代 Markdown 作為輸出格式，也看到 Claude Code 團隊中有越來越多人採用這種模式。在這篇文章中，我會分享我們團隊為什麼使用 HTML，以及如何用它產出更豐富、更易讀的 Claude Code 成果。如果你想跟著做，也可以直接使用這些針對常見使用情境的 [HTML 檔案範本](https://thariqs.github.io/html-effectiveness/#code-review)。

## 為什麼要用 HTML？

對於我現在用 Claude Code 進行的這類工作，有幾個因素讓 HTML 比 Markdown 更適合，包括需要或涉及以下特性的任務：

### 資訊密度

![單一 HTML 檔案可以承載的八種資訊：表格、設計、插圖、程式碼、互動、工作流程、空間版面與圖片。](https://claude.dev/media/2adbcc628e8e032bd17f932e46641d462fb8409cc534d8383eff51b578b75c88.png)

與 Markdown 相比，HTML 能傳達的資訊豐富得多。它當然可以處理標題與格式等簡單的文件結構，但也能呈現其他各式各樣的資訊，例如：

- 使用表格呈現表格式資料
- 使用 CSS 呈現設計資料
- 使用 SVG 呈現插圖
- 使用 script 標籤呈現程式碼片段
- 使用 HTML 元素搭配 javascript + CSS 呈現互動
- 使用 SVG 與 HTML 呈現工作流程
- 使用絕對定位與 canvas 呈現空間資料
- 使用 image 標籤呈現圖片

在我看來，凡是 Claude 讀得懂的資訊，幾乎沒有哪一種是無法用 HTML 有效率地呈現的。這讓 HTML 成為一種非常有效率的方式，既方便模型向你傳達深入的資訊，也方便你審閱。

我發現，如果沒辦法這麼做，模型可能會在 Markdown 裡採取比較沒效率的做法，例如畫 ASCII 圖表，或是我最愛的例子：用 unicode 字元來估計顏色。

![在 Markdown 程式碼區塊中以 ASCII 呈現的調色盤：十六進位色碼旁邊放著一塊塊用來代替色票的網底字元。](https://claude.dev/media/518a129fc56fba5dedb9a99265322c521997219a152349f2bdb2fd6a8a307425.png)

*當 Markdown 是唯一選擇時，調色盤看起來就是這樣。*

### 視覺清晰度與易讀性

![同一份支付服務規格的兩種呈現。Markdown 版：一份 240 行、滿是標題與段落、需要一路捲動的檔案。HTML 版：一個頁面，包含 Overview、API 與 Rollout 分頁、延遲目標的重點提示框、各區域流量圖表，以及待解問題清單。](https://claude.dev/media/ba99cabcc8425efafb8240517951542dd40c825d1b902bc4ccdae9cef3981a22.png)

隨著 Claude 能夠處理更複雜的工作，它寫出的規格與計畫也越來越龐大。我發現自己通常不會真的讀完超過 100 行的 Markdown 檔案，更不可能讓組織裡的其他人去讀。

但 HTML 文件就好讀得多，因為 Claude 可以用視覺化的方式安排結構，透過分頁、插圖與連結，讓瀏覽體驗更理想。它甚至可以支援行動裝置響應式設計，讓你依照裝置尺寸以不同方式閱讀。

### 易於分享

Markdown 檔案相當難分享，因為大多數瀏覽器無法原生地妥善呈現它們。你往往得把它們當成附件，加到電子郵件或訊息裡。

只要把 HTML 檔案上傳，你就能[輕鬆分享連結](https://claude.com/resources/articles/artifacts-in-claude-code)。同事可以在任何想要的地方開啟，也能輕鬆引用。

如果你的規格、報告或 PR 說明是 HTML 格式，真的有人去讀的機率會高出許多。

### 雙向互動

![一個 checkout-button.html 頁面，內有 hover 動畫時間長度、縮放與陰影模糊的滑桿、彈簧緩動開關，以及「Copy as prompt」按鈕；複製出的數值貼到 Claude Code 後，由它更新 CheckoutButton.tsx。](https://claude.dev/media/6bd2866c31e53bad12b2d70bf74e4ad0de4067f464ecc6b33bc00d5d7ae4a8e6.png)

HTML 還可以讓你[與文件互動](https://x.com/trq212/status/2017024445244924382)；舉例來說，你可能會想請它加入滑桿或旋鈕來調整設計，或是讓你微調演算法中的不同選項，看看會發生什麼事。你也可以請它提供功能，讓你把這些變更複製成提示，再貼回 Claude Code。

在適合的情況下，你可以藉此針對手上正在處理的特定問題，建立專屬的編輯環境。

### 資料擷取

之所以用 Claude Code 來製作 HTML 檔案，而不是用 Claude.ai 或 [Claude Design](https://claude.com/product/design)，最大的原因之一就是 Claude Code 能夠擷取的各種 context。舉例來說，在撰寫這篇文章時，我請 Claude Code 讀過我的程式碼資料夾，找出所有我產生過的 HTML 檔案，加以分組與分類，然後製作一個 HTML 檔案，用圖表呈現每一種類型。你在這篇文章中看到的圖表，就是這樣直接產生的。

除了檔案系統之外，Claude Code 還可以透過你的 MCP（例如 Slack、Linear 等）、你的網頁瀏覽器（搭配 [Claude in Chrome](https://claude.com/claude-in-chrome)），以及你的 git 歷史記錄，找到更多 context。

## 開始使用

有一點值得一提：要讓 Claude 產生這樣的 HTML，你不需要做太多事。只要下提示請它「*製作一個 HTML 檔案*」或「*製作一個 HTML artifact*」就行了。重點在於知道你希望這個 artifact 做什麼，以及你可能會怎麼使用它。久而久之，[針對反覆出現的模式建立 skill](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/) 或許會是合理的做法，但一開始先從零下提示，是體會它在不同使用情境中如何運作的好方法。

## 使用情境

為了讓這個做法更具體，以下列出一些我認為使用 HTML 檔案比 Markdown 更合理的[使用情境範例](https://thariqs.github.io/html-effectiveness/)。你也可以在[這裡](https://github.com/anthropics/html-effectiveness)搭配這些使用情境的 GitHub 範例集一起看。

### 規格、規劃與探索

HTML 是一塊豐富的畫布，讓 Claude 能深入鑽研問題。當我開始處理一個問題時，我預期產出的不是一份簡單的 Markdown 計畫，而是一整組彼此相連的 HTML 檔案。舉例來說，我可能會先請 Claude Code 腦力激盪，針對不同選項做一些探索。接著我會請它進一步展開其中一個選項，也許製作 mockup 或型別介面的範例。最後，當我覺得差不多了，就請它撰寫實作計畫。等我對計畫滿意之後，我會建立一個新的 session，把所有這些檔案傳進去讓它實作。

進行驗證時，我也會請負責驗證的 agent 讀取這些檔案，這樣它對於需求就會有更全面的 context。

![一個標題為「Pick an approach」的 HTML 頁面，將三種 debounced search 的做法以卡片 A、B、C 並排呈現，每張卡片都有程式碼與優缺點；目前選取的是 B。](https://claude.dev/media/d4f2739204ee8c10555643038abdbf5783144dc4da089051100d49efd93da15f.png)

*探索：在同一個頁面中並排呈現多種做法與各自的取捨。*

**提示範例：**

- *我不確定 onboarding 畫面該往哪個方向走。請產生 6 種截然不同的做法，在版面、語氣與密度上做出變化，並以網格形式排在單一 HTML 檔案中，讓我可以並排比較。請在每一種做法上標註它所做的取捨。*
- *請在 HTML 檔案中建立一份詳盡的實作計畫，務必製作一些 mockup、呈現資料流，並加入我可能會想審閱的重要程式碼片段。請讓它容易閱讀與消化。*

**適合用於：**

- 探索以程式碼實作某項功能的其他方式
- 同時試驗多種視覺設計

### 程式碼審查與理解

程式碼在 Markdown 檔案中可能很難閱讀，但有了 HTML，我們就能呈現 diff、註解、流程圖與模組。你可以用 HTML 來理解 agent 寫的程式碼、審查程式碼，或是向審查你程式碼的人說明 PR。

![PR #482 的 HTML 程式碼審查頁面，顯示 lib/session.ts 的 diff，並在特定行旁附上頁邊註解，標記為 blocking、nit 與 nice。](https://claude.dev/media/73ee6f9cc3027b599d59b0c54dce81a62bc02fc9d1c22474d6909f22c68752fe.png)

*程式碼審查：呈現 diff，並附上標示嚴重程度的頁邊註解。*

**提示範例：**

*請製作一個描述這個 PR 的 HTML artifact，協助我進行審查。我對 streaming/backpressure 的邏輯不太熟悉，所以請把重點放在那裡。請呈現實際的 diff 並附上行內頁邊註解，依嚴重程度用顏色標示各項發現，並加入其他任何有助於清楚傳達概念的內容。*

**適合用於：**

- 建立 PR
- 審查 PR
- 理解程式碼中的某個主題

### 設計與原型

Claude Design 以 HTML 為基礎，因為 HTML 在設計上的表現力極強，即使你最終的呈現平台並不是 HTML。Claude 可以先用 HTML 勾勒出設計，再用你選擇的語言寫出來，無論是 React、Swift 或其他語言。

你也可以為互動製作原型，例如動畫、動作等。不妨請 Claude 製作滑桿、旋鈕等控制項，精準調出你想要的效果。

![一個網頁應用程式的設計 token 頁面：附有名稱與十六進位色碼的色票、字級比例、間距比例，以及 primary、secondary 與 ghost 按鈕。](https://claude.dev/media/e63f469938d9231d5081a2a5b0a654d1dfe1e714cca971b71e81781255a99904.png)

*設計：token 與元件以實際的樣貌呈現。*

**提示範例：**

*我想為新的結帳按鈕製作原型，按下去時會播放一段動畫，然後迅速變成紫色。請建立一個 HTML 檔案，提供幾個滑桿與選項，讓我嘗試這段動畫的不同設定，並給我一個複製按鈕，用來複製效果不錯的參數。*

**適合用於：**

- 建立設計系統 artifact
- 調整元件
- 將元件庫視覺化
- 製作動畫原型

### 報告、研究與學習

Claude Code 非常擅長綜合多個資料來源的資訊，並轉換成易讀的報告。你可以下提示請 Claude 搜尋你的 Slack、codebase、git 歷史記錄或網際網路，並用這些資訊產生容易閱讀的報告。

你可以把它整理成一份長篇 HTML 文件、互動式解說頁，甚至是一份投影片／簡報。請 Claude 使用 SVG 繪製圖表，協助將內容視覺化。

![一個標題為「How rate limiting works」的解說頁面，包含目錄、TL;DR、四個可摺疊且連結到原始碼行的請求路徑步驟、已讀取檔案清單，以及分頁式設定片段。](https://claude.dev/media/8190e029a7a24a3b92f02ec719cd7a76c6d21323abe0a878e34b1bf883dad609.png)

*報告：具備導覽、可摺疊步驟與分頁式程式碼片段的解說頁。*

**提示範例：**

*我不懂我們的 rate limiter 實際上是怎麼運作的。請閱讀相關程式碼，並產生單一 HTML 解說頁：包含 token-bucket 流程的圖表、3 到 4 個附有註解的關鍵程式碼片段，以及放在底部的「gotchas」章節。請針對只會讀一次的讀者進行最佳化。*

**適合用於：**

- 撰寫功能摘要
- 產生解說內容
- 草擬每週進度報告
- 建立事故報告
- 製作 SVG 插圖、流程圖與技術圖表

### 自訂編輯介面

有時候，光靠一個文字方塊很難描述你想要什麼。在這種情境下，我常會請 Claude 針對我正在處理的東西，幫我打造一個用完即丟的編輯器：它不是產品，也不是可重複使用的工具，而是單一 HTML 檔案，專門為這一份資料量身打造。

訣竅是最後一定要有匯出功能：一個「copy as JSON」或「copy as prompt」按鈕，把我在 UI 中做的一切轉換成可以貼進 Claude Code 或 commit 到檔案裡的內容。你仍然參與在迴圈之中，但這個迴圈會變得緊密許多。

![以表單形式呈現的 flags.yaml 編輯器，開關依 streaming 與 billing 分組，其中一個 flag 顯示相依性警告，並有一個「Copy diff」按鈕；剪貼簿中只有兩個變更過的 key，以及一段可貼到 Claude 的提示。](https://claude.dev/media/b8592b3b6ec79401ee1f46ac6aa9da9b96fb4b6ecd630c03eacf255211da9067.png)

**提示範例：**

- *我需要重新排定這 30 張 Linear ticket 的優先順序。請幫我製作一個 HTML 檔案，把每張 ticket 做成可拖曳的卡片，分布在 Now / Next / Later / Cut 欄位中。請先依你的最佳判斷預先排序。加入一個「copy as Markdown」按鈕，匯出最終排序，並為每個分類附上一行理由。*
- *這是我們的 feature flag 設定。請為它打造一個表單式編輯器，依領域將 flag 分組，顯示它們之間的相依關係，並在我啟用某個前置條件未開啟的 flag 時警告我。加入一個「copy diff」按鈕，只給我變更過的 key。*
- *我正在調校這段 system prompt。請製作一個並排編輯器：左邊是可編輯的提示，並醒目標示變數欄位；右邊是三個範例輸入，會即時重新呈現填入後的範本。請加入字元／token 計數器與複製按鈕。*

**適合用於：**

- 為任何東西重新排序、分流或分類（ticket、測試案例、意見回饋）
- 編輯結構化設定（feature flag、環境變數、有限制條件的 JSON/YAML）
- 搭配即時預覽調校提示、範本或文案
- 整理資料集：核准／拒絕資料列、為範例加上標籤、匯出選取項目
- 為文件、逐字稿或 diff 加上註解，並匯出這些註解
- 挑選難以用文字表達的數值：顏色、緩動曲線、裁切區域、cron 排程、正規表示式

## 常見問題

以下是關於搭配 Claude Code 使用 HTML，我最常被問到的問題，以及我在日常實務中摸索出來的習慣：

### 這樣不是比較沒效率嗎？

雖然 Markdown 使用的 token 通常較少，但我發現，HTML 額外的表現力，加上我真的會去讀的機率高出許多，整體而言讓我得到更好的產出。有了 Opus 4.7 的 1MM context window，增加的 token 用量在 context window 中其實不太感覺得到。

### 你現在什麼時候會用 Markdown？

老實說，我幾乎所有事情都已經完全不用 Markdown 了，不過我大概算是相當極端的 HTML 極大化主義者。

### 這就是你取代規劃的方式嗎？

我發現，與其只有單一一份計畫，我傾向針對計畫的不同部分／階段準備幾個不同的 HTML 檔案。舉例來說，我可能會用 HTML 製作一份實作計畫，再做另一個檔案來探索 UI，最後製作一個列出所有設計的 HTML 元件。我通常會保留這些檔案，作為日後的參考，也用於驗證。

## 與 Claude 保持在同一個迴圈中

說了這麼多，我使用 HTML 而不是 Markdown 的真正原因，是它讓我覺得自己更能與 Claude 保持在同一個迴圈中。隨著 Claude 承擔的工作越來越多，我注意到自己讀計畫時不再那麼仔細，而我想要一種方式，能持續參與它所做的選擇，而不是直接全部交出去。結果 HTML 正好就是這樣的方式。我現在比以往任何時候都更覺得自己參與其中。

開始使用 [Claude Code](https://claude.com/product/claude-code)。

*本文由 Member of Technical Staff Thariq Shihipar 撰寫，表達其個人對於搭配 Claude Code 使用 HTML 檔案的看法與喜愛*。
