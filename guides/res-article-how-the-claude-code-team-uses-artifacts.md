# Claude Code 團隊如何使用 Artifacts

有些 artifact 只在短時間內派上用場，有些則會成為團隊反覆回頭使用的長期工具。本文說明 Claude Code 團隊如何區分這兩種 artifact，以及如何讓長期使用的那些保持在最新狀態。

- 類型：最佳實務（Best practices）
- 作者：Kevin Martin
- 發布日期：2026-12-16
- 原文網址：<https://claude.com/resources/articles/how-the-claude-code-team-uses-artifacts>

---
十月時，Claude Code 團隊建立並分享了一個「Project Tracker」artifact，裡面記錄團隊的整體目標、里程碑、負責人與規則。同一天，我們也請 Claude 做了另一個 artifact：一份會議簡報，協助我們為專案的第一階段做準備。那場會議結束後，我們就再也沒打開過那份會議簡報，但 tracker 至今仍持續更新、持續被引用。它是一份「活的」唯一事實來源（source of truth）。

![專案追蹤 artifact 的螢幕截圖](https://assets.claude.com/e2fcc9186bdc2f2b2212997db50350b89891e7d3.png)

*一個 Project Tracker artifact，顯示團隊的目標、里程碑、負責人與規則。*

在請 Claude 為我們建立 artifact 之前，我們會先問：它會維持多久的參考價值？活的 artifact（living artifact）是團隊會依賴的東西，需要有負責人並持續維護，而這些維護工作我們常透過 routine（Claude 依排程執行的任務）交給 Claude 處理。至於短暫的 artifact（ephemeral artifact），下週就不會有人再打開，不需要投入那麼多心力。

![會議簡報 artifact 的螢幕截圖](https://assets.claude.com/4fa8c10794e03b1cc40a102c50116d676accedd5.png)

*一個用來準備專案第一階段的會議簡報 artifact。*

本文將介紹我們團隊製作的兩種 artifact 及各自的範例、routine 與即時資料如何讓活的 artifact 保持最新，以及在捨棄短暫的 artifact 之前，有哪些東西值得保存下來。

## 先問一個 artifact 會維持多久的參考價值

[artifact](https://claude.com/features/artifacts) 是 Claude 為你製作的任何東西，可以是文件、儀表板、原型，或是小型的互動工具。雖然你能建立的 artifact 類型五花八門，但我們發現它們通常可以歸為兩類：

1. 短暫的 artifact：只在短時間內有用，不會被維護，隨著時間推移就被擱置一旁。
2. 活的 artifact：能長期提供價值，經常被維護或連接即時資料，並且常被引用或查看。

要快速判斷某個 artifact 屬於哪一類，只要問：「這個 artifact 會維持多久的參考價值？」

這兩種 artifact 我們都做了很多，有時候一開始是其中一種，後來又慢慢變成另一種。下表列出兩者的差異：

|  | 短暫 | 活的 |
| --- | --- | --- |
| 用途 | 支援某個特定時刻，例如一場會議或一次審查 | 支援持續進行的工作，例如一個專案或一次產品上線 |
| 誰會打開它 | 你和少數幾個人，只在那個時間點 | 會有人持續回來查看，即使只有你自己 |
| 資料 | 一份快照 | 透過 Claude Data 即時取得，或由 routine 更新，並顯示最後更新時間 |
| 維護 | 無 | 指定的負責人，或一個 routine |
| 何時結束 | 有人根據它採取行動之後 | 它所支援的計畫結束時 |
| 範例 | 會議簡報或頁面、上線時程、審查簡報、mockup | 計畫或專案 tracker、常設儀表板、參考頁面 |

## 短暫的 artifact 服務短期目的

我們會為了單一、通常為期不長的目的建立短暫的 artifact，例如驗證某個假設，或向審查者做簡報。以下是幾個例子：

### 驗證假設

團隊中有位工程師想了解產品上線期間時間都花在哪裡，於是 Claude 做了一個時程 artifact 幫他們把這件事視覺化。其中有些長條比其他長條長得多，工程師因此提出了一個假設，但當他們請 Claude 驗證時，結果發現假設並不成立。

這個 artifact 只在 Claude 驗證假設時更新過一次，之後就沒再動過。

![時程 artifact 的螢幕截圖](https://assets.claude.com/16488e0498f9fab2ca3e1ad00c307e39734886ce.png)

*一個時程 artifact，顯示產品上線期間的時間分配。*

### 臨時的彙整區

十月時，我們邀請了一些 Claude Code 社群成員到辦公室。我們想直接聽聽使用者如何運用 Claude Code，以及產品還有哪些地方可以改進。來賓提供回饋時，我們就請 Claude 把回饋加進同一個 artifact。到了當晚結束時，所有回饋都已集中在一處並依類別整理好，讓我們能找出共同主題並開始著手處理。

![活動回饋 artifact 的螢幕截圖](https://assets.claude.com/1de8a379ee0c74915e9c8e2837d17fe96867002a.png)

*一個收集社群活動回饋的 artifact。*

我們在 Claude Meetings（beta）中使用白板時也是這樣做。和 Claude 一起加入通話時，我們會請它開一個白板，把正在進行的討論視覺化，並記錄大家的想法。這個白板通常會成為下一次工作討論的原始素材，處理完之後我們就會把它丟掉。

![將會議討論視覺化的 artifact 螢幕截圖](https://assets.claude.com/f21c90d1f3eeefb1a55d530766ff18c6e48ad515.png)

*Claude Meetings（beta）的白板，將通話中的討論視覺化。*

### 審查簡報

有時候我們會請 Claude 建立一個 artifact，說明一批送出審查的變更。它會從基本原理開始介紹這些變更，方便通常對背景所知不多甚至一無所知的審查者理解。等這批變更合併之後，這個 artifact 就會被捨棄。

![審查簡報 artifact 的螢幕截圖](https://assets.claude.com/c62292ee8033878b1645ee41ef7d6e30e471820d.png)

*一份將一批變更視覺化的審查簡報。*

### Midput：介於輸入與輸出之間

我們的使用者研究（UXR）團隊把 Claude 在輸入與輸出之間做出的半成品稱為「midput」。

在軟體開發中，輸入通常是一個點子或假設，midput 是一個原型 artifact，而輸出則是一份正式的 CR（前提是原型經得起考驗）。

![原型 artifact 的螢幕截圖](https://assets.claude.com/7b5425dc4435ba6050e5108bf582102db2a034c0.png)

*一個幫助團隊驗證點子的原型 midput。*

團隊中有位工程師在動手打造一個有許多開放設計選擇的東西之前，先請 Claude 把所有設計決策整理到同一個 artifact 上。每一項都附有說明、圖表、範例，以及 Claude 的建議與佐證。

隔天早上，這位工程師送出了自己的選擇，其中有幾項推翻了 Claude 的建議，接著 Claude 就開始在 repo 中實作。這個 midput 已經完成了它的任務，而工程師也很喜歡這種格式，於是請 Claude 把它存成一個 skill，以後可以再次執行。

![設計決策 artifact 的螢幕截圖](https://assets.claude.com/7db1f577a6345349ad038086c92e769f23858891.png)

*一個附有 Claude 對每項選擇之建議的設計決策 artifact，之後被存成一個 skill。*

## 活的 artifact 讓人有理由一再回來

有些 artifact 只要它所支援的工作還在進行，就會一直有用。以下每個例子都透過 routine 或來自 connector 的即時資料保持最新。

### 一份隨時更新的文件

團隊討論某個專案或計畫的進度時，會直接指向它的 tracker。大家以編號來指稱待辦事項，並在每週回顧中附上 tracker 的連結。Claude Tag 中的 routine 會讓它保持最新，我們也會記錄每一次變更，因此能留下事情如何隨時間演變的歷史紀錄。

### 常設儀表板

我們推出產品時，資料科學團隊會用 Claude Data 建立一個儀表板 artifact。這個儀表板透過 connector 拉取即時資料，讓我們能追蹤 KPI 與趨勢線。這個儀表板 artifact 會成為團隊了解該產品的參考依據，我們也會一再回來查看。想追蹤其他指標時，只要請 Claude 加上去就好。

![常設儀表板 artifact 的螢幕截圖](https://assets.claude.com/55ab6a2765a9e474685bcdbf444ab83bc56f6436.png)

*一個透過 connector 拉取即時資料的常設儀表板 artifact。*

### 個人審查佇列

我們有位工程師需要審查大量關鍵變更，他們維護了一個 artifact，列出所有等待他們審查的變更。這個 artifact 會顯示每項變更的前後狀態，包括 UX 流程的小段影片。Claude 透過排程任務（scheduled tasks，原稱 routines，目前為 research preview）讓它保持最新。

![個人審查 artifact 的螢幕截圖](https://assets.claude.com/c672828e7f12748d0e91474c9fb1db135c35bfad.png)

*一個顯示每項變更前後狀態的個人審查佇列。*

### 讓活的 artifact 保持最新

- 單一連結：每次發布的更新都會成為同一個 URL 下的新版本，而且新的 session 也能更新既有的 artifact。
- 即時資料：artifact 可以在每次有人造訪時呼叫 connector。預設情況下，這些呼叫使用的是每位檢視者自己的 connector，而不是發布者的。
- 儲存資料：artifact 可以在多次造訪之間保存資訊，可以是每位檢視者各自的資料，也可以是團隊成員共用的資料。儲存空間預設上限為 100MB。如果需要更多空間，我們建議你使用獨立的後端，並透過 connector 對外提供。
- 排程任務（原稱 routine）：你可以讓排程任務指向一個已發布的 artifact，讓它保持最新。請在雲端執行 routine，這樣即使負責人的筆電闔上，它也能持續執行。

以上大多數功能在 Claude Code 以及網頁版與桌面版 Claude app 中皆可使用，適用於付費方案。

## 捨棄短暫的 artifact 之前，先保存 prompt 或版面配置

在上面列舉的幾個例子中，artifact 的保存期限都有限，但我們保留了其中一部分以便日後重複使用。

那位請 Claude 把所有設計決策整理到同一個 artifact 上的工程師（見「Midput」一節），把這個格式保留成可以再次執行的 skill。另一位使用者研究員建立了一個 artifact 來探索問卷中的自由填答內容。它一開始只是一份快照，但其中的主題清單與篩選器值得保留，所以隔天就被移到團隊的常設研究工具中。

![問卷探索 artifact 的螢幕截圖](https://assets.claude.com/38486f8517bb2bebcf4c164c28c07a7aeed274e5.png)

*一個依主題探索問卷自由填答內容的 artifact。*

在放手讓一個短暫的 artifact 離開之前，先檢查它的 prompt 或版面配置是否值得保留。

## 開始使用

要建立 artifact，只要向 Claude 提出需求，並描述你想看到的內容。拿到第一個版本後，你可以直接用日常語言要求修改。

如果你從來沒做過，可以從這裡開始：

```typescript
Make an artifact that shows [what you want to see].
```

活的 artifact 還需要維護。你可以用兩種方式來設定：

- Connector 會在每次有人打開 artifact 時帶入即時資料。
- 排程任務會讓 Claude 定期更新 artifact。

請求建立活的 artifact 時，可以這樣寫：

```text
Make an artifact my team can use daily. Pull live data from [connector], and show when the data was last refreshed.
```

如果你的團隊也會製作 artifact，歡迎告訴我們你們保留了哪些、丟掉了哪些，以及我們能做些什麼，讓 artifact 對你和你的團隊更好用。

*感謝 Erik Olesund、Jane Leibrock、Celeste Ridlen、JB Lau、Euan Lau 與 Lily Zhao 讓我介紹他們的工作，也感謝 Aleksandra Todorova、Addy Osmani 與 Lydia Hallie 協助審閱。*

*本文中的所有圖片僅供示意，不包含任何真實資料或資訊。*
