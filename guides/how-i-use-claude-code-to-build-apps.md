# 我如何使用 Claude Code 開發應用程式（How I use Claude Code to build apps）

現任 Anthropic Claude Code 團隊成員 Addy Osmani 以自己用 Claude Code 打造的 3D 聖誕滑雪板瀏覽器遊戲 **Shred The Halls** 為完整實戰案例，分享 10 招涵蓋終端機與 Desktop App、本機與雲端的開發心法。核心理念只有三句話：**敢於把整件大任務一次交給 Claude、建立讓 Claude 自行操作並驗證成果的迴圈、每次必須人工介入時追問「它缺了什麼」並補齊它**。

- 作者：Addy Osmani（Claude Code @anthropicai）
- 發布日期：2026-12-15
- 原文網址：<https://x.com/addyosmani/status/2132737146096353512>
- 延伸續篇：[如何將更大型的任務交給 Claude Code（12 招進階實戰）](https://x.com/addyosmani/status/2136723307953262903)

---

> **TL;DR**：要有野心。挑一個你覺得對 Claude 來說「太大了」的任務，直接把整件事交給它。接著給 Claude 一套自行驗證成果的方法，例如讓它親自啟動並試玩應用程式。當 Claude 卡關時，追問它「缺少了什麼」並把那個缺口補上，讓它下一次能在沒有你介入的情況下走得更遠。

![How I use Claude Code to build apps 封面主圖](./assets/media/fig-how-i-use-claude-code-to-build-apps-00-cover.webp)

我剛用 Claude Code 做了一款聖誕滑雪板遊戲，叫做 [Shred The Halls](https://claude.ai/artifact/ACwVjAUcdEe4EzqNKdE4YD)。我想藉這個機會，帶你走一遍我平常怎麼用 Claude 開發應用程式，希望裡面的經驗對你有幫助。

![Shred The Halls 遊戲預告影片縮圖](./assets/media/fig-how-i-use-claude-code-to-build-apps-01-4816.webp)

*圖：Shred The Halls 預告片畫面（由遊戲本身的物理與渲染引擎實際錄製）。*

在遊戲裡，你會化身 Claude Code 吉祥物 Clawd，從陽光普照的山頂滑下來、飛躍行駛中的火車、在冰洞裡滑桿，最後降落在極光下的小鎮——這一切全都在單一瀏覽器分頁裡跑起來。

![Clawd 在空中使出 Clawdcopter 特技，背景為真實 Claude Code 畫面與實際遊戲畫面](./assets/media/fig-how-i-use-claude-code-to-build-apps-02-8672.webp)

*圖：Clawd 正在半空中使出 Clawdcopter。畫面中的終端機是真實的 Claude Code，遊戲畫面也是真實運行的成品。*

對我來說，這款遊戲最酷的地方在於：**Claude 給了自己「親自遊玩這款遊戲」的能力**。這正是我的[驗證迴圈（verification loop）](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)的核心。

為了寫這篇文章，它一口氣跑了 **36 趟下山實測**，總計只花了約 10 秒，並抓出「四位滑雪者中有兩位光靠一直按住上方向鍵就能贏得比賽」的平衡性漏洞。照以前的做法，我得自己試玩發現問題，再補發第二則訊息請它修。

如果一個工作階段每 5 分鐘就需要你下一次指令，你最多同時跑兩三個；但如果一天只需要管一兩次，你就能同時開幾十個。因此，**每當我不得不介入時，我都會反問自己：「Claude 剛才少了什麼？」**，然後盡可能在下一次把那個條件補齊。

以下是我整理給終端機與 Desktop App、本機與雲端的 **10 個實戰技巧**。我會全程用這個側專案當範例，因為裡頭的所有細節都可以公開分享。我們團隊每個人的工作流都略有不同，挑對你有用的拿去用就好。

---

## 1. 保持野心，直接要求完成整個建置

多數人只請 Claude 做它實際能力的一小部分。

我以前就寫過[對 Agent 更具野心](https://x.com/addyosmani/status/2128026328871952420)的重要性。早期模型能力還弱的時候，我們學會把任務切成很小的碎片，這個習慣一路留到現在。Shred The Halls 有四位角色、三種模式與三公里長的雪道；但我不會來回對話 50 輪慢慢拼，而是起手就給這樣一段提示詞：

```text
Build a 3D Christmas snowboarding game where I can ride as Clawd.
Start on a sunny summit and finish in a village under the northern
lights. Carving should feel fast and big jumps should feel huge. It
has to work on my phone. Play it yourself, then cut me a trailer.

Keep in mind that I need this to have an incredibly high bar for
detail and quality. I want the sound effects and the music to be
amazing.
```

> （做一款能扮演 Clawd 的 3D 聖誕滑雪板遊戲。從陽光山頂出發，終點在極光下的村莊。刻滑要夠快、大跳躍要有騰空感，而且必須能在手機上順跑。你自己先玩過，再幫我剪一支預告片。記住我對細節與品質的標準極高，音效與音樂都要非常出色。）

注意看，這段提示詞裡**隻字未提框架或物理引擎**。

它只描述「玩起來的感覺」，而所謂的感覺其實是一連串微小決策的總和：當你衝出最大跳台時，時間放慢到約一半速度、鏡頭拉遠、音樂變得低沉悶響。只要你把優先順序講清楚，Claude 就能自行做出這類細節決定。同樣的手法也完全適用在十年的老舊程式碼庫：

```text
Checkout feels slow on cheap Android phones. Find out why and get it
under two seconds without changing the payments API. Send me a
recording of before and after.
```

> （結帳流程在平價 Android 手機上感覺很慢。找出原因，在不改動付款 API 的前提下壓到 2 秒以內，並傳給我優化前後的錄影對照。）

我非常喜歡要求 Claude **交出錄影**，因為這會迫使它必須親自操作應用程式才能拍到畫面。以 Shred The Halls 為例，預告片直接跑在真實的物理與渲染引擎上——它不可能在不真的跳過火車的情況下，錄出跳火車的鏡頭。

我也建議你試著要求「超出你以為可能」的程度。做 Shred The Halls 時，我告訴 Claude 做完之後要把遊戲變得「好上 5 到 10 倍」。面對你覺得已經不錯、但還能更上一層樓的專案，不妨試試：

```text
this page is fast, but I think there's a 10x speedup we've missed. Go
find it. Don't change the core functionality of the app and show me
the before/after timings
```

> （這個頁面已經很快了，但我覺得我們漏掉了一個能再快 10 倍的空間。去把它找出來，不要改動核心功能，並給我看前後耗時數據。）

還寫不出那第一段大方向提示詞？那就**請 Claude 先訪談你**，並幫你把答案整理成規格。那些你答不出來的問題，正是動工前最值得先釐清的事。

> *註：真正好玩的遊戲依然需要設計意圖——角色、世界觀、關卡節奏，尤其是如果你想讓人一玩再玩。這裡的技巧與深度設計完全相容，只取決於你願意在前期投入多少時間來拉高成品上限。*

---

## 2. 只對一個 Claude 說話，讓它去指揮其他 Claude

當你要打造更複雜的東西時，把它放進一個 [Claude Project](https://code.claude.com/docs/en/claude-projects)。Project 是一個與「協調者（coordinator）」長期進行的對話；協調者會把工作分派給多個執行緒（threads），每條 thread 都是一個完整的 Claude Code 工作階段（預設跑在獨立的雲端機器上），它會閱讀各執行緒的回報，同時隨時保持待命回覆你。

這讓你的工作方式可以更「隨性」一點：你可以試玩幾輪遊戲，把剛看到的各種問題（例如雪崩掉幀、極光太暗）加上新點子（例如想和自己的殘影競速）全部塞進同一則訊息丟給它。過一會兒你又發現煙火會卡頓，協調者會自己判斷該通知哪一條既有 thread 更新。

![Claude Project 協調者將一則訊息拆成四條平行執行緒，並把後續補充精準路由到對應脈絡的執行緒](./assets/media/fig-how-i-use-claude-code-to-build-apps-03-9472.webp)

*圖：一則訊息被拆成四條執行緒，後續追問則自動路由至保有對應脈絡的既有執行緒。*

你可以透過 Project 的 instructions 定義 Claude 什麼時候才該打斷你：

```text
If it's easy to undo, just make the call and let me know what it was.
If you want to change the save format, or merge, ask me first and say what you'd pick. Anything touching the same files, like board physics, stays in the same thread. Commit and push as you go, and leave me a build I can try.
```

> （如果很容易復原，就自己做決定再告訴我你選了什麼。若要改動存檔格式或合併分支，先問我並附上你的建議選項。凡是會動到相同檔案的改動——例如雪板物理——都留在同一條 thread 裡處理。邊做邊 commit 並 push，留一個我可以試玩的版本給我。）

[Projects](https://x.com/ClaudeDevs/status/2108621476538781878) 支援 Desktop、網頁版與手機。在終端機裡，你也可以讓單一工作階段發揮類似作用：「你是協調者（orchestrator），把每項任務派給各自擁有獨立 git worktree 的背景 subagent，再檢查它們交回來的成果。」

---

## 3. 把應用程式設計成「Claude 也能操作」

如果整篇文章你只打算帶走一招，**就帶走這一招**。Shred The Halls 內建了可指定種子的隨機數（seeded randomness）、可單步推進的時鐘（steppable clock），以及從對手角色複製過來的自動駕駛（autopilot）。這代表 Claude 可以把任何角色放到雪山上的任意位置，並在任何一幀暫停檢查。

![Claude 直接跳過前 2.5 公里，精準切入 Santa's Leap 場景驗證](./assets/media/fig-how-i-use-claude-code-to-build-apps-04-4896.webp)

*圖：為了檢查 Santa's Leap，Claude 直接跳過前 2.5 公里的雪道。*

它甚至可以在**完全不渲染畫面**（headless）的情況下遊玩，因此只花 10 秒就完成了 36 趟下山實測（相當於約一小時的實際遊玩時間），把每位角色 × 每種模式 × 三種操作方式全測了一遍：

![Claude 無頭模式 36 趟實測數據表：全自動駕駛 4/4 勝，只按住上鍵竟有 2/4 勝且全數逃過雪崩](./assets/media/fig-how-i-use-claude-code-to-build-apps-05-1424.webp)

*圖：三種遊玩策略的實測統計——光靠按住上方向鍵就有 2 位角色能贏下比賽，而且 4 位全都能逃過雪崩。*

放到你的專案裡，這可能意味著：預先填入種子資料的資料庫、專屬測試帳號、以及能直接跳轉到各種冷門狀態的深層連結（deep link）。**在開發下一個功能之前，先讓 Claude 把這些基礎設施建起來**，之後每一個工作階段都會受惠。在 Desktop App 中，Claude 可以直接在 Browser 面板裡驗證改動；在終端機裡，試試 `/verify`。

為了把啟動與測試流程固化下來，建議在 `.claude/skills/` 建立一個名為 [`verify` 的 Skill](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)。對這款遊戲而言，裡面記錄的就是怎麼啟動遊戲、選角、以及直接跳到 Santa's Leap——Claude 在 commit 之前就會知道要呼叫這個 Skill 自測。

只要 Claude 能「量化量測」某件事，你就能用 [`/goal`](https://code.claude.com/docs/en/goal) 給它一個明確目標：

```text
/goal no rider can win the race by only holding the up arrow, and the
autopilot still wins with all four. No edits to board handling or the test. Print the standings each round. Or stop after 25 turns.
```

> （`/goal` 不能有任何角色只靠按住上方向鍵就贏得比賽，同時自動駕駛使用全部四位角色仍須全勝。不可修改雪板操控手感或測試本身。每輪印出排名數據，最多執行 25 輪即停止。）

設定 `/goal` 後，每一輪結束時會有第二個模型檢查是否達標，沒達標就把 Claude 退回去繼續調。這個審查模型**只能看到對話內容**，所以務必要求 Claude 把數據證據印在終端輸出裡；同時也要明確寫出「不可變動的前提」，否則最省事的作弊法就是把比賽改到沒人能贏。

**絕對不要讓 Claude 擅自修改測試本身**——如果一次改動能動手改掉評分標準，那個檢查機制就失效了。

![Claude 自我遊玩驗證迴圈：1. 給入口（隨機種子／步進時鐘／自動駕駛）→ 2. 10 秒跑完 36 趟組合 → 3. 抓出只按上鍵竟能獲勝並接上 /goal 迭代](./assets/media/fig-how-i-use-claude-code-to-build-apps-06-5456.webp)

*圖：Claude 的 36 趟實測流程，以及由此衍生的 `/goal` 自動修正迴圈。*

---

## 4. 用 Artifacts 快速拍板主觀設計決策

看文字計畫永遠不會知道攝影機該放在 Clawd 身後 3.4 公尺還是 7 公尺；但實際滑上 5 秒鐘我馬上就有感覺。

所以只要遇到涉及「品味與體感」的選擇題，就請它做一個 [Artifact](https://code.claude.com/docs/en/artifacts)——這是 Claude 能直接從終端機或 Desktop 發佈成私人連結的即時互動網頁：

```text
Make an artifact with three cameras for Aurora Woods. Add sliders
for anything you had to guess, and a button that copies my choices
as a prompt.
```

> （幫 Aurora Woods 做一個包含三種鏡頭視角的 Artifact。凡是你得靠猜的參數都做成滑桿，再加一顆按鈕能把我的選擇複製成提示詞。）

有些 Artifact 是長期維護的（邊開發邊讓 Claude 自動更新），有些則是用完即丟的「拋棄式決策小工具」。

![三種遊戲鏡頭並排比較與參數滑桿的拋棄式決策 Artifact](./assets/media/fig-how-i-use-claude-code-to-build-apps-07-7856.webp)

*圖：專為單一決策打造的一次性小工具——同一趟滑雪、同一瞬間下並排檢視遊戲的三種鏡頭角度。*

我的同事 Felix Rieseberg 在[改版個人網站](https://felixrieseberg.com/made-by-mechanical-means/)時，一口氣看了約 25 個原型，再針對喜歡的款式各要了 5 個變體；整個專案跑了大約 60 條執行緒，而且絕大部分都是他在手機上完成的。

當然，最後還是得由你親自體驗。Claude 可以告訴你「只按一個鍵就能跑贏雪崩」，但這究竟算太簡單，還是對聖誕節早晨的五歲小孩來說剛剛好，只有人類能拍板。

如果要開發全新應用，先請它做一個可以實際點擊主要畫面的互動式 UX 原型，調到你滿意為止，再讓 Claude 照著它做出正式產品。

---

## 5. 讓 Subagents 互相辯論反證

我不需要幫 Agent 畫一張龐大的組織架構圖。Claude 自己很會拆解任務，很多時候單一 Agent 就綽綽有餘——這篇文章裡的整套實測甚至完全沒開 subagent。但當你真的需要動用多個 Agent 時，關鍵在於**決定要給每個 subagent 多少脈絡**：

- **支線任務：給滿完整脈絡**。在終端機用 `/subtask` 啟動一個知道整段對話歷史的 subagent，跑完直接回報結果；或者想嘗試更陡的半管雪道時，用 `/fork` 把目前對話複製成新工作階段分頭實驗。
- **程式碼審查：幾乎不給脈絡**。一個全新、沒看過開發對話的 subagent 不知道你的程式碼「應該怎麼運作」，把成品丟給它並請它想辦法弄壞它。一個從未參與建置的 Claude 就抓出了「按 V 切到廣角鏡頭後，暫停選單裡仍顯示 Chase camera」的 bug。對 diff 可以直接跑 `/code-review`；只是別讓它無止盡互修下去——我們內部曾有一個 PR 過夜跑了[超過 50 輪審查與修復](https://claude.dev/blog/solving-code-review-at-anthropic/)才被作者喊停。如果跑了三輪還在冒出新問題，請退一步重新檢視架構。
- **大規模地毯式掃描：每人只分一塊切片**。加上一句「Use a workflow（使用工作流）」就會讓 Claude [寫一支腳本來調度多個 Agent](https://code.claude.com/docs/en/workflows)，確保山腳村莊獲得和山頂一樣細緻的檢查。（Pro 方案請在 `/config` 開啟 Dynamic workflows。）

```text
Use a workflow to stress test all nine zones of the mountain: land
upside down, hit rails sideways, pause in midair. Delegate each finding
to a new agent that attempts to disprove it. Output only findings that
can be reproduced.
```

> （使用 workflow 壓力測試整座山的全部九個區域：倒立著陸、側身撞欄杆、半空暫停。每發現一個問題就派一位新 Agent 設法推翻它，最後只輸出能確實重現的漏洞。）

**最後那兩句千萬別省**，否則你整個下午都會浪費在驗證一堆「聽起來很有道理但其實不存在」的假 bug 報告上。

![依任務類型決定 Subagent 資訊量：支線任務給滿脈絡（/subtask）、審查幾乎不給脈絡（全新 subagent）、大範圍掃描按切片分派（workflow + 反證驗證）](./assets/media/fig-how-i-use-claude-code-to-build-apps-08-0224.webp)

*圖：不同任務該給 subagent 多少上下文——支線任務全給、審查隔離、大掃描切片並搭配第二個 Agent 反證。*

---

## 6. 把 TLA+ 對準你的狀態機

有些 bug 只會在從來沒人試過的特定「事件先後順序」下才會引爆。

透過 **TLA+**，你可以定義系統的各種狀態，再由模型檢查器（model checker）窮舉所有可能的執行順序。多數工程師沒時間從頭學 TLA+，但現在你可以直接讓 Claude 幫你寫。

Claude Code 創辦人 Boris Cherny 也曾對 Claude Agent SDK 做過類似的事，改用形式化證明語言 Lean，靠幾句簡短提示詞就抓出並送出 [16 個修復 bug 的 PR](https://x.com/bcherny/status/2102543349102338309)。

為寫這篇文章，Claude 用 TLA+ 檢查了 Shred The Halls。它注意到「衝線完成」與「寫入存檔」之間有空窗，於是寫了一個 18 行的模型與一條不變量規則（invariant）：**完成的一趟滑雪永遠會被計分**。結果模型檢查器只走四步就把這條規則擊破了。

![Claude 執行 TLA+ 模型檢查器發現 FinishedRunsCount 違規，並在真實瀏覽器重現 496,682 分歸零後完成修復](./assets/media/fig-how-i-use-claude-code-to-build-apps-09-1712.webp)

*圖：Claude 撰寫 `Run.tla`、跑 TLC 抓出四步反例、在瀏覽器重現 496,682 分歸零，修復後重新驗證通過。*

原來玩家衝過終點線後，會先播放 3 秒慶祝動畫才把分數寫入存檔；如果你在這 3 秒內按下暫停再選 Restart，計時器停了、分數直接蒸發。Claude 在瀏覽器裡實際重現出這個場景：明明拿到 **496,682 分**，個人最高紀錄卻變成 **0**。

![TLA+ 抓出的時序漏洞圖解：終點線後 3 秒慶祝期間按下 Pause + Restart 導致存檔永遠不會執行](./assets/media/fig-how-i-use-claude-code-to-build-apps-10-4720.webp)

*圖：TLA+ 揭露的存檔遺失時序，隨後於真實瀏覽器成功重現。*

這個 bug 只花一行程式碼就修好了，但它在先前 36 趟自動測試中從未出現——因為自動駕駛不會失去耐心在慶祝時按重來。如果你正在寫自動存檔、重試機制或資料同步：

```text
Model the sync logic in TLA+. State the invariants in English.
Reproduce each counterexample in the actual implementation, and only then fix it.
```

> （用 TLA+ 為同步邏輯建模，並用英文列出所有不變量。先在實際程式中重現每一個反例，確認屬實後再修復。）

**順序型問題用 TLA+，全輸入性質證明用 Lean**（例如「連擊倍率永遠不超過 10」或「退款金額永遠不超過扣款金額」）。不過兩者測試的都是「程式碼的模型」，模型本身也可能寫錯——務必親自讀懂規則，並堅持看到真實重現。

如果暫時不想碰 TLA+，[屬性測試（property tests）](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)也是讓 Agent 保持誠實的絕佳手段：寫下你認為不可能失敗的斷言（「完成的滑雪一定計分」），再交給 `fast-check` 或 `Hypothesis` 隨機生成數千種操作組合（包含半途暫停與重來）去試圖推翻它。

---

## 7. 闔上筆電，把長任務交給雲端

Shred The Halls 的預告片有 17 個鏡頭、共 1,400 幀，每一幀都要逐張繪製——根本沒人需要盯著螢幕等它算完。這篇文章的所有實測全都是在雲端跑的。

[雲端工作階段（cloud sessions）](https://claude.dev/blog/claude-code-in-the-cloud/)最棒的地方在於：你闔上筆電後它依然繼續跑，而且你隨時能從任何地方回覆。我很喜歡出門在外還能用手機持續打磨遊戲。當你還在針對現有成果反覆微調時可以留在本機互動；一旦你清楚知道「完成」長什麼樣子，就丟上雲端去跑。

![本機微調完刻滑手感後，從選單將預告片算圖任務一鍵接續到雲端執行](./assets/media/fig-how-i-use-claude-code-to-build-apps-11-9440.webp)

*圖：在本機調好刻滑手感，接著把耗時的預告片算圖交給雲端。*

只要電腦保持喚醒，你也可以離開座位遠端操作本機開發環境：

![終端機與 Desktop App 雲端交接、手機遠端啟動與防休眠對照表](./assets/media/fig-how-i-use-claude-code-to-build-apps-12-1952.webp)

*圖：終端機與 Desktop App 的雲端交接（`claude --cloud` / Continue in cloud）、手機遠端啟動（`claude remote-control --spawn worktree`）與防休眠（`caffeinate -i`）對照。*

![Claude Desktop App 的 Settings → Code 畫面，展示手機／網頁遠端啟動與工作期間防休眠開關](./assets/media/fig-how-i-use-claude-code-to-build-apps-13-9168.webp)

*圖：Desktop App 的 `Settings → Code` 設定頁，可開啟手機與 claude.ai 遠端啟動本機工作階段，以及工作期間自動防休眠。*

本機連線完成後，同一個 Project 可以同時混用雲端與本機環境：例如某項任務需要連公司 VPN 或開模擬器測試觸控手勢，你可以直接指定該條 thread 在你的本機電腦上跑。

離開電腦前，務必先**保護好 `main` 分支並設定 Auto Mode**。雲端 Project 執行緒不會套用 repo 裡的本機 hooks 或權限規則，因此請在 CI 中設好必要檢查，並盡量減少分享出去的敏感密鑰。起步設定可參考 [Claude Code 最佳實踐](https://code.claude.com/docs/en/best-practices)。

至於本機工作階段，你可以更進一步針對不可逆操作（例如丟棄未提交改動）設定 [deny 規則](https://code.claude.com/docs/en/permissions)——Claude Code 會在 Auto Mode 介入之前就先強制攔截。

---

## 8. 把本機工作階段當成收件匣來管理

有些任務還是留在本機最合適。在沒有 GPU 的雲端機器上，Shred The Halls 每算一幀要花 1 到 3 秒；拿來截靜態圖還行，但完全看不出雪崩特效到底順不順。

在終端機執行 `claude agents` 就能打開[所有背景工作階段清單](https://code.claude.com/docs/en/agent-view)，像收件匣一樣分門別類顯示「待審查（Ready for review）」、「待回覆（Needs input）」、「進行中（Working）」與「已完成（Completed）」。你也可以直接在底下輸入新任務，它會自動開一個乾淨的 git worktree 開始動工。

![終端機 claude agents 介面：如收件匣般呈現 Ready for review、Needs input、Working、Completed 各執行緒狀態](./assets/media/fig-how-i-use-claude-code-to-build-apps-14-2576.webp)

*圖：`claude agents` 收件匣檢視——一眼掌握哪些背景任務完成待審、哪些正等你拍板。*

在 [Desktop App](https://code.claude.com/docs/en/desktop) 裡，Claude 甚至可以讀取並傳訊給你其他的本機工作階段。你可以直接問其中一個 Claude：「我哪些工作階段正在等我？而且 ghost rider 和 rival pace 的改動會不會衝突？」接著按住 `Option` 點選某個工作階段（Windows 與 Linux 為 `Alt`），就能在分割檢視中並排處理。

![Claude Desktop 分割檢視：左側 Aurora 回答待處理工作階段與衝突分析，右側同步開啟 iOS touch 回答確認問題](./assets/media/fig-how-i-use-claude-code-to-build-apps-15-6720.webp)

*圖：Aurora 在左側回答跨工作階段狀態，右側同時以分割視窗開啟正在等待回覆的 `iOS touch`。*

幾個能大幅提升本機多工體驗的小細節：

- 在 `.worktreeinclude` 列出你的開發用 `.env`，這樣每次建立[新的 worktree](https://code.claude.com/docs/en/worktrees) 時就會自動帶過去。
- 請 Claude 替每個 worktree 分配獨立的 port 與資料庫，避免 A 工作階段高高興興地跑去驗證 B 工作階段的雪崩畫面。
- 如果希望新 worktree 基於你尚未 push 的本機 commit（而不是遠端預設分支），把 `worktree.baseRef` 設成 `"head"`。
- 在你信任的 repo 裡，前景終端工作階段收尾時可以直接跑 [`/ship`](https://code.claude.com/docs/en/ship-command)——Claude 會自動開 PR、自我審查，並一路處理 CI 失敗與審查留言，直到準備好讓你按下合併。

不過，凡是**高風險改動**，或會成為其他程式碼範本的**關鍵設計模式**，我仍然堅持[由人類親自閱讀程式碼或檢視 Claude 提供的證據](https://claude.dev/blog/solving-code-review-at-anthropic/)。

![改動風險與人工審查層級對照：小錯字綠燈即合、手感改動親自試滑、存檔格式改動必須人工讀碼](./assets/media/fig-how-i-use-claude-code-to-build-apps-16-3536.webp)

*圖：改動風險越高越需要人類介入——選單錯字交給測試與 `/code-review` 綠燈即合併；新刻滑手感要親自試玩；改存檔格式則必須人工審碼確認舊存檔相容。*

---

## 9. 放手讓它自動壓縮上下文（Compact）

當對話變長時，Claude 會自動把前面內容壓縮成摘要並繼續工作。在目前的 1M-token 模型上，這件事預設會在[大約 400k token 時觸發](https://code.claude.com/docs/en/model-config#compaction-near-400k-on-a-1m-model)，我建議保持預設不用動它。

摘要的缺點是會丟失部分細節——雖然多數時候這無傷大雅。真正該問的問題是：**「一個全新的工作階段，光靠磁碟上的檔案能不能接著做下去？」** 我無意間驗證過這一點：負責實測 Shred The Halls 的工作階段手上有所有遊戲檔案，但完全沒看過先前的開發對話，結果幾分鐘內就順利滑起來了。

它唯一復原不了的是「**當初為什麼這樣決定**」。例如遊戲的存檔鍵名叫 `clawdmus`，沒人寫註解解釋原因；如果後來有個熱心的 Agent 順手把它改成跟遊戲標題一致，所有玩家解鎖的雪板就會瞬間歸零。因為根目錄的 `CLAUDE.md` 在每次 compaction 後都會重新載入，我會在裡面寫上這樣的規則：

```text
On long tasks, keep a NOTES.md with the goal, what we decided and why, what didn't work, and what's next. Go read it after you compact.
Don't rename the clawdmus save key. Existing saves depend on it.
```

> （執行長任務時，持續維護一份 `NOTES.md`，記下目標、我們做了哪些決定與原因、哪些嘗試行不通、以及下一步要做什麼。每次 compact 之後立刻去讀它。絕對不要重新命名 `clawdmus` 存檔鍵，既有存檔仰賴它運作。）

這些筆記不只在壓縮後救命，當你把任務搬上雲端、或是週一回到座位時一樣好用。如果想從源頭避免對話變亂，側邊小問題請用 `/btw`，走歪路時直接 `/rewind` 退回重來，別花時間跟它爭辯。你也可以在壓縮時主動交代重點：`/compact keep the carving and camera decisions, the trailer is next`。

有時候歪路走太遠已經來不及挽回——那我會乾脆整包重來，先請 Claude 寫下這趟學到的教訓，再開一個全新的工作階段、用更好的第一段提示詞重新出發。

---

## 10. 讓 Claude 幫你打造專屬開發環境

每當你心裡冒出「要是 Claude Code 能多這個功能就好了」，直接描述需求並請它幫你寫一個 [Mod](https://claude.dev/blog/getting-started-with-claude-code-mods/)——Mods 同時支援終端機與 Desktop App。

舉例來說，我請 Claude 寫了 **Blast Radius**（遇到危險指令前先暫停並預覽會改動哪些範圍），以及 **Token Weather**（幫我預報 context window 的天氣狀況——對，我知道我剛才說放手讓它 compact，但我上山滑雪前還是想先看一眼天氣預報）。

![自製 Token Weather Mod 顯示在輸入框上方，三位 subagents 正於主上下文之外處理雪崩效能問題](./assets/media/fig-how-i-use-claude-code-to-build-apps-17-0432.webp)

*圖：自製的 Token Weather Mod 顯示於輸入框上方；三位 subagents 正同步處理雪崩問題，且不佔用主上下文。*

只要你發現自己在重複做同一件事，就把它自動化：
- **同一個問題糾正過兩次？** 寫成一條 lint 規則。
- **有 bug 溜過防線？** 問 Claude「原本應該靠哪個檢查擋下來」，連同修復一起把檢查補上。
- **反覆送出同一段提示詞？** 改用排程任務（scheduled task），連第一則訊息都省了。以下就是我幫 Shred The Halls 設的夜間雪道巡邏員：

```text
/schedule every night, ride Shred The Halls with every rider in every
mode. If anyone gets stuck or a high score doesn't save, open a PR
with a repro and a fix. Otherwise stop.
```

> （`/schedule` 每天晚上用每位角色在每種模式跑一遍 Shred The Halls。如果有人卡死或高分沒存進去，就開一個附重現步驟與修復的 PR；沒問題就直接結束。）

Claude 不會每次都修對。如果你隔天起床看到一個不想合併的 PR，就把 Claude 缺的條件補進上面那段提示詞裡，讓它明晚變聰明。另外，每當有新模型推出時，記得跑一次 `/doctor prompt-audit`，把已經過時的舊指令從設定裡清掉。

---

## 今晚就試試看

大膽一點！挑出那個你一直拖著沒動手的大任務。

寫一段話把目標與體感講清楚、要求它交出一支示範影片，然後放心去睡覺。隔天早上醒來，想想你打算送出的第二則訊息是什麼，然後反問 Claude：**「你昨天少了什麼，才沒辦法自己走到這一步？」**

![Pangram 人工撰寫檢測結果：97% Human、3% AI](./assets/media/fig-how-i-use-claude-code-to-build-apps-18-6352.webp)

*圖：作者文末附上的 Pangram 文本檢測結果（97% 人類撰寫）。*
