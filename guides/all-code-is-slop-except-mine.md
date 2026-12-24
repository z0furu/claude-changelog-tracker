# 所有程式碼都是 Slop（除了我的）：All Code Is Slop (Except Mine)

在 AI Engineer Code Summit 2026 的演講中，SpaceXSI 的 Grok Bot 團隊工程師 Lauren Tan（poteto）分享了她個人單月向正式環境合併 3,127 個 PR、全團隊單月合併近 11,000 個 PR，卻仍將回滾率壓低至約 0.5%、且產品效能大幅提升的實戰方法論。她的核心論點非常務實：**要讓 AI coding agents 規模化且值得信賴，關鍵不是盲目自動化，而是投資在「程式碼庫架構、靜態分析、執行期與形式驗證」這些工程基本功**。

- 講者：Lauren Tan（[poteto](https://x.com/poteto)，Grok Bot @ SpaceXSI）
- 活動：AI Engineer Code Summit 2026
- 影片長度：17:31
- 發布日期：2026-11-14
- 原始影片：<https://www.youtube.com/watch?v=O_zcc6Xl12g>
- 官方整理頁：<https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine>
- 開源外掛參考：[cursor/plugins — pstack](https://github.com/cursor/plugins/tree/main/pstack)

---

## 核心重點速覽

1. **信任倒金字塔（The Poteto Pyramid）**：把工程時間優先投資在最上層、決定性最高的「程式碼庫設計（API／架構／重構）」與「靜態分析（Lint／型別／編譯器／測試／CI）」，再疊加「執行期與形式驗證」，最後才用少量文字規範（`AGENTS.md`、Rules、Skills）與人工審查處理真正需要判斷的決策。
2. **程式碼即記憶（Code is Memory）**：程式碼庫是 agent 最大的輸入來源，寫程式越來越像「園藝」——放任一個 workaround 或過時反模式留在 repo，下一個 agent 就會把它當成既定慣例大量複製。
3. **每次糾正都該固化成檢查或改設計**：Dune 框架在產品層全面禁用 React `useEffect`、透過 `electron-renderer/` 與 `electron-main/` 目錄與依賴圖分析封鎖跨層 import（連型別都不允許），並將程式碼註解從 65,824 條刪減至 1,227 條（禁用 99% 註解），改以 167 條具引導力的 lint 規則取代。
4. **把 70% Token 投入驗證**：透過 Feature Map＋自訂 CLI 讓 agent 用 Chrome DevTools Protocol 驅動真實 App 並產出截圖／影片，結合 TLA+ 模型檢查、Lean 演算法證明、Bombadil 屬性導向 UI 測試，以及 `pstack` Statechart 視覺化狀態轉換。
5. **先修好內迴圈，再建軟體工廠**：低信任的「寫出 slop → 人工找錯」迴圈若直接自動化，只會以倍數製造更多垃圾與浪費 token。先把「寫好碼 → 自測 → 修正」的內迴圈做穩，再接上外迴圈（Linear、Slack、排程、警報、發版自動 fuzz 並開修復 PR 自動合併）。

### 實戰效能對照（5 月上線初期 vs. 演講當時）

| 指標類別 | 測量項目 | 5 月 | 演講當時 | 變化幅度 |
| --- | --- | --- | --- | --- |
| 啟動速度 | 冷啟動（Cold launch） | 2,304 ms | 1,395 ms | **-39%** |
| 啟動速度 | 重新啟動（Relaunch） | 1,348 ms | 829 ms | **-39%** |
| 啟動速度 | 首次繪製（First paint, cold） | 2,268 ms | 1,379 ms | **-39%** |
| 打字延遲 | 長對話中位數（Long chat, median） | 8.4 ms | 2.9 ms | **-65%** |
| 打字延遲 | 長對話 P90（Long chat, p90） | 9.7 ms | 3.4 ms | **-65%** |
| 開啟與切換 | 開啟設定（Settings） | 112 ms | 92 ms | **-18%** |
| 開啟與切換 | 切換至短對話 | 88 ms | 49 ms | **-44%** |
| 開啟與切換 | 切回長對話 | 105 ms | 63 ms | **-40%** |
| 資源代價 | 視窗縮放／閒置記憶體／啟動 JS+CSS | 3.0 ms / 488 MiB / 2.0 MB | 6.9 ms / 545 MiB / 7.7 MB | +130% / +12% / +285% |

---

## 演講全文繁體中文翻譯

### 1. 把 Slop 變成黃金：單月 3,000 個 PR 與「質與量」的新規則（[0:00](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=1s)）

大家好，再次自我介紹，我叫 poteto（Lauren Tan），目前在 SpaceXSI 負責 Grok Bot。

先請大家快速舉個手：有多少人曾經看著別人寫的程式碼，心裡想著「這全都是 slop（垃圾程式碼）」？

好吧，我自己也這樣想過。

但今天，我要說服你們：**你可以把那些 slop 變成黃金。**

上個月我幹了一件有點瘋狂的事——我一個人向正式環境（production）交付了 3,000 個 pull requests（精確數字為 3,127 個，3 月至 10 月累計 10,732 個）。

![Lauren Tan 每月交付至正式環境的 PR 數量柱狀圖，從 3 月的 68 個成長至 10 月的 3,127 個，總計 10,732 個](./assets/media/fig-all-code-is-slop-01-prs.webp)

*圖：講者個人每月交付至正式環境的 PR 數量，從 3 月的 68 個一路攀升至 10 月的 3,127 個（總計 10,732 個）。*

在 AI agents 出現之前，我們其實不太在意程式碼產出「量」，除了少數極端特例。在我前一家公司，我們把那種極少數人稱為「寫碼機器（coding machines）」——像是 Bret Taylor，他最有名的事蹟就是在一個週末重寫了整個 Google Maps，生產力簡直不可思議。

但有了 agents 之後，**每個人現在都能成為一台寫碼機器**。我的核心論點是：現代軟體工程師真正的工作——或者說這個時代的新規則（the new meta）——在於想出辦法，讓你在**大幅提升生產力的同時，維持甚至進一步提升程式碼品質**。

為了達到這個境界，有些人喜歡稱之為「軟體工廠（software factory）」。但我喜歡把事情想簡單一點：我覺得這一切歸根究柢都只關於一件事——**信任（trust）**。

不是盲目的信任，而是**投資在你的 agent 所處的環境中**，讓你能真正相信你的 agents 會做出正確的事情。要走到這一步確實需要投入不少心力。我花了六個月才走到可以交付數千個 PR——其中還有很多是在我睡覺的時候合併上線——的狀態。但這絕對是做得到的，而且你們會比我花更少時間就做到。

那麼，就讓我們先從「如何從低信任環境，走向高信任環境」談起。

---

### 2. 信任倒金字塔與「程式碼即記憶」（[2:03](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=123s)）

這座**倒金字塔（The Poteto Pyramid）**，就是我思考「該把時間花在 agent 環境哪裡」的心智模型。

![信任倒金字塔（The Poteto Pyramid），由寬到窄依序為：程式碼庫設計、靜態分析、驗證、文字規範、人工審查，右側標示成本由上往下遞增](./assets/media/fig-all-code-is-slop-02-pyramid.webp)

*圖：The Poteto Pyramid（信任倒金字塔）——越上層越具決定性且邊際成本越低，越往下層成本越高。*

最上面的兩層是**決定性（deterministic）**的：

1. **程式碼庫本身（Codebase）**：包含良好的 API 設計、系統架構與重構。
2. **靜態分析（Static analysis）**：包含 lint 規則、型別系統、編譯器、各類測試與 CI。

你可以把這兩層結合起來，直接**約束 agent 能做什麼**，強迫它們在預設情況下就走上正確的路。

再往下一層是**驗證（Verification）**，包含執行期驗證（runtime verification）與形式驗證（formal verification）。它們是疊加在靜態分析之上的絕佳工具，能幫你抓出 bug、檢查系統中必須成立的性質（properties）與不變量（invariants），同時也能幫你確認 agent 是否真的理解你的目標與意圖。

最後，才是疊加少量**自然語言規範（Prose）**——像是 rules、skills、`AGENTS.md`——用來處理那些依然需要人工判斷（judgment）的灰色地帶；而最底部、成本最高的才是**人工審查（Human review）**。

我們先從最寬的那一層——**你的程式碼庫**——開始看起。

Agent 是根據它的「輸入」來產生輸出的，因此**輸入的品質至關重要**；而恰巧，**你的程式碼庫就是 agent 看到的規模最大的輸入之一**。所以，每當你糾正 agent 時，先別急著往 rules 或 `AGENTS.md` 裡多塞一行文字，先想想：**能不能把這次糾正做成一項決定性的程式碼檢查？** 因為寫進程式碼裡的規則可重現性高得多，也更值得你信任。

我最常用的一個比喻是：**你的程式碼庫就像一座花園。** 過去程式碼是一次幾個 PR 慢慢進來的。我還記得 2024 年進公司上班時，打開電腦要 review 同事寫的 3 個 PR；而今天，那個數字比較接近 **300 個**。現在每一位工程師背後都帶著數百甚至數千個 agent 組成的團隊，程式碼湧入的速度快到幾乎像是一道川流不息的河，甚至帶點有機生命體的感覺。

在這個比喻裡，你的程式碼庫、你設下的約束，以及你架起的護欄，就是這座建築的鋼筋水泥地基——agents 寫出來的新程式碼會沿著這些結構生長出來。從很多方面來看，現代軟體工程師的工作越來越像**園藝（gardening）**。

正因為程式碼庫是 agent 最大的輸入，任何留在裡頭的權宜之計（workarounds）、反模式（anti-patterns）、已棄用的舊程式碼（deprecated code）或技術債，都很可能會被下一個 agent 直接複製貼上——因為在它眼裡，那看起來就像是這個專案「既定的寫法」。這就像花園裡長了一株雜草或出現害蟲，還沒等你回過神，它就透過地下根莖蔓延到整個園區了。每一次複製，都會讓下一次複製發生的機率變得更高。

所以，你要讓你的程式碼庫盡可能保持純淨（pristine），確保 agents 永遠複製到的是好範例。這也是為什麼有時候你**還是應該讀一下程式碼**（或者請機器人「帶我走讀這段程式碼」），因為你決定留下來的程式碼，就是下一個 agent 的學習範本。

---

### 3. Dune 框架與可強制執行的架構約束（[5:00](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=300s)）

好，我們來看幾個真實案例。

**Dune** 是我們為 Grok Bot 打造的用戶端框架，用來落實前面提到的「有機架構（organic architecture）」理念。從純技術角度來說，它其實沒什麼神奇的地方——你可以把 Dune 想像成「Electron App 版的 Next.js」。但 Dune 真正有意思的地方在於：我們把過去開發桌面端應用程式累積的大量慘痛教訓，全部編碼成了框架內的約束條件與 lint 規則。

其中一條非常關鍵的教訓是：**任何需要「細微拿捏（nuance）」才能用對的東西，往往都會產出 slop。**

最經典的例子就是 React 的 `useEffect`。它當然有合法的使用情境，但極容易被誤用——大家常開玩笑說「用對 `useEffect` 需要拿個博士學位」。換句話說，它需要極高的判斷力與拿捏，而 **agents 並不擅長用好它**。

我們的解法非常乾脆：**在產品程式碼（product code）中全面禁用 `useEffect`**，只允許在 Dune 框架內部特定的 API 實作中使用。結果就是，這整類問題從根本上被徹底根除（categorically eliminated），我們再也不需要在 code review 時盯著它看了。

另一個很有趣的模式是**「透過目錄結構提供上下文（Context through directory structure）」**。

我們之前在 Cursor（同樣是一個 Electron App）看過一種反模式：agents 經常把主執行緒（main thread）的程式碼直接 import 進渲染執行緒（renderer thread），導致介面出現長任務（long tasks）與畫面卡頓（jank）。

所以在 Grok Bot 和 Dune 裡面，我們把它做成非常明確的慣例：我們直接把兩個頂層目錄命名為 `electron-renderer/` 和 `electron-main/`，光看資料夾名稱就讓 agent 清楚知道檔案歸屬；同時用我們的**相依圖分析器（dependency graph analyzer）與 lint 規則**，嚴格禁止兩者之間互相 import——**連型別（types）都不准**，共用型別一律抽到 `shared/` 裡。順帶一提，我在自己的副專案 `tibo.dog` 也用類似手法，把每個遊戲循環都會跑的檔案命名為 `src/sim/tick.hot.ts`，直接透過檔名傳遞「每個 tick 都會執行、不可配置記憶體（no allocations）」的上下文。

![Dune 的目錄結構與依賴邊界圖示，electron-renderer/ 與 electron-main/ 禁止互匯（連型別都不允許），共同引用 shared/；下方展示 tibo.dog 的 tick.hot.ts 命名慣例](./assets/media/fig-all-code-is-slop-03-directory.webp)

*圖：透過清楚的目錄與檔名直接為 agent 注入架構上下文，並以依賴圖分析與 lint 強制執行邊界。*

這些 lint 規則設定起來其實很簡單，卻直接幫我們省下一整類在 code review 時必須操心的事。

---

### 4. 用 Lint 規則取代 99% 的註解與隨意 Markdown（[6:56](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=416s)）

接下來講一個我觀察到滿令人驚訝的現象：agents 很愛用 Markdown——像是文件、程式碼註解、rules 或 skills——來**幫自己「沒做對的事情」寫合理化藉口**！或者不曉得你們遇過沒有：你只是做了一個小修正，結果 agent 過度反應（over-rotate），把它寫進文件當成一條永遠不能打破的鐵律。

我再舉一個 Cursor 時期的真實慘案。那時候 agents 超愛用命令式計時器（imperative timers）——像是 `setTimeout`、`requestAnimationFrame`、`requestIdleCallback`——拿來當作權宜之計（quick fixes）。為什麼？因為本質上它們在修補一個架構衝突：VS Code 的命令式風格（imperative style）與 React 的宣告式風格（declarative style）格格不入。結果我們的架構選擇，同時拖垮了用戶端與 agent 的表現。

只要你在 JavaScript 做過效能調校就知道：當系統大量且頻繁地建立、銷毀 timer，會觸發嚴重的垃圾回收（major garbage collection），造成明顯的延遲與卡頓。

但最糟糕的還不是這個——最糟的是，**agents 寫了一大堆程式碼註解來解釋「為什麼這個權宜之計是有道理的」**！9 月 9 日，一個 `setTimeout(() => release(id), 0)` 加上註解「`// release later, in case it comes back`」修掉了一個畫面閃爍（agent 還補充「不然會是個更大的改動」）；到了 10 月 3 日，這個寫法被複製進了共用模組；到了 10 月 17 日，專案裡已經蔓延出 **183 個計時器**，整個 App 的效能徹底受害。

在 Grok Bot，我們記取了這個教訓，做出了一個很激進的決定：**禁用 99% 的程式碼註解**（我們的註解數量從 7 月 31 日的 **65,824 條**，一路降到今天的 **1,227 條**；想參考做法的話，可以在 `github.com/cursor/plugins` 的 `pstack` 看到 `/no-comments`）。

![程式碼註解數量對比柱狀圖：7 月 31 日為 65,824 條，演講當時降至 1,227 條](./assets/media/fig-all-code-is-slop-04-comments.webp)

*圖：Grok Bot 團隊將程式碼註解從 65,824 條大砍至 1,227 條，並將做法開源於 `pstack` 的 `/no-comments`。*

為什麼要這麼做？
1. 註解極容易過時（go stale）。
2. 人類其實根本懶得看那一堆「註解垃圾（comment slop）」。
3. 它給了 agent 一扇逃生門，讓它有藉口因為「改動太麻煩」而跳過正確做法。
4. 最致命的是：**註解無法強制執行（not enforceable）**。那些出於善意寫下的警告——像是「我要提醒下一個 agent 別這樣做」——永遠不是你能真正信賴的防線。

所以在 Grok Bot 和 Dune 裡，我們改用 **lint 規則搭配非常清楚、有幫助的錯誤訊息**，直接在違規當下把 agent 導回真正的根本問題，而不是讓它繞路打補丁。

我們的總原則很單純：**每一次我們糾正 agent，就把它轉化為一條決定性的檢查，或者透過更好的 API 與架構從根本上消除這類問題。**（從 7 月到 11 月，我們的自訂 lint 規則從 **7 條**一路累積到 **167 條**。）當你把這件事重複做夠多次之後，你會發現 code review 時要留意的地雷越來越少；走到某個臨界點，你甚至會發現幾乎沒什麼需要人工審查的了，可以放心讓 agents 合併它們自己大多數的 PR。

![自訂 Lint 規則成長階梯圖：從 7 月 1 日的 7 條，一路遞增至 11 月 1 日的 167 條](./assets/media/fig-all-code-is-slop-05-lint-growth.webp)

*圖：每次糾正 agent 就轉成決定性規則或從架構根除——團隊自訂規則在四個月內從 7 條成長至 167 條。*

---

### 5. 執行期驗證：Feature Map 與自訂 CLI（[9:40](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=580s)）

好，接著談下一塊。**驗證（Verification）**同樣是讓 agents 更具自主性、同時拉高我們對成果信心的關鍵拼圖。

現在，我們的 code review 流程已經大幅精簡成**檢視驗證產物（verification artifacts）**——也就是影片、截圖、圖表與形式驗證結果。

最基礎的一層是**執行期驗證（runtime verification）**，說白了就是讓 agent 能夠親自把程式跑起來，並且使用和人類開發者一樣的除錯工具，例如 **Chrome DevTools Protocol（CDP）**。

![執行期驗證架構圖：左側為 Feature Map（功能清單、使用者到達路徑、驗證證據），右側為驅動真實 App 的自訂 CLI 指令範例](./assets/media/fig-all-code-is-slop-06-runtime-verify.webp)

*圖：透過 Feature Map 建立共同語彙，再搭配可重用的自訂 CLI 驅動真實 App 並擷取截圖作為驗收證據。*

在我們的執行期驗證 skills 裡面，有一個我們稱為 **Feature Map（功能地圖）**的東西。它基本上就像應用程式的網站地圖（site map），但完全是從「使用者的視角」列出產品有哪些功能、使用者怎麼走到那個功能、以及什麼能證明它運作正常。有了這份 Feature Map，當你跟 agent 說「左側邊欄那個小東西」時，它不用再亂猜——它為人與 agent 建立了**共同語彙（shared vocabulary）**。

同時，我們還在這些 skills 裡打包了**自訂 CLI**（例如 `app aria-click --accessible-name "Settings"`、`app snapshot`、`app screenshot proof.png`）。讓 agents 每次都重用同一套 CLI 與驅動程式（driver），不只大幅省下「重新摸索怎麼操作 App」的 token 消耗，這套 CLI 本身也是可測試的。（相關做法同樣可參考 `pstack` 中的 `/create-verification-skill`。）

---

### 6. 形式驗證（TLA+、Lean）與屬性導向 UI 測試（[10:50](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=650s)）

最近我們也開始探索**形式驗證（formal verification）**：

- **TLA+（模型檢查）**：用來為主要使用者流程建模並檢查所有狀態是否都符合規則，例如「跨多裝置、多平台的通知同步流程」。單純跑一次 App 只能測到眾多路徑中的一條，而 TLA+ 能窮舉檢查模型裡的所有狀態轉換。
- **Lean（演算法證明）**：用來對關鍵演算法撰寫數學證明並逐步檢查邏輯。舉例來說，我們自己寫了一套客製化虛擬化（virtualization）函式庫，我們就用 Lean 來證明演算法不會出現畫面閃爍（flickering）或抖動（jittering）的問題。

我們還在實驗這套方法（可參考 `pstack` 中的 `/create-formal-verification-skill`），整體看起來非常有潛力，也已經靠形式驗證抓出不少隱藏 bug。當然，它絕不是萬靈丹（silver bullet），我們把它視為 agent 環境中的「又一層防線」。

另外，我們也剛開始嘗試針對 UI 做**屬性導向測試（property-based testing）**——我們使用一個叫做 **Bombadil** 的函式庫，對操作中的介面持續驗證各項應維持成立的 UI 屬性，目前也已經幫我們抓到了好幾個 UI bug。

---

### 7. 把 70% 的 Token 花在驗證上，迎接測試黃金時代（[11:51](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=711s)）

把視野拉遠來看，我看到 Cindy Sridharan（`@copyconstruct`）的這兩則推文很有共鳴。六個月前（2026 年 5 月），她說那週有多個 AI 產生的 PR 帶著細微 bug 被合併進去，事後花了額外好幾天加上大量人工驗證才修好，讓她懷疑所謂的「開發速度」到底有沒有真的變快。

結果六個月後（11 月 5 日），她回顧當時的推文覺得很好笑，因為現在她完全不再遇到那些問題了——當初缺少的正是**驗證流程**。她估計自己**每天有 70% 的 token 消耗花在驗證 patch 上，只有約 20–30% 用在產生程式碼**。這完全符合我的切身觀察：我絕大部分的 token 用量同樣花在驗證上。

她還畫了一張完整的測試光譜圖，涵蓋從上線前（單元、功能、元件、Fuzz、屬性測試、形式驗證、靜態分析、變異測試、合約測試、效能與安全威脅建模等）、部署期（整合、Tap Compare、負載、Shadowing、Soak 測試）、發佈期（Canary、流量塑形、Feature Flag、異常追蹤），到發佈後（Profiling、Chaos 測試、Tracing、A/B 測試、真實使用者監控與值班體驗）。

仔細看這整張圖，**裡面沒有任何一項是我們過去沒見過的新奇黑科技**。它們全都只是紮實的軟體工程好工具——只是在過去，這些工具太難理解、太難撰寫、也太難維護，成本高到讓人望之卻步。**但 agents 把這筆成本大幅砍低了。** 我們正步入**軟體測試與驗證的黃金時代**，因為 agents 讓我們能以前所未有的徹底程度測試一切，而且在經濟上完全划算。

此外，形式化思維也能幫你更清楚地推敲「產品應該怎麼運作」，以及確認 agent 是否真的懂你的意圖。我在自己的 `pstack` 外掛裡做了一個新 skill 叫 **statechart**，能從**使用者的視角**把狀態機視覺化出來。我發現把這份狀態圖拿來搭配影片與截圖一起審查，比直接看 diff 好懂太多了。

---

### 8. 成果揭曉：單月 11,000 PR、0.5% 回滾率與全面加速（[13:32](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=812s)）

好，那投入這麼多之後，究竟能換來什麼回報？「應許之地」長什麼樣子？

在 Grok Bot 團隊，我們的開發速度正在起飛、而且持續加速：
- **單月近 11,000 個 PR**：團隊每月合併 PR 從 6 月的 809 個、7 月 1,784 個、8 月 4,203 個、9 月 5,648 個，一路飆升到 **10 月的 10,926 個**（五個月累計 23,370 個）。
- **每日穩定發版**：用戶端發佈節奏同步加快，目前大約**每天切出一個新的穩定版（stable release）**。
- **全員生產力提升**：不只核心團隊產出暴增，就連對專案脈絡沒那麼熟悉的偶發／路過貢獻者（casual / drive-by contributors）也能順利貢獻。10 月份全公司有 **227 人**至少貢獻了 1 個 PR（從 6 月的 15 人一路成長）。

看到這種加速，你心裡可能會想：「這不會天下大亂嗎？不會滿地都是 slop 嗎？」

事實正好相反：**PR 的相對回滾率（revert rate）反而越來越低，並穩定維持在約 0.5% 左右。**

但我覺得這整個高產出、高節奏最精彩的地方在於：**Grok Bot 的產品效能不退反進，在多個維度都比剛上線時更快！**

![Velocity without compromise 五欄效能對照表，顯示冷啟動減少 39%、長對話打字延遲減少 65%、切換對話減少 40-44%，以及記憶體與包體變化](./assets/media/fig-all-code-is-slop-07-perf.webp)

*圖：5 月上線初期與演講當時的效能實測對照——啟動速度、打字延遲與對話切換全面提速，同時誠實揭露視窗縮放、閒置記憶體與啟動資源體積的上升代價。*

從冷啟動（2,304 ms → 1,395 ms，-39%）、打字延遲（長對話中位數 8.4 ms → 2.9 ms，-65%）、開啟新對話，到切換對話（-40% 至 -44%），全部都變得更快。別忘了，Grok Bot 目前仍然是一個 Electron App——當然 Electron 有其效能天花板（我也確實偶爾在盤算要不要用 Rust 重寫），但它現在已經比市面上許多其他的 agent UI 快上一大截。對一個如此高產速、200 多人共同貢獻的 Electron App 來說，這成績相當不錯了。

---

### 9. 打造「軟體工廠」之前，先打好內迴圈地基（[15:11](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=911s)）

最後，在你一頭熱跳進去打造「軟體工廠」、想把寫程式、交付、部署通通自動化之前，我有一個明確的建議順序：

1. 每當你糾正 agent 時，**先從改善程式碼庫開始**。
2. 先加上一條 **lint 規則**，防止新的反模式再被寫進來。
3. 接著**清理掉程式碼庫裡既有的舊反模式**，避免下一個 agent 拿來當範本複製。
4. 確保你的**驗證機制**非常紮實。

這些工作本來就是自動化的必要前提。**如果你的內迴圈（inner coding loop）本來就在產出 slop，那麼把它自動化只會製造出更多 slop**——最後你只好不斷往問題裡砸入更多、更多、更多的 token，而大家都知道那有多燒錢。

![三個循環圖對比：低信任迴圈（人工驗證）、高信任迴圈（經由 Poteto Pyramid 後由 agent 自主驗證）、軟體工廠（在穩固高信任內迴圈之上接上自動化觸發器）](./assets/media/fig-all-code-is-slop-08-loops.webp)

*圖：「切勿自動化糟糕的迴圈」——先建立由 agent 自主驗證與修正的高信任內迴圈，再疊加自動化外迴圈。*

一旦你在程式碼庫、靜態分析、執行期與形式驗證上打好地基，你會驚訝地發現一切都水到渠成，在這些地基之上要蓋出自己的軟體工廠其實非常輕鬆。

等你準備好了，像 Grok Bot（`x.ai/bot`）就是很棒的**外迴圈（outer loop）**承載層：我們有各式各樣的 connectors 與 routines，可以承接來自 X 的使用者回饋、新建立的 Linear ticket、Slack 訊息、排程 cron、Datadog／Sentry 警報等事件，去觸發 Cursor cloud agents 與 projects，編排數百甚至數千個 agents 同時運作。

舉一個我們正在跑的真實案例：現在每當我們**切出一個新版本（cut a new release）**，Grok Bot 就會自動啟動一個新的 Cursor project，把整個新版本跑起來進行全面 fuzz 測試——像真實使用者一樣實際點擊操作整個 App 找 bug。每找到一個 bug，它就會自動開出修復 PR，**然後直接自動合併（automerge）**——聽起來很瘋狂對吧？

我們之所以敢這麼做，正是因為程式碼庫的地基已經夠穩固，PR 在預設情況下就傾向於高品質，現在我們合併的絕大多數產品程式碼，幾乎都不再需要深度的人工審查。

當你擁有紮實的工程基礎與良好的有機架構，你就能把 slop 變成黃金，**高速交付而不向品質妥協**。

我是 poteto，也叫 Lauren。再次感謝大家聆聽我的演講！
