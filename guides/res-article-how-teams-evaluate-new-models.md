# 如何評估新模型：來自六個團隊的四項最佳實務

Optiver、Rogo、Deloitte、Walleye Capital、Factory 與 Box 分享如何以實際工作建立 eval，並在品質與成本之間找到適當的平衡。

- 類型：最佳實務
- 作者：Sara Mote
- 發布日期：2026-12-17
- 原文網址：<https://claude.com/resources/articles/how-teams-evaluate-new-models>

---
想了解模型能力，公開 benchmark 是很好的起點。不過，正如我們在推出 [Claude Opus 5.5](https://www.anthropic.com/claude-opus-5-5) 時所說，以現今模型的能力水準來看，光看 benchmark 上的分數差距已經說明不了全貌。先進模型在許多 benchmark 上已逐漸逼近飽和。以 SWE-bench Pro 的其中一個子集為例，[Claude Opus 5.5 解出了 89.9% 的任務，Claude Fable 5.2 則解出 93%。](https://assets.claude.com/27d60918d218125e7504bc7354c4b4626ec56b11.pdf)而且這類微小差距有時來自[基礎設施雜訊](https://www.anthropic.com/engineering/infrastructure-noise)，未必反映真正的效能差異。

我們的 [AI agent 評估（evals for AI agents）](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)指南已介紹 grader、trial 與通過率的運作方式。但為了了解 eval 在實務上是什麼樣子，我們觀察了六個團隊（一家交易公司、一家避險基金、一家顧問公司，以及三家軟體公司）如何拿實際工作來測試新模型。

這些團隊都以實際工作來建立 eval，每一種 effort 設定都會跑過一遍，評分時除了準確度，也把速度、成本與一致性列入考量，並且持續檢驗 eval 本身。以下說明他們的做法，以及有哪些地方值得借鏡。

## 1. 以實際工作建立你的 eval

想知道模型處理你的工作時表現如何，就要用真實世界的任務來建立 eval，並以你團隊成員應達到的標準來評分。Rogo 與 Walleye Capital 正是這樣設計 eval 的：他們找實際從事這些工作的領域專家，一起制定任務、參考答案與評分準則（rubric）。

### Rogo：用分析師的標準要求模型

Rogo 經營一個 AI 平台，服務投資銀行、私募股權公司及其他金融機構。

公開的金融 benchmark 通常只測試某項子技能或最終數字，而且會直接把資料來源文字提供給模型。「金融業對從業人員的要求更高，」Rogo 的 Applied AI 成員 Alex Wang 表示。「在核心分析開始之前，金融判斷就已經在發揮作用了：從決定該採用哪些資料來源，無論是申報文件、法說會逐字稿還是市場數據，到釐清每家公司或每筆交易各自的細節差異。」

為了重現真實的金融工作，Rogo 打造了 BigFinance Bench，收錄 928 道由金融專業人士撰寫的開放式研究任務。這些任務涵蓋估值、可比公司分析、併購（M&A）、盈餘品質與篩選。在 Rogo 的 eval 中，模型可以開卷作答並使用工具，就跟金融從業人員實際工作時一樣。

整套 benchmark 共有 15,656 條個別評分標準，由 52 位金融專業人士撰寫，並經 12 位資深審閱者獨立稽核。每道任務平均有 17 條加權標準，評估的是底層研究的品質、金融概念的應用，以及分析的嚴謹度，而不只是最終答案對不對。透過針對每個步驟評分，Rogo 更能看清模型的實際表現。

「推導過程清楚但答案錯了，一分鐘就能修正；答案對了卻沒有推導過程，就無法信任，也就不能用，」Wang 說。

### Walleye Capital：在實際工作的地方進行測試

避險基金 Walleye Capital 的 eval 所使用的任務，跟他們的研究人員平常處理的任務是同一類，測試環境也跟研究人員使用的環境相同。「公開 benchmark 在這方面幫不上太多忙，因為它們不是在我們的資料、我們的程式碼或我們的慣例上執行的，」Walleye Capital 的 Head of Central Equity Quant Research Engineering Frank Corrao 表示。

任務範圍從例行的資料分析，到 alpha 建模與投資組合最佳化都有。agent 會在 Walleye 程式碼的實際 checkout 中工作，並且能存取真實的市場資料。

這些 eval 幫助 Walleye 團隊了解在工作流程的哪些環節可以放心交給模型，哪些環節仍需要人員更密切地參與。這些 eval 也幫助 Walleye 判斷模型周邊的指令、工具與 harness 應該如何改進。

## 2. 新模型推出時，重新測試每個 effort 等級

新模型推出時，你應該重新檢視 effort 設定。這項設定決定了模型在回答前要投入多少推理、檢查與探索。effort 越高，通常耗用的 token 也越多，因此為你的工作找到合適的預設值，就是在品質與成本之間取得平衡的方法。

Optiver、Deloitte 與 Factory 都發現，新模型在較低 effort 設定下的表現，就能追平甚至超越舊模型在較高 effort 下的表現。（關於如何[選擇模型與 effort 設定](https://claude.com/resources/articles/claude-model-and-effort-level-in-claude-code)，我們已有詳細說明。）

### Optiver：同樣的準確度，只需一半的推理預算

全球交易公司 Optiver 的 eval 不只一種，其中之一是用他們給交易實習生的考試來測試新模型：考題共 88 題，涵蓋市場機制、衍生性商品定價，以及風險與避險。Optiver 讓每個模型在每個 effort 等級（從 low 到 extra-high）各完整作答五次，且不使用工具。

| Effort | Claude Opus 5.5 | Claude Opus 5 |
| --- | --- | --- |
| Low | 74.3% | 68.4% |
| Medium | 75.7% | 72.0% |
| High | 75.9% | 73.4% |
| Extra-high | 76.8% | 75.0% |

Optiver 針對 Opus 模型的內部測試結果，2026 年 9 月

比較兩個 Opus 模型時，Optiver 發現 Opus 5.5 在 medium effort 下得到 75.7%，而 Opus 5 在 extra-high effort 下為 75.0%，且 Opus 5.5 的輸出 token 少了 53%。新模型以較低的 effort 設定追平了舊模型在 extra-high 的分數，推理預算只用了大約一半。

在 Optiver 的 agentic coding 測試套件中，每次執行的結果差異較大，但在相同設定下，Opus 5.5 同樣能事半功倍。兩個模型都以 high effort 執行，Opus 5.5 達到與 Opus 5 相同的評審品質，agent 回合數卻少了 31%，輸出 token 也少了 21%。

### Deloitte：找出仍能守住品質的最低設定

Deloitte 用顧問經常處理的兩類工作來測試 Opus 5.5。一類是審查程式碼找出 bug，另一類是分析商業問題並提出行動建議。Deloitte 為每項任務設定品質標準，再找出能穩定達到該標準的最低 effort 設定。「我們會看平均值，但也會看模型錯在哪裡。漏掉一個 bug 或算錯一個數字，都可能造成影響，」Deloitte Consulting LLP 的 CIO Carl Bennett 表示。

在程式碼審查方面，Opus 5.5 在最低 effort 設定下就抓到 72% 的已知 bug，而 Opus 5 在 high effort 下只抓到 56%。在商業分析方面，Deloitte 會問三個問題：

- 計算正確嗎？
- 能否清楚分辨證據顯示了什麼，以及模型做了哪些假設？
- 分析是否足以支持所提出的建議？

在 Deloitte 測試的許多任務中，Opus 5.5 在 low effort 下就達到了這個標準。每遇到新類型的工作，Deloitte 都會重新執行評估。

Deloitte 也會計算人員花在審閱與修正成果上的時間。「如果一個答案的成本比較低，但我們得重跑一次或花更多時間修正，整件工作的成本還是可能更高，」Bennett 說。

### Factory：成果就是新的預設值

Factory 為企業打造 AI coding agent，對他們來說，effort 設定會影響客戶支付的費用與等待的時間。「我們會把預設值設在最能兼顧成本與成果的推理等級，」Factory 的 Member of Technical Staff 李子木（Zimu Li）表示。

過去這個預設值一直是 high effort，但 Factory 發現在內部 eval 中，Opus 5.5 以 medium 就能追平 Opus 5 在 high 的表現，同時少用 20% 到 25% 的輸出 token，使它成為 Factory 第一個會以 medium effort 作為預設值的 Anthropic 模型。

## 3. 評分不只看通過或失敗

選擇合適的 effort 等級，意味著要在品質與成本之間找到平衡，因此評分不能只看單純的通過率或失敗率。Box 與 Deloitte 會衡量模型花了多久時間、成果的成本、結果的可重複性，以及過程中出了哪些問題等因素。

### Box：重複執行才能看出一致性

Box 是一個智慧內容管理（Intelligent Content Management）平台。在模型評估中，Box 會使用專家建立的測試案例（而非實際的客戶內容），來為 AI agent 產出的成果評分。

專家會為每項任務撰寫一份加權標準的評分準則，其中包含陷阱題：如果模型很有自信地陳述文件並未支持的內容，就會被扣分。在同一次執行中，Box 會追蹤 token、成本、完成時間與呼叫的工具。Box 也會衡量多次重複執行之間的一致性，因為客戶往往會對每一份合約或發票執行同樣的任務。

「跑一次能告訴你模型做得到什麼，重複跑才能告訴你它實際上會做出什麼，」Box 的 VP of AI Products Yashodha Bhavnani 表示。「不一致的代價不只是那份糟糕的成果，還會讓你連好的成果都無法信任。」

在 Box 的評估中，Opus 5.5 只用了 Opus 5 三分之一的 token，就達到相同的品質水準。

### Deloitte：把漏報和誤報一起算

評估程式碼審查時，Deloitte 會建立含有已知缺陷的案例，藉此觀察模型抓到哪些 bug、漏掉哪些，以及多常標出其實不存在的問題。

「如果只衡量抓到多少 bug，就可能獎勵到把所有可能疑慮都提出來的模型。如果只衡量誤報，一個幾乎什麼都不說的模型看起來表現也會很好，卻漏掉了重要的缺陷，」Bennett 說。

Deloitte 發現，Opus 5.5 抓到更多已知 bug，同時讓審閱者需要處理的雜訊更少。

## 4. 不只檢驗模型，也要檢驗 eval 本身

eval 跟其他工具一樣需要維護。仔細看模型如何處理你最困難的任務，就能知道 eval 是否仍在衡量你當初設計它要衡量的東西，以及是否該提高標準了。

### Optiver：一個先前沒有任何模型發現的陷阱

Optiver 的市場資料評估會提供模型來自多個資料源的交易訊息，並詢問哪些值得合併使用。這些訊息帶有奈秒級的時間戳記，分析時不能損失精度。無論人類或模型，都常把這些時間戳記轉換成標準的浮點數資料型別，結果造成數值被捨入，並在後續分析中產生一個實際上不存在的時間模式，扭曲分析結果。

Opus 5.5 注意到它第一次計算的結果呈現異常規律的模式。它回頭檢查原始時間戳記，發現了捨入問題，並以完整精度重新進行比較。它拿到可得分數的 96.3%，Opus 5 則為 93.2%，且 Opus 5.5 的輸出 token 少了 39%，在 Optiver 測試的八個模型中排名第一。

「我們知道這是一個在過去所有 eval 中都沒有模型發現過的特定項目，所以看到有模型找出它並正確處理，覺得既有趣又令人興奮，」Optiver 的 Senior AI Engineer Rohan Mirchandani 表示。

這個陷阱是模型在 Optiver 的分析 eval 中最後幾個持續失敗的項目之一，因此這個 benchmark 現在已接近飽和。Optiver 計畫在同一個領域打造更困難的 eval。

### Rogo：淘汰所有模型都能通過的任務

Rogo 也採取同樣的做法：每當產品具備一項新能力，就加入能驗證該能力的任務，並淘汰所有模型如今都能通過的任務。「把 eval 當成一項產品來經營，而不是一次性的報告，」Wang 說。

## 下次評估模型時的檢查清單

綜觀這些團隊，同樣的最佳實務一再出現：

1. 從實際工作的輸入與標準出發。
2. 掃過每一個 effort 等級，設定預設值，並在每個新模型推出時重新檢視。
3. 評分不只看任務通過率，也要納入延遲、成本與變異程度。
4. 當 eval 接近飽和時，淘汰舊任務並打造更困難的任務。

「對任何打造 AI 的公司來說，eval 都應該是一種執著，」Rogo 的 Alex Wang 表示。

想建立你的第一套 eval，請觀看我們的隨選線上課程：[Evals for AI agents](https://claude.com/resources/webinars/evals-for-ai-agents-how-product-builders-get-the-most-out-of-every-new-model)。
