# 我們正步入軟體奇點（We are entering the software singularity）

Boris Cherny（Claude Code 創辦人）回顧 1948 年以來軟體開發的三大時代，從機器碼、高階語言一路演進至 AI 提示詞編程，並以 Anthropic 與業界第一手數據說明：當寫程式的阻力（friction）大幅下降、軟體「打造的速度比規劃還快」時，我們正跨入「軟體奇點」。

- 作者：Boris Cherny（Claude Code 創辦人／負責人）
- 發布日期：2026-12-21
- 原文網址：<https://borischerny.com/ai/2026/12/21/software-singularity.html>

---

1948 年，軟體時代正式揭開序幕。從機器碼（machine code）開始，我們不再像過去幾十年那樣靠實體打孔卡與開關來操作電腦，而是改將虛擬指令載入電腦記憶體來編寫程式。接著我們打造了第一批高階程式語言，並在往後數十年間持續演進：從 COBOL、Prolog，到 Python、Haskell、Java，以及其間的各種語言家族。而現在，我們則是撰寫提示詞（prompts），交由模型來生成原始碼。

如果我們依程式語言[將程式的宇宙繪製成圖](https://claude.ai/code/cshk_01VZTty4Yxz4ZChr33PmboDWT8MSEt2pkYuJSayKAV7jby)，就能比較隨著時間推移，表達同一個程式需要多少程式碼。橫軸代表該語言問世的年份。

![隨時間演進，各時期程式語言表達相同程式所需字元數的分布圖](./assets/media/fig-software-singularity-dots.png)

*圖：依程式語言問世年份繪製，呈現表達相同程式所需字元數的演變。*

這雖然不盡完美，但足以作為我所稱的**阻力（friction）**——或者經濟學家所稱的**交易成本（transaction cost）**——的衡量指標：也就是「人想要什麼」與「機器真正執行它」之間所需的額外成本。從這個視角來看，軟體程式設計歷經了三個截然不同的時代：

1. 機器碼與組合語言（1948–1957）
2. 高階程式語言（1957–2024）
3. 以提示詞驅動 AI（2024–至今）

高階語言比電腦硬體的 0 與 1 更貼近英語。相較於組合語言，將想法化為運作程式的阻力整整下降了一個數量級：打造可用軟體不只按鍵數變少，所需的專業教育與領域門檻也大幅降低。透過將一部分艱難工作交給編譯器，程式設計師的生產力大幅躍升；同時，更高的抽象層級也讓這門領域向更多人敞開大門。這帶動了對程式設計師的需求、讓全球軟體數量呈爆炸性成長，進而讓人們更容易以軟體來解決更廣泛的問題。在將近一個世紀的時間裡，軟體從原本侷限於政府與研究機構的小眾技術，成長為驅動現代生活各個層面的基石——從交通、金融、醫療，到商業與娛樂。然而，絕大多數原本能以軟體解決的問題依然沒有被解決，因為全球的程式設計師終究仍是少數，很多時候開發成本高到根本不划算。

![隨時間演進，全球能寫程式的人口比例以行星大小視覺化呈現](./assets/media/fig-software-singularity-planets.png)

*圖：全球具備程式設計能力的人口規模演變，以行星大小視覺化呈現。*

幾年前，阻力**再次**下降了一個數量級——大語言模型（LLM）變得足夠強大，讓我們能直接透過提示詞來建立程式，而不必親手逐行撰寫原始碼。這份阻力至今仍在持續下降：今天寫出一個程式所需的提示詞，已經比一年前更少。模型能獨立完成的任務長度（以熟練人類工程師所需時間衡量），在 2025 年 3 月時大約是[五十分鐘](https://arxiv.org/html/2503.14499v1)，如今已來到[大約三十到四十小時](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)，在實務上甚至往往更長。我們一路從硬體、機器碼、高階語言，走到代理（agents），再到[由代理管理代理](https://code.claude.com/docs/en/claude-projects)的階段。

模型寫程式的能力越來越強，因此在整個業界中，由 AI 撰寫的程式碼占比也節節攀升。當 Claude Code 在 2025 年 2 月推出時，Anthropic 合併的程式碼中僅有低個位數百分比由 Claude 撰寫；十五個月後，這個比例超過了 80%；而今天幾乎已達 [100%](https://www.youtube.com/watch?v=Ghu6Od2nCuA)，我自己也已經超過一年沒有親手寫過一行程式碼了。在 Google，AI 撰寫的新程式碼占比在約一年半內[翻了三倍，達到四分之三](https://www.semafor.com/article/04/24/2026/google-ceo-says-75-of-companys-new-code-is-ai-generated)。讓 LLM 寫更多程式碼，如今已在[整個](https://techcrunch.com/2026/02/12/spotify-says-its-best-developers-havent-written-a-line-of-code-since-december-thanks-to-ai/)[業界](https://www.fool.com/earnings/call-transcripts/2026/05/05/shopify-shop-q1-2026-earnings-transcript/)[變得](https://techcrunch.com/2026/05/08/airbnb-says-ai-now-writes-60-of-its-new-code/)[越來越](https://www.carscoops.com/2026/04/gm-ai-autonomy-code/)[普遍](https://cointelegraph.com/news/over-95-of-coinbases-code-is-now-written-with-ai)。

隨著寫程式的阻力下降，軟體開發的速度也隨之飆升。在 Anthropic，一名產品工程師如今的產出，相當於幾年前 [10 到 100](https://www.sec.gov/Archives/edgar/data/2130357/000162828026068676/anthropicpbc-sx1ax1.htm#:~:text=the%20preceding%20quarter.-,Operating,-Efficiency) 名工程師的總和，而且產出成長的速率本身還在加速（這裡談的不是[模型研究](https://www.anthropic.com/institute/recursive-self-improvement)的加速，而是我們為內部與客戶打造產品的開發速度）。即便我們產出的程式碼量大幅增加，上線後的缺陷卻[顯著減少](https://claude.dev/blog/solving-code-review-at-anthropic/)，可靠性與效能也因此提升。過去這一年來，我們當中許多人已經不再手動寫程式、除錯與最佳化效能，同時也越來越高度自動化地把程式碼一路護送到正式環境。Claude Code 本身就是用 Claude 寫出來的，我們用來發佈程式碼到正式環境的工具鏈也是如此。

這條路並非一帆風順。今年三月，我就曾上線過一個讓 [Claude 變得健忘長達兩週](https://www.anthropic.com/engineering/april-23-postmortem)的 bug，那次改動繞過了我們當時所有的手動與自動化檢查。事後我們將完整程式碼重播審查，Opus 4.6 依然沒抓出來，而十週後發佈的 Opus 4.7 則成功攔截了它。在從高階語言轉向提示詞編程的路上，我經歷過許多類似的失誤；每一次失敗都是一個測試案例，我會深入檢視、迭代改進，並把解法自動化，確保它不會再次發生。

![語言、印刷術、軟體，再到 AI 的槓桿演進圖](./assets/media/fig-software-singularity-leverage.png)

*圖：人類槓桿的演進——語言、印刷術、軟體，再到 AI。*

產品開發之所以能持續加速，部分原因是我們反覆找出並消除各環節的瓶頸，涵蓋[設計](https://claude.com/product/design)、[寫程式](https://claude.com/product/claude-code)、[權限確認提示](https://claude.com/resources/articles/auto-mode-default-in-claude-code)、[程式碼審查](https://claude.com/product/code-review)、[程式碼合併](https://code.claude.com/docs/en/approvals)、[安全性審查](https://support.claude.com/en/articles/11932705-automated-security-reviews-in-claude-code)與其他流程。由於我們的基礎設施本身就是以程式碼來描述的，模型因此具備**雙重槓桿**：它不只負責寫程式碼，還能透過打造更好的基礎設施，讓交付程式碼給使用者的過程變得更快、更便宜。另一方面，這波加速很大程度上也源自文化：在 Anthropic，個人被充分賦權去實驗新點子、提案並主導大型產品領域與業務線，且幾乎不受多餘繁文縟節與官僚體制的束縛。結果就是，單一個人所能負責的工作範圍正快速擴張：現在常常只要一兩名工程師，就能扛起過去需要數十甚至數百名工程師才能負責的產品與功能。極小型的團隊——有時甚至只有一兩個人——就能從頭打造新的[程式語言](https://github.com/anthropics/rattle)、[瀏覽器](https://github.com/senko/swb)與[作業系統](https://omarchy.org/)（這些可是整個軟體業曾打造過最複雜的幾類系統）。在越來越多領域裡，我們甚至得不斷去尋找更難的問題來交給模型挑戰。

當打造軟體的阻力越來越低，完成工作所需的時間也在急劇壓縮。過去我曾參與過以數週、數月甚至數年為單位計算的軟體專案。大型新產品、核心基礎設施遷移與新系統，有時需要數百甚至數千名工程師耗費多年才能完成。如今，專案需要這麼長時間已變得微乎其微——過去要幾百名工程師花好幾年才做完的事，現在只要寥寥幾名工程師花上幾[個月](https://www.anthropic.com/research/migrating-api-to-rust)就能做到。從靈感發想到正式上線之間的距離不斷縮短。這不僅發生在我自己和同事的工作中，也是我與朋友、[客戶](https://www.salesforce.com/news/stories/how-engineering-became-agentic/)以及各位 [CTO](https://claude.com/office-hours) 交流時反覆聽到的切身感受。

當然仍有例外：部分大型基礎設施專案仍需耗時數月；牽動大量使用者或需要跨多團隊協作的重大產品變動，也還是可能花上不少時間。多數情況下，拖慢進度的原因來自與非工程職能、其他團隊與組織的協調，或是公司既有的內部流程。有些時候，也仍需要相當程度的人力引導，才能讓模型產出正確的程式碼、結構一致的系統與好用的產品——這正是我目前仍在努力克服的挑戰，我也預期很快就會隨著更先進的模型而獲得改善。

![逼近事件視界的視覺概念圖](./assets/media/fig-software-singularity-inside.png)

*圖：逼近事件視界（Approaching an event horizon）。*

展望未來正變得越來越困難。當我剛成立 Claude Code 團隊時，我們會制定六個月的產品路線圖（roadmap）來規劃前進方向。我們第一份路線圖花了 4 到 6 個月完成；下一份縮短為 2 到 3 個月；接著只花了一個月；此後我們乾脆放棄了長期路線圖，轉而專注於精進我們用來迭代與決定「下一步該做什麼」的**流程**。身為團隊，我們會先訂立目標、就共同方針達成共識，接著就放手讓個人與子團隊自行決定如何達成。我越來越深刻地體會到，打造軟體最花心力的部分早已不再是寫程式，而是**清楚闡述（articulating）**該打造什麼：產品要解決的問題、高階系統設計，以及驗證假設的方法。一旦我們能把這些條件說清楚，就能將執行交給 Claude 去建構，而我們則專心發想下一個重大構想。

我常常問自己：未來的軟體會長什麼樣子？試想向 1950 年的程式設計師解釋 Chromium，或向 1970 年代的遊戲開發者解釋《俠盜獵車手》（Grand Theft Auto）——因為當時的抽象層級還沒堆疊到足夠的高度，打造軟體又慢又繁瑣，人們根本難以想像如此龐大的應用程式，更別提市場會對大量網路應用與家用電玩產生需求。我也常想，如果向我的祖父——一位活躍於 1960 與 70 年代的程式設計師——解釋如今只要透過提示詞，連非工程師都能在轉瞬之間寫出自己想要的軟體，他會有什麼感受。隨著我們沿著抽象階梯一路向上，我們迎來了全新的高階程式語言，而它竟然就是英語（或日語、西班牙語……）！這兩件事在幾十年前肯定都聽起來像是天方夜譚。那麼，十年後又會出現什麼在今天的我們聽來覺得不可思議的事物呢？

身為程式設計師，日常工作很容易讓人埋首其中；但退後一步來看，過去這兩年其實代表了一場典範轉移（phase shift）。一個小團隊能完成多一個數量級的工作、速度快上一個數量級，並挑戰過去因為團隊太小或缺乏特定學經歷而遙不可及的高難度軟體專案。我們越來越難看清前方的模樣，因為往往在我們剛想像出來的那一刻，就已經能直接把它做出來了。每一天，我都覺得真正的限制早已不再是程式碼——而是我自己的想像力，看我能否想出下一步該往哪裡走。

我們正步入**軟體奇點（software singularity）**：也就是軟體「打造的速度比規劃還快」的臨界點。相較於 [Good](https://gwern.net/doc/ai/1966-good.pdf)、[Vinge](https://edoras.sdsu.edu/~vinge/misc/singularity.html)、[Kurzweil](https://www.thekurzweillibrary.com/images/SingularityisNear_Chapter1.pdf) 與 [Hanson](https://spectrum.ieee.org/economics-of-the-singularity) 所提出的奇點，這是一個更狹義的概念。它不需要機器比人類更聰明，只需要機器能把一個想法轉化為可運作軟體的速度，快過我們決定下一步要做什麼的速度。或許，這正是通用奇點正在成形的第一個證據。

接下來會發生什麼？這取決於我們每一個人。
