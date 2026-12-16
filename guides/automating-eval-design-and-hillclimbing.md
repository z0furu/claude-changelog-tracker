# 用 Claude 自動化 eval 設計與 hillclimbing

設計 eval、並據此進行 hillclimbing 而不自欺欺人的原則，以及 claude-api skill 的 build-eval 與 hillclimb 指令如何實踐這些原則。

- 作者：Lance Martin（Member of Technical Staff）
- 發布日期：2026-09-28
- 網址：<https://claude.dev/blog/automating-eval-design-and-hillclimbing/>

---

評估（evaluation，簡稱 eval）能提供訊號，讓你知道應用程式或 skill 在特定任務上的表現如何。但要設計評估，並在不自欺欺人的前提下提升評估表現，是很困難的事。我們已在 [claude-api skill](https://github.com/anthropics/skills/tree/main/skills/claude-api) 中加入這兩方面的指引。

有了這個 skill，你可以執行 `/claude-api build-eval`，在自己的程式碼庫中建立評估；也可以執行 `/claude-api hillclimb`，以該評估為基準，一次一項變更地改善應用程式，並用一組保留的（held-out）範例來抓出過度擬合（overfitting）。

本文會先重點說明良好 eval 設計與 hillclimbing 的原則，接著展示 [Claude Code](https://claude.com/product/claude-code) 如何搭配 `claude-api` skill 套用這些原則。最後，我們會展示幾個使用這些指令的範例。

## Eval 設計

設計良好的評估有幾個共同要素（圖 1）：

1. **Eval 任務反映正式環境。** 從「正式環境」，也就是你要測試的能力或應用程式實際使用的情境中，抽樣你在意的任務。有時候，任務之所以被選中，只是因為容易產生或容易評分。但重要的是，要確保任務分布能代表你*真正*在意的事情。
2. **模型越強、思考越多，表現就越好**。能力更強的模型與[更高的 effort 等級](https://claude.dev/blog/spending-your-effort/)，通常應該在評估中有更好的表現。如果沒有，往往是含糊不清的任務或校準不當的評分器拖累了表現。
3. **在最前沿仍有「可通過」的進步空間**。能力最強的模型在最高 effort 下，得分應明顯低於 100%，否則你無法可靠地判斷變更對表現的影響。重要的是，這個差距不應來自不可能完成或含糊不清的任務：一個常見的跡象是，無論重複執行多少次，某項任務在每次評估中都失敗。好的任務應該能讓兩位領域專家得出相同的判定，而且評分器檢查的所有項目都已在任務中說明。
4. **各次執行之間的變異低**。高變異通常源自設計不良、含糊不清的任務，或是對相同輸出給出不同判定的評分器。變異也可能藏在設定中，例如 effort 可能沒有一致地套用。此外，環境也會影響評估結果：先前試驗殘留的狀態（某個檔案、git 歷史紀錄）可能會把答案直接送到 agent 手上。

![小型、中型與能力最強的模型，在低、中、高 effort 下的得分與每次嘗試所用 action token 的關係。編號標註指出四個要素：模型能力越強、effort 越高，得分就越高；最上方的線仍低於滿分；誤差線保持緊密。](./assets/media/fig-automating-eval-design-and-hillclimbing-01-eval-four-elements.svg)

*圖：小型、中型與能力最強的模型，在低、中、高 effort 下的得分與每次嘗試所用 action token 的關係。編號標註指出四個要素：模型能力越強、effort 越高，得分就越高；最上方的線仍低於滿分；誤差線保持緊密。*

*良好 eval 的四個要素*

### 對抗式抽樣

模型能力是參差不齊的。如果你因為現今的模型會失敗而挑選某些案例，你抽樣到的就是某一個模型能力曲面上的谷底（圖 2）。這樣的評估最後衡量的，可能是該模型的失敗指紋，而不是對你的應用程式而言本質上困難或有價值的事情。

![兩個面板呈現整個任務空間中的能力分布，各以鋸齒狀曲線表示現今的模型，並以其上方較平滑的曲線表示下一代模型。左側依現今模型的失敗之處抽樣，案例只落在其谷底；右側由人判斷為困難的案例則分散在高峰與谷底，另有少數不應觸發的案例。](./assets/media/6a014fa959cbc13b3026ca0f2ac1cb8754d541bd07da79bb4c61d81af428024a.png)

*對抗式抽樣*

挑選困難案例時，應以人類判斷其困難為依據：一個實用的檢驗方法是，在納入某項任務之前，你要能說出它為什麼難。請納入從正式環境流量、錯誤回報或工單中取得、屬於你的應用程式特有的失敗案例。不過，不要盲目相信使用者流量：使用者有時只會嘗試他們預期行得通的事情，因此完全取自使用者流量的任務分布可能會偏向簡單。

## /claude-api build-eval

claude-api skill 中的 `build-eval` 指令，將這些原則轉化為有引導的工作流程。當你在 Claude Code 中執行 `/claude-api build-eval` 時，Claude 會訪談你、在你的程式碼庫中建立 eval，並在特定時間點暫停，等待你核准。

### 設計範例

Claude 會依下列順序，協助你抽樣用來建立評估的輸入：

1. 正式環境的對話紀錄（transcript），會先詢問資料保留政策與敏感資料的相關事項。
2. 錯誤回報與客服工單。
3. 由你親手撰寫的五到十個案例。
4. 從你的程式碼庫合成的案例。

這個 skill 會優先採用正式環境流量，但也能以你提供的少數真實範例為基礎，產生合成資料。skill 會指示 Claude 產生一個簡單的頁面，向你展示每一筆輸入，並等待你確認。為了說明，以下展示一組電子郵件分流應用程式的範例輸入，skill 可能會請使用者審閱這類內容（圖 3）。

![skill 為收件匣分流 eval 產生的審閱頁面，共有 24 筆輸入，列出每個案例的電子郵件文字，以及帳務、簡單、含糊等標籤。旁邊的對話中，Claude 詢問這些輸入是否具代表性，使用者回答「是」。](./assets/media/bccc92050c6361924330ef504796ca2c0ce9208d8837356472373f8957b9fdd5.png)

*skill 產生的範例輸入審閱頁面*

### 驗證評分器

確定輸入之後，Claude 會提出適合你的應用程式輸出、且成本最低的評分器：

- **程式化驗證**：如果可能的輸出有限，它會使用以程式碼為基礎的檢查（完全相符、固定集合中的標籤、符合 schema 的 JSON、通過測試）。
- **LLM-as-judge**：如果輸出空間是開放式的，有許多有效答案，但品質標準明確，則預設採用這類檢查。在這種情況下，第二個模型會讀取輸入、輸出，以及一份以可查核的陳述（而非 1 到 5 分量表）寫成的評分準則，然後回傳分數與理由。如果你有可供比較的基準，評審則會改為以隨機順序讀取兩份內容，在不被告知哪一份是基準的情況下，選出較好的一份。評審模型由你挑選，而且不應該是你正在測試的模型。

Claude 會為少數幾個案例評分，並詢問你是否會對其中任何一個給出不同的分數（圖 4）。一般而言，在相信你的評估器之前，務必先[閱讀一部分已評分的 transcript](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)；評分失誤是評估設定不當最常見的情形之一。

當你驗證完評分器後，skill 會告訴你評估集的規模（案例數 × 重複次數 × 模型，以及大約需要多久），接著執行基準測試，並印出分數與信賴區間。你會得到：案例、評分器、執行器、每個案例一行 JSON 與一份完整 transcript，以及一個簡潔的頁面，列出每個案例的分數與其 transcript 連結。如果你想要的內容超出該頁面所呈現的（例如圖表），只要提出要求，Claude 就會在旁邊另外建立一個頁面。預設情況下，這些額外頁面都是可在本機開啟的靜態檔案，不會從網路載入任何內容。

![skill 為收件匣分流 eval 產生的結果頁面：基準在 24 個案例中的平均正確率為 0.681，下方表格列出各案例的分數，並附上每次重複執行的連結。點選某次重複執行的連結，會開啟該案例的原始 JSON trace，顯示於旁邊。](./assets/media/9c7c2f00ebdd0f9e6b8ad0d3de8cdcc6ebb162c9d2fa5b4f4950ac36b736aef8.png)

*所產生結果頁面的示意圖，其中包含每筆輸入的建議評分。*

### 診斷檢查

在上述的基準執行期間，Claude 會檢查幾件事：

- **評分器**：Claude 會對同一份輸出執行兩次評分器，並回報判定是否改變。
- **管線**：Claude 會檢查逾時、API 錯誤與被截斷的答案，確保基礎設施的雜訊不會被當成模型變異。
- **進步空間**：如果基準得分已達約 95% 或更高，skill 會警告使用者，並提醒 hillclimb 應以探索成本或延遲為目標，而不是品質。

## Hillclimbing

現在你已經有了可靠的方法，能為應用程式在某項任務上的表現評分，接下來就可以嘗試改善它。Hillclimbing 是調校 effort 或提示詞等參數的有效方法，這些參數涉及成本與表現之間的取捨。以下是選擇套用對象時的一些通用建議：

- **迭代成本低** - 無論你選擇對哪個層面進行 hillclimbing，修改它的代價（時間、費用與心力）都應該很低。許多內部專案與客戶都將 hillclimbing 的重點放在文字上，例如提示詞與 skill。這些內容很容易修改與還原。相較之下，在 hillclimbing 期間對 agent harness 進行開放式修改，可能會牽涉大量程式碼變更。
- **可歸因** - 評估分數的變化，應該能歸因於你在 hillclimbing 期間所修改的層面。舉例來說，有幾個成功的 hillclimbing 應用都聚焦於 [skill 觸發](https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills)。其評估指標（skill 的觸發率）與所修改的 skill 描述直接相關。
- **範圍明確的目標** - 一種常見的失敗模式，是提出開放式的改善表現要求，卻沒有仔細考量評估中還有多少進步空間；接近飽和的評估，或範圍界定不清的層面（例如以開放式要求更新 harness），都更容易陷入停滯。在各種專案中，成本通常是一個很好的目標：即使評估已經飽和，你仍可以請 Claude [設法降低成本](https://claude.com/blog/reducing-cost-and-improving-performance-with-claude-platform)，同時維持同等表現。

### 過度擬合

即使是設計良好的評估，也很少能完全符合你在正式環境中所在意的任務分布。因此，對評估「過度擬合」是常見的問題，會導致系統在評估中的表現優於在正式環境流量中的表現。

評估有許多方式會「洩漏」到你的 harness（模型周圍的程式碼，包括提示詞、工具與呼叫 Claude 的迴圈）。舉例來說，假設某項評估任務能受惠於 OCR，但 OCR 在你的正式環境任務中很少派上用場。評估 harness 可能會為你的應用程式加入 OCR 工具，使基準測試的表現提升，卻對正式環境毫無影響。更廣泛地說，hillclimbing 可能會在該 harness 中加入一些功能，用來處理你所選特定評估範例中的邊緣案例。這些新增的 harness 內容會提高你的評估分數，卻無法轉化為正式環境中的改善（圖 5）。

![左側是基準測試的特性，每一項都促成右側 harness 中對應的新增內容：需要 OCR 的任務組合帶來 OCR 工具；位於 /app 的任務帶來「always cd /app, run pytest」；獨特的措辭帶來調校過的提示詞；你讀過的失敗案例則各得到一個修補。虛線箭頭標示直接的洩漏：含有答案的公開 repo，讓 harness 能用 curl 取得參考解答。](./assets/media/a328a3f4d5bfd0967174ef2ca79bc8f094d8db3c12af71be3189891bf40d0e53.png)

*harness 過度擬合的常見原因。*

有三件事有助於解決這個問題：

- **拆分案例**。使用一組 hillclimber 可以讀取的訓練集，以及一組永遠不會被看到的測試集。如果訓練集分數提升，測試集分數卻持平，就是過度擬合的常見警訊。
- **絕不要把失敗案例貼進提示詞**。如果 hillclimber 會讀取失敗的 transcript，絕不應將失敗內容貼進提示詞。
- **從結構上讓模型無法取得答案**。模型有時會直接找到評估的答案，藉此進行「reward hacking」。

如下文所述，claude-api skill 會為你套用這些原則。

## /claude-api hillclimb

claude-api skill 中的 hillclimb 指令，將這些原則轉化為有引導的工作流程。當你在 Claude Code 中執行 `/claude-api hillclimb` 時，Claude 會反覆迭代，以提升在指定評估上的表現。你可以選擇它能進行哪些變更，包括：

- 你的系統提示詞
- Skill 或指示檔案
- 工具描述
- 模型選擇、effort 等級與其他 API 參數
- 你的 harness 程式碼

開始之前，Claude 會詢問你想最佳化什麼（例如表現，或在維持表現的前提下最佳化成本），然後將評估集隨機拆分為測試集與訓練集。如果以成本為目標，它會考量[幾項常見的成本驅動因素](https://claude.com/blog/reducing-cost-and-improving-performance-with-claude-platform)，包括 Prompt Caching、稽核提示詞與所選模型的相容性，以及挑選模型與 effort 設定。

在第一輪之前，Claude 會檢查 eval 的雜訊（分數單純因隨機因素而變動的幅度）是否小於你願意據以採取行動的最小改善幅度；如果不是，它會明確告知，並建議增加重複次數或案例。

每一輪中，Claude 會讀取前一輪的訓練集 transcript，並以 patch 的形式提出一項變更。它每一輪都以效果能超出 eval 雜訊的變更為目標：從根源修正失敗行為（例如改寫造成該行為的段落，或補上缺少的規則），而不是只調整某一行的措辭。接著，它會以套用 patch 後的版本執行評估。此時，Claude 會進行一項檢查：如果 `train` 集提升但 `test` 集持平，Claude 會懷疑是過度擬合，並還原該 patch。如果出現退步，Claude 也會還原。如果訓練集與測試集都有提升，則保留該 patch（圖 6）。

![hillclimbing 迴圈：被編輯的對象（例如提示詞）輸入固定的模型與 harness，並以保留的測試集與訓練集評分。分析器只讀取訓練集的失敗案例，每輪提出一個 diff；訓練集與測試集分數都上升時保留該 diff，只有訓練集上升或任一分數下降時則還原。](./assets/media/dafbc5fb0edf5aeed96af8984ec09f6a0f8ebd753274c305ccf3043e1640d75a.png)

*hillclimber 所採用的流程。*

當分數停滯兩、三輪時，Claude 會讀取訓練集中每一個剩餘的失敗案例，並依原因分類。如果沒有任何單一修正能帶來超出 eval 雜訊的增益，它也會提前進行這個步驟，並建議增加重複次數或案例，而不是把輪次花在小到無法衡量的變更上。這個步驟可以找出含糊不清的評估案例、harness 錯誤，或各次執行之間的變異。

只有真正的失敗案例才會納入後續的 hillclimbing 輪次。

hillclimbing 完成後，Claude 會讓你的程式碼停留在就你的目標而言，測試集表現最佳的版本。它會回報測試結果與基準的比較，並附上信賴區間（圖 7）。如果增益落在雜訊範圍內，它會明確告知，並建議不要合併。

![hillclimbing 後的收件匣分流結果頁面，比較三個變體的訓練集與測試集分數。變體 v1 定義了每個佇列並加入平手裁決規則，在兩者上都得到 0.875，被標為最佳；v2 加入兩個完整示範的範例，但因訓練集分數上升而測試集持平，已被還原。](./assets/media/8c9b0ffdf9d75df81ec451ccb55feb091693fb7eb88ad9c20f3911387e3ec4e1.png)

*hillclimbing 後所產生報告的示意圖。*

## 範例

### 以降低成本為目標的 hillclimbing

我們在一項[內部客服基準測試](https://claude.com/blog/reducing-cost-and-improving-performance-with-claude-platform)上執行 `/claude-api hillclimb`，目標是降低成本並提升表現。該基準測試包含 44 張工單，其中 30 張用於搜尋，14 張保留。起點是採用預設（high）effort 設定的 Opus 4.8，在搜尋工單上的決策準確率為 74.4%，每張工單的 token 成本為 4.6 美分。

hillclimb 首先稽核提示詞，[移除了](https://claude.com/blog/reducing-cost-and-improving-performance-with-claude-platform)強制性的工具呼叫儀式、一個草稿步驟，以及相互矛盾的規則。接著，它嘗試採用 low effort 的 Opus 5.5。結果以 87.8% 越過了基準準確率門檻，並將成本降至每張工單 1.9 美分，不到起始成本的一半。

其中部分節省來自 [Opus 5.5 的定價](https://claude.dev/blog/getting-the-most-out-of-opus-5-5/)：輸入與輸出 token 的成本比 Opus 4.8 低 20%，快取讀取的成本則低 60%。由於 Opus 5.5 越過了門檻，hillclimb 接著往下降一個層級，檢查更便宜的模型是否也能越過門檻。採用 low effort 的 Sonnet 5 得分大致相同，為 88.9%，成本則約為一半，每張工單 1 美分（圖 8）。

![搜尋工單的決策準確率與每張工單成本（對數尺度）的關係，描繪出所採用的路徑：採用 high effort 的 Opus 4.8 基準為 74.4%、4.6¢；採用 low effort 與稽核後提示詞的 Opus 5.5 為 87.8%…](./assets/media/fig-automating-eval-design-and-hillclimbing-02-eval-cost-path.svg)

*圖：搜尋工單的決策準確率與每張工單成本（對數尺度）的關係，描繪出所採用的路徑：採用 high effort 的 Opus 4.8 基準為 74.4%、4.6¢；採用 low effort 與稽核後提示詞的 Opus 5.5 為 87.8%、1.9¢；採用 low effort 與相同提示詞的 Sonnet 5 為 88.9%、約 1¢；採用改良後提示詞的 Sonnet 5 為 98.9%、約 1¢。虛線標示 74.4% 的起始準確率。*

*以成本為重點的 hillclimbing。*

最後，Claude 以分流規則與退款上限的交叉參照改良了提示詞，讓 Sonnet 5 在成本大致相同的情況下達到 98.9%。在搜尋過程從未見過的 14 張保留工單上，最終設定的得分為 90.5%，原始設定則為 78.6%，而成本約為原本的五分之一。

### 以提升表現為目標的 hillclimbing

另一個例子是我們的 [claude-api](https://github.com/anthropics/skills/tree/main/skills/claude-api) skill，它提供使用我們 API 的指引，以及與 Claude 協作的通用建議（包括本文所討論的子指令）。我們希望確保這個 skill 能正確實作使用我們 API 的程式碼，因此根據我們的文件建立了一組評估集來測試它。

在我們的評估中，這個 skill 的起始得分為 66%。我們讓 hillclimber 存取文件與我們的 SDK，使 Claude 能找出錯誤並自行修正（圖 9）。Claude 發現這個 skill 缺少對八項功能的涵蓋。

在 skill 中為這些功能新增段落後，表現提升至 74%。接著，它發現 C# 與 Java 型別表格中的錯誤，修正後表現提升至 77%。

![claude-api skill 的 eval 在各輪 hillclimbing 中的通過率，從基準的 66.1% 上升至第 24 輪的 87.9%。三個編號階段標示了所做的工作：先補上缺少的段落與型別表格，再修正 skill 指示 …](./assets/media/fig-automating-eval-design-and-hillclimbing-03-eval-hillclimb-rounds.svg)

*圖：claude-api skill 的 eval 在各輪 hillclimbing 中的通過率，從基準的 66.1% 上升至第 24 輪的 87.9%。三個編號階段標示了所做的工作：先補上缺少的段落與型別表格，再修正 skill 指示 Claude 撰寫程式碼的方式，最後修正評分器並進一步編輯 skill。*

*以表現為重點的 hillclimbing。*

在分數停滯兩輪之後，Claude 分析了剩餘的失敗案例，並依根本原因分組。一般輪次會針對最常見的失敗進行一項編輯。這個步驟則不做任何編輯，只依原因將所有剩餘的失敗案例分類。這個反思步驟在幾個方面很有幫助：

- 在綜觀一系列失敗案例後，hillclimber 發現 skill 的內容其實已經存在，只是 Claude 仍寫出較舊的 API 形式（例如源自其訓練先驗）。為了解決這個問題，hillclimber 在 skill 靠近開頭處加入一個表格，引導 Claude 從它記得的形式轉換到目前的形式：例如，從採用固定 token 預算的 extended thinking（API 現在會在近期的 Opus 模型上拒絕這種用法），改為 adaptive thinking；以及從舊版的 web search 與 web fetch 工具，改為目前的版本。它也將 C# 與 Java 中不要使用固定預算 thinking 的警告，移到 adaptive thinking 範例的上方。這使表現提升至 80%。
- 如果已處理明顯的內容缺口，某些任務的表現卻始終沒有提升，就表示範例或評分器有缺陷。有一項任務要求撰寫能捕捉一種錯誤類型的程式碼，但其評分器想要的是至少三種錯誤類型的串接處理。Claude 改寫了該任務的措辭。另一個評分器的指示與我們的文件相矛盾，而實際測試 API 後證明文件是正確的。處理這些問題，再加上更多 skill 編輯，使表現達到約 88%。

## 開始使用

**注意：** 請先執行 `claude update`。claude-api skill 隨附於 Claude Code 中，因此更新後即可取得這些指令的最新版本。

```shell
claude update
```

接著，在 Claude Code 中：

```prompt
/claude-api build-eval
/claude-api hillclimb
```

這些子指令可透過 [claude-api skill](https://github.com/anthropics/skills/tree/main/skills/claude-api) 直接在 Claude Code 中使用：

如果你想為特定問題產生評估集，請執行 `/claude-api build-eval`。你可以提供範例（例如 trace）的存取權來引導它。Claude 會運用本文分享的指引來設計範例與評分器，並確保範例與評分器都經過你的核准。

如果你已經有評估，並希望 Claude 依照你的目標（例如更好的表現，或在維持表現的前提下降低成本）加以改善，請執行 `/claude-api hillclimb`。Claude 會運用本文分享的指引，在攀升過程中檢查是否過度擬合，並檢查 eval 本身是否有錯誤，例如評分器將看似正確的答案判為錯誤，或是 harness 錯誤；這項檢查會在第一輪之前以及每當分數停滯時進行。

*特別感謝 Misha Khalman 開發此 skill。感謝 Misha Khalman、Michael Segner、Matt Bell、Matt Thanabalan 與 Punit Shah 的審閱、貢獻與產品支援。*
