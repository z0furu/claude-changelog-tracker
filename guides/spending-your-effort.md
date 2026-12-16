# 使用 Claude Code：把 effort 花在刀口上

effort 究竟是什麼、在 Claude Code 中何時該用哪個等級：內容來自我自己對三個建置任務的測試，以及針對 Opus 5.5 與 Fable 5.1 在 Terminal-Bench 3.0 上表現的深入研究。

- 作者：Thariq Shihipar（Member of Technical Staff）
- 發布日期：2026-09-25
- 網址：<https://claude.dev/blog/spending-your-effort/>

---

我們最新的 Claude 模型最棒的地方之一，就是在 Claude Code 中能隨 effort 調整行為，又不會[破壞 prompt cache](https://claude.dev/blog/lessons-from-building-claude-code-prompt-caching-is-everything/)。不過，我也收到許多使用者對此的疑問：[effort 到底是什麼](https://claude.com/blog/claude-model-and-effort-level-in-claude-code)？什麼時候該用哪個 effort 等級？我們又為什麼需要 effort？

為了回答這些問題，我決定深入研究各項評測（evals），並針對一般工作自行測試 effort 的效果。

整體而言，我發現 effort 很適合用來調節 Claude 要做多少驗證與邊界情況測試，以及要運用多少自己的判斷。在驗證與邊界情況測試較有用的領域，例如硬體、程式碼審查與資安，額外的 effort 會帶來更好的結果。

至於一般的軟體工程，我採用的循環是：先讓模型訪談我，接著用低 effort 實作，審查它做出來的東西，再用高 effort 執行驗證。

## 什麼是 effort？

概括來說，effort 是讓模型大致了解你希望它在這項任務上花費多少運算量。這與你對任務難度的評估有一定的關係。

可以這樣想：如果有人要你連續花 12 個小時做一件事，你可能會認為對方就是要你把它做完，而且要非常努力地做。如果有人要你在 1 小時內完成同一項任務，你會盡量交出符合需求的最佳版本，並預期之後再從那裡迭代。

或者，你可能會提出異議，說這項任務*至少*需要 3 小時，然後花 3 小時把它完成。

你應該用同樣的方式看待 effort。Claude 一定會盡力合理地完成你的任務，但 effort 越高，Claude 就會採取越多獨立行動來進行判斷與驗證。

## Effort 曲線

Fable 5.1 與 Opus 5.5 的 effort 曲線是我們至今最好的：每提高一個等級，基準測試分數與 token 消耗量都會隨之上升。

![僅限 Terminal-Bench 3.0：Opus 5.5、Fable 5.1、Opus 5 與 Fable 5 的嘗試通過比例，對照每次嘗試的 token 中位數（對數刻度），從 low 到 max 的每個 effort 設定各有…](./assets/media/fig-spending-your-effort-01-effort-curve-tb3.svg)

*圖：僅限 Terminal-Bench 3.0：Opus 5.5、Fable 5.1、Opus 5 與 Fable 5 的嘗試通過比例，對照每次嘗試的 token 中位數（對數刻度），從 low 到 max 的每個 effort 設定各有一個資料點。Opus 5.5 在每個設定下得分都最高，從 low 的 36.6% 到 max 的 65.7%；Fable 5.1 在每個設定下的得分都高於 Opus 5 與 Fable 5。Opus 5.5 在 high 的表現與 Fable 5.1 在 max 的表現相當（58.9% 對 58.0%），token 用量卻只有一半。Fable 5 從 xhigh 到 max 則停在 43.4%，不再上升。*

*Terminal-Bench 3.0，每個模型都使用相同的 70 項任務（排除 4 項 GPU 任務）。Opus 5.5 的執行時間晚了約三週，回應上限為 128k tokens，且無法存取 GitHub 或 PyPI；Opus 5 的 max 是其 effort 為 120 的那次執行。*

但這在實務上代表什麼？為了評估這一點，我在不同的 effort 等級下嘗試了數項任務，並仔細研讀了基準測試結果。

## 搭配 effort 進行建置

了解模型如何運作的最好方法就是做實驗。我用 Opus 5.5 在幾個不同的 effort 等級下執行相同的任務，藉此了解它會做哪些工作。我在各式各樣的工作上都做了這項測試，這裡則用幾個簡單的示範例子來說明。

### 規格不足的建置任務

如果我要求 Claude「打造一個個人健身與運動追蹤 app」，effort 會大幅改變這個 app 的完整程度，但也會讓 Claude 在過程中做出更多選擇。在低 effort 下，這個健身 app 只有一份紀錄和一張簡單的圖表。在較高的 effort 等級下，app 會更複雜，細節也更多。到了 max effort，還會出現一張熱度圖。

*互動式圖表：Claude 根據一行提示詞，分別以 low、medium、high 與 max effort 打造的健身 app，每個版本都會自行導覽展示。* 請到該頁面探索：<https://claude.dev/blog/spending-your-effort/>

如果我想要一個簡單的基礎來迭代，低 effort 就足以完成。如果我想要的是 Claude 一次到位的最佳成果，就會用 max effort。

### 略有規格的設計任務

如果我手上的任務已經有相當的規格，但還想和 Claude 一起做些探索呢？舉例來說，我試著要求它重新設計 [Claude Code](https://claude.com/product/claude-code) 中的 `/config` 選單。每一次的結果構想都大致相同：使用子選單，並改善搜尋功能。

在低 effort 下（花了 1 分鐘），我得到一份互動式草圖，它傳達了構想，但看起來不太像 Claude Code。

在 max effort 下（花了 28 分鐘），我得到一份看起來非常像 Claude Code 的模擬稿，還附上許多不同流程的操作導覽。

如果我的目標是迭代並提供回饋，低 effort 能更快達成。但 max effort 一開始就能給我精緻得多的成果。就這項特定任務而言，我想我比較喜歡用低 effort 來了解 Claude 的構想。

*互動式圖表：以 low、medium、high 與 max effort 重新設計的 Claude Code /config 選單，一次顯示一個可實際操作的畫面。* 請到該頁面探索：<https://claude.dev/blog/spending-your-effort/>

### 規格詳盡的建置任務

如果我給 Claude 大量細節呢？我試著讓 Claude 針對健身 app 對我進行深入訪談，然後把產出的規格交給不同模型，以不同的 effort 等級實作。

我發現有了這份規格，各模型的行為就相近許多。我得到的設計看起來相當類似，實作方式也相近，只是細節不同；在 max effort 下，Claude 還花了一些時間簡化其中幾處細節。

*互動式圖表：根據訪談規格，以 low、medium、high 與 max effort 打造的健身 app，呈現在手機畫面中，並以同一套示範流程操作。* 請到該頁面探索：<https://claude.dev/blog/spending-your-effort/>

### 重點整理

對於一般的軟體工程，尤其是新功能開發，effort 等級很大程度上取決於我想參與到什麼程度。低 effort 能讓 Claude 快速回應，給出一個起點；較高的 effort 等級會完成更多工作，但 Claude 也會替我做出更多假設。

我一直在用的一套功能開發循環，成效特別好：

- 給 Claude 一份規格，並要求它針對我遺漏的任何細節訪談我
- 用低 effort 實作
- 審查成果，確認它大方向正確，並視需要以低 effort 迭代
- 用高 effort 驗證與測試

## Effort 等級如何影響困難任務的產出

但這些顯然都是簡單的示範例子，Claude 完全有能力完成。如果差別在於 Claude 能不能完成任務，情況又會如何？

要找到這類困難的問題，就得看基準測試，所以我深入研究了我喜歡的一個：Terminal-Bench 3.0，這是一個由社群提供題目的基準測試。

Terminal-Bench 3.0 的題目大致可分為資安、硬體、ML、科學、軟體、營運與媒體等類別。你可以在這裡看到所有題目：<https://github.com/harbor-framework/terminal-bench/releases/tag/v3.0.0>。題目來自社群，因此任何人都可以貢獻。

這些題目值得一讀，能讓你了解這些模型面對的是哪類問題。我發現其中許多任務的範圍與企圖心都令我驚訝，比我平常會遇到的任務複雜得多。

舉例來說，其中包括以下任務：

- **硬體**（`retro-console-soc`）：用 Verilog 打造一台 8 位元遊戲主機，要能放進小型 FPGA，並算繪出測試 ROM 的畫面。
- **科學**（`takens-embedding-lean`）：在 Lean 4 中形式化證明 Takens 嵌入定理。
- **ML**（`mp-checkpoint-consolidation`）：將一個 mixture-of-experts checkpoint 的 16 個分片合併為單一檔案，且要能重現參考 logits。
- **營運**（`intrastat-meldung`）：從頭到尾執行一家公司的月底歐盟貿易統計申報作業。
- **媒體**（`layout-config-recreation`）：將一張海報圖片重建為可編輯的版面配置檔。

### 邊界情況很多時，較高的 effort 等級會有幫助

閱讀 Terminal-Bench 3.0 的結果後，我最主要的心得是：**高 effort 最適合有大量隱藏邊界情況的任務。**

一個清楚的例子是 `html-js-filter`，這項 Terminal-Bench 3.0 任務要求製作一個 HTML sanitizer，清除所有將 JavaScript 夾帶進頁面的手法。Fable 5.1 的成績從 low 的 1/5 提升到 xhigh 的 5/5。¹

低 effort 的典型嘗試大約需要 2 分鐘。這些嘗試每一次都大致一口氣寫完過濾器，然後只用一個手寫頁面進行測試。

高 effort 的執行則約需 33 分鐘完成。在我追蹤的那次執行中，它以對抗性的角度審查自己的初稿，接著閱讀已安裝的剖析器原始碼以檢查是否有 bug，執行許多無害的測試案例，直到輸出與輸入相同，再執行一套標準的 XSS 測試套件，最後還寫了一個隨機文件 fuzzer。

對於 HTML sanitizer 這種邊界情況繁多的東西，這些額外的 effort 非常值得。對於正式環境要求很高的複雜任務，例如效能最佳化或資安審查，[花費更多 token 換取徹底程度](https://claude.dev/blog/what-a-task-costs-on-opus-5-5/)同樣合理。

但並不是每項任務都需要這種程度的 effort。

下圖呈現了不同模型與 effort 等級下，每一筆 Terminal-Bench 3.0 的結果及其失敗方式。整體而言，提高 effort 往往能減少因遺漏邊界情況而導致的失敗（紫色區塊），但無法解決模型採取錯誤做法的問題（藍色區塊）。

![依失敗方式分類的每一次 Terminal-Bench 3.0 嘗試，涵蓋各模型與各 effort 等級。](./assets/media/fig-spending-your-effort-02-fig-2.svg)

*互動式圖表：依失敗方式分類的每一次 Terminal-Bench 3.0 嘗試，涵蓋各模型與各 effort 等級。* 請到該頁面探索：<https://claude.dev/blog/spending-your-effort/>

### effort 能發揮作用的問題領域

在 Terminal-Bench 3.0 上評估這些模型時，我覺得最有意思的心得之一，是某些問題領域從 effort 中獲得的效益比其他領域更多。你可以在下圖中看到細項：

![effort 在哪些地方划算，各模型在最低與最高 effort 下依任務類別劃分的通過率。](./assets/media/fig-spending-your-effort-03-fig-3.svg)

*互動式圖表：effort 在哪些地方划算，各模型在最低與最高 effort 下依任務類別劃分的通過率。* 請到該頁面探索：<https://claude.dev/blog/spending-your-effort/>

為了說明這一點，我從 Terminal-Bench 3.0 的不同領域中挑選了幾個題目，這些題目 Opus 5.5 在低 effort 下失敗，在高 effort 下卻成功，主要是因為它測試並考量了邊界情況：

**`mvcc-lsm-compaction`**：這項 Terminal-Bench 3.0 任務要求根據當機報告修正一個儲存引擎的 bug，同時不能破壞 compaction。Opus 5.5 的成績從 low 的 0/5 提升到 xhigh 的 4/5。

在 low 下（每次嘗試約一分鐘），Claude 會在建置程式碼或執行重現程式之前就先修改程式碼，也沒有檢查它新增的測試是否真能抓到原本的 bug。

在 xhigh 下（約 11 分鐘），Claude 先重現了當機問題，再以一個從不執行 compaction 的參考實作為對照，撰寫隨機化測試，並確認它的測試在只修到一半的版本上會失敗。

**`cli-2ph-simplex`**：這項 Terminal-Bench 3.0 任務要求用 Python 撰寫一個 CLI 線性規劃求解器。Opus 5.5 的成績從 low 的 0/5 提升到 high 的 5/5。

low 的嘗試一口氣寫完求解器，用幾個小問題檢查，然後在約 10k tokens 時停下。Claude 在最後的訊息中警告，它在大型問題上可能會很慢，但並沒有實際檢查。

在 high 的嘗試中，Claude 用隨機問題測試它的求解器，並與另一個獨立的暴力求解器比對，接著為更大的問題計時，遇到了執行時間過長或當機的案例，並重新設計了搜尋方式。

**`gsea-proteomics`**：這項 Terminal-Bench 3.0 任務要求對蛋白質體學資料進行基因集富集分析（GSEA），找出八種處理方式中有哪些與目標組織相似。Opus 5.5 的成績從 low 的 0/5 提升到 high 的 4/5。

在低 effort 下，Claude 選了一種聽起來合理的資料前處理方式，只用那一種方式執行分析，然後回報結果。

在 high 下，Claude 嘗試了兩種資料前處理方式，注意到具顯著性的處理方式清單有所改變，並在選出正確的方式之前深入探究原因。

如果有使用者參與其中，Claude 或許會詢問使用者該如何設定這個問題；但在沒有使用者參與的情況下，高 effort 的表現更好。

### 在 Claude Code 中何時使用不同的 effort 等級

以下是我判斷何時該用哪個 effort 等級的經驗法則：

- **Low**：當我想要快速回應並親自參與過程時，例如腦力激盪、畫草圖、簡單的修改
- **Medium**：用於我大部分的日常軟體工程工作，例如實作新功能。
- **High**：用於驗證很重要或存在邊界情況的工作，例如在既有（brownfield）程式碼庫中修正 bug。
- **Max**：當我希望 Claude 完全自主運作來解決困難問題時，例如從頭到尾建置並驗證一個 app、在關鍵軟體中尋找資安漏洞。

不妨在 Claude Code 中使用 `/effort`，根據你的任務，甚至在對話進行到一半時，調整 Opus 5.5 與 Fable 5.1 的 effort，並告訴我這是否符合你的直覺。

*¹ 關於數據的說明：這些數據來自我們自己的內部執行，每項任務嘗試 5 次，且 Fable 5.1 關閉了我們正式環境的安全介入機制；在 Claude 產品中，Fable 5.1 的防護機制會將部分資安請求轉交給 Opus。資安任務也是在沒有網際網路存取的情況下執行，因此這裡各任務的次數不會與公開排行榜或發布文章一致。文中詳述的範例來自個別執行，其中部分使用了介於中間的 effort 設定。*
