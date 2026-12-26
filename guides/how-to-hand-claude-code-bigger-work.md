# 如何將更大型的任務交給 Claude Code（How to hand Claude Code bigger work）

現任 Anthropic Claude Code 團隊成員 Addy Osmani 分享 12 招進階實戰心法，教你如何把 Claude Code 從「修單一 bug 的工具」升級為能**自主驗證、處理大型系統任務、同時讓你牢牢掌控風險**的開發夥伴。全文以 Claude Desktop App 與雲端工作階段（Cloud）為主軸，並附上終端機對應指令與可直接複製貼上的提示詞、Hook 與 Auto Mode 設定片段。

- 作者：Addy Osmani（Claude Code @anthropicai）
- 發布日期：2026-12-26
- 原文網址：<https://x.com/addyosmani/status/2136723307953262903>

---

我先前已經寫過[我如何使用 Claude Code](https://x.com/addyosmani/status/2132737146096353512)，涵蓋驗證機制、Projects，以及盡可能把工作搬上雲端的威力；也曾撰文探討[代理式測試（agentic testing）](https://x.com/addyosmani/status/2133821323004760171)。

現在我們再往前一步，補充更多實戰技巧！你的目標應該是**賦予 Claude 自行[驗證（verify）](https://x.com/addyosmani/status/2111604705340326393)成果的能力**。當你讓它能親自啟動應用程式、執行測試並驗證自己的推論時，它就會從「只會修下一個 bug 的工具」，蛻變成能力強大得多的問題解決者。

![Addy Osmani 的 Claude Code 工作流總覽：設定大目標、讓 Claude 拆解與驗證、人工審閱證據並針對缺口補齊規則、verify skill 或連接器](./assets/media/fig-how-to-hand-claude-code-bigger-work-00-overview.webp)

*圖：Addy Osmani 的大型任務交付總覽——從「給出明確目標、限制與驗證標準」到「Claude 拆解執行與自測」，最後「依風險審閱證據並持續補齊環境缺口」。*

以下再提供 **12 個實用技巧**：第 1 招聚焦於賦予 Claude 自我驗證能力，其餘 11 招則專注於如何在「維持掌控權」的前提下，把更大型的任務交給它處理。內容以 **Desktop App 與 Cloud 優先**，若終端機指令不同會一併註明，每招都附上可直接複製貼上的片段。建議你今天就先試試其中至少一招——我最推薦從第 1 招開始！

---

## 1. 教會 Claude 如何啟動並測試你的應用程式（驗證基石）

單元測試全數通過，**並不代表你的應用程式真的起得來**。你應該讓 Claude 也能驗證「實際啟動與運作」，但前提是先讓它學會怎麼把你的專案跑起來。如果專案比較複雜（例如需要 token、先起資料庫，或有非標準啟動指令），可能需要幾輪嘗試；而且每次開新 session 它都可能得重新摸索一遍。最好的做法是給它一次性的學習工作階段，並請它把流程寫成一個 **Skill**。

![教會 Claude 啟動並測試應用程式：透過 /run-skill-generator 學一次，並依情境搭配使用者流程、屬性測試、TLA+ 與 Lean 驗證](./assets/media/fig-how-to-hand-claude-code-bigger-work-01-run-test.webp)

*圖：透過 `/run-skill-generator` 記錄啟動與驗證方式，再依問題性質結合使用者流程、Property Tests、TLA+ 與 Lean 建立分層驗證迴圈。*

在一個小型示範伺服器上，Claude 只花了約半分鐘就寫好一個精簡 Skill，詳述啟動指令、所需 token 與基本冒煙測試。在反覆嘗試的過程中，它甚至意外發現「查詢未知港口會導致整台伺服器崩潰」的既有機制漏洞——而原本根本沒有人請它查這個問題。

```shell
/run-skill-generator
```

> **實用提醒**：把 Claude 產生的 Skill commit 進 repo 之前，**務必先親自讀過一遍**——之後不只你與團隊會用到，所有 Claude（包含雲端工作階段）都會執行它。當啟動方式都記錄妥當後，你就能用 [`/verify`](https://code.claude.com/docs/en/skills#run-and-verify-your-app) 確保改動不只通過測試，在實際跑起來的 App 中也正常運作。在 Desktop App 中，Claude 甚至可以在 Browser 面板直接開啟你的應用並實際點擊操作，你也能在旁全程觀看。
>
> 官方文件：[Running and verifying your app](https://code.claude.com/docs/en/skills#run-and-verify-your-app)｜[Previewing your app](https://code.claude.com/docs/en/desktop#preview-your-app)

驗證本身就是一門深厚的學問，也是我最建議團隊投入時間的領域——包括端對端測試（E2E）、功能地圖（feature maps）、屬性測試（property tests）、TLA+、Lean，以及多代理對抗式審查（multi-agent adversarial reviews）。這些工具都能在問題失控前提早抓出錯誤。只要給 Agent 驗證自己成果的方法，產出品質就會有戲劇性的提升。

---

## 2. 把完整、更有野心的問題交給 Claude

如果你只叫 Claude「修好這個 crash」，你只會得到一個修好的 crash；但你真正想要的，是一個**不會崩潰的應用程式**。

你完全可以直接這樣要求。唯一的條件是：**讓 Claude 看見和你一樣的資訊**——包含你的 crash reports、哪個版本對應哪個 commit，以及重現問題的步驟。

![把完整問題交給 Claude：從單一修補放大為批次歸因、重現修復與盤點缺少的系統權限](./assets/media/fig-how-to-hand-claude-code-bigger-work-02-ambitious.webp)

*圖：提供完整 crash reports 與版本上下文，讓 Claude 一次找出根因、補齊測試，並列出每週自動執行所需的連接權限。*

在一個包含 12 份 crash reports 的示範專案中，Claude 成功將其中 11 份歸納為兩個根本原因、逐一重現並修復，還替兩個案例補齊測試；同時它也誠實回報最後 1 份報告目前資訊不足無法判讀，並列出若要每週自動處理這類問題，還需要補上哪些存取權限。

可複製提示詞：

> `Look at the crash reports in crash-reports/ and find the causes behind most of them. Reproduce each one, fix it, and show me it no longer happens. Then tell me what access you were missing, so that you could do this every week without me.`
>
> （查看 `crash-reports/` 中的當機報告，找出造成多數問題的根本原因。逐一重現、修復並證明問題不再發生。最後告訴我你缺少了哪些存取權限，讓我幫你補齊，之後你就能每週獨立執行。）

不知道從何開始？回頭看看你上一次交給 Claude 的小任務，把它**往上拉高一個層級**：
- 從「修好這個測試」→「修好我們所有的 flaky tests，並讓它們長期保持穩定」
- 從「修好這個 bug」→「掃描整個回饋佇列，逐一修復並驗證每個 bug」

> **實用提醒**：先挑一個特定領域開始，並仔細閱讀前幾次修復的細節。特別留意 Claude 對提示詞「最後一句」的回答——那份清單基本上就是你接下來該幫它串接的工具清單。（在 Desktop App 中，點擊輸入框旁的 `+` 即可找到 **Connectors**。）

---

## 3. 描述想要的結果，把執行步驟留給 Claude

我們很容易忍不住想幫 Claude 寫好完整 SOP：「先做 A、把結果存到某個檔案、再開另一個 Agent 處理，最後回報給我」。但通常 Claude 會照單全收你的流程，即使其實存在更有效率的解法。面對大型任務時，只要清楚說明**期望結果、限制條件、以及驗收標準**，其餘做法就留給它發揮。

![描述結果而非步驟：給予明確數值目標、限制條件與驗收方式，讓 Claude 自行剖析瓶頸並優化](./assets/media/fig-how-to-hand-claude-code-bigger-work-03-outcome.webp)

*圖：只給目標（20,000 筆匯出壓在 100ms 內）與限制（輸出不變、測試全過），讓 Claude 自主找出瓶頸並量測前後數據。*

在我們的示範專案中，CSV 匯出原本耗時約 **3.2 秒**。Claude 自行剖析程式碼、找出三個效能瓶頸，最終將執行時間壓縮至約 **40 毫秒**，並驗證輸出結果完全一致——而提示詞從頭到尾都沒提到瓶頸在哪裡。

可複製提示詞：

> `The CSV export in src/export.js is too slow. Get an export of 20,000 readings under 100 ms, with the same output as today and every test still passing. How you get there is up to you. Show me the times before and after.`
>
> （`src/export.js` 的 CSV 匯出太慢了。請將 20,000 筆讀數的匯出時間壓到 100 ms 以內，輸出內容須與目前完全一致，且所有測試都要通過。做法由你決定，完成後請提供優化前後的耗時對照。）

> **實用提醒**：明確的**量化數字**能發揮極大威力，因為 Claude 可以反覆量測並持續迭代直到達標，所以大膽設一個偏積極的目標吧！若是長時間執行的任務，可以搭配 [`/goal`](https://code.claude.com/docs/en/goal)，由另一個模型協助判斷是否已達成目標。如果任務沒有具體數字，也可改用其他基準對照（例如失敗測試、截圖或舊版行為）。務必明確列出限制條件（例如「不要動這些檔案」）；只有在步驟本身至關重要（如發版流程）時，才需要把步驟寫死。
>
> 官方文件：[Give Claude a check to run](https://code.claude.com/docs/en/best-practices#give-claude-a-check-to-run)｜更多範例見 [Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)

---

## 4. 動手做大任務前，先讓 Claude 訪談你

大型任務中往往藏著許多你忘記交代的決策細節，等到 Claude 已經替你做好決定時才發現——那時候它其實只是在猜。小任務猜錯無傷大雅，但跑了好幾個小時的大型任務，如果做到最後才發現第一個假設就錯了，肯定令人崩潰。因此，**動工前先讓它反過來訪談你**。

![先讓 Claude 訪談你：每次只問一題、從影響架構的關鍵問題開始、附上它的最佳猜測，最後整理決策摘要](./assets/media/fig-how-to-hand-claude-code-bigger-work-04-interview.webp)

*圖：在動工前由 Claude 進行結構化訪談，先釐清會改變架構的設計取捨，再交給雲端工作階段長時間執行。*

可複製提示詞：

> `I want to let customers download their tide history as CSV from this project. Before you plan or write anything, look at the code, then interview me about what's still unclear. Ask one question at a time, start with the ones where my answer would change the design, and give me your best guess with each. Stop when the rest no longer matters, and sum up what we decided.`
>
> （我想讓客戶能從這個專案下載潮汐歷史 CSV。在你規劃或寫任何程式碼之前，先看過專案程式碼，接著針對還不清楚的地方訪談我。每次只問一個問題，優先問會改變設計架構的題目，並附上你目前的最佳猜測。等其餘細節不再影響大局時就停止，並整理一份我們的決策摘要。）

在上一招的專案中，Claude 讀完程式碼後問的第一個問題就是：「這個專案只要負責產出檔案，還是連同客戶身分驗證與下載流程都要一併處理？」因為它同時附上了自己的最佳猜測，回答起來非常迅速。

> **實用提醒**：趁你還在電腦前做完這段訪談，接著就能把**決策摘要**丟給雲端工作階段去跑。如果你對程式碼庫本身也很陌生，可以先請它做一次 Thariq Shihipar 所說的 **「盲點掃描（blind spot pass）」**，讓 Claude 告訴你「你不知道自己不知道的事」。
>
> 另外，有些問題只有在動工後才會浮現，可以在提示詞裡多加這一段：
>
> `Keep an implementation-notes.md as you go. If you have to depart from what we agreed, take the safer option, write down what you did and why, and carry on. Read that file first when you come back.`
>
> （執行過程中持續維護一份 `implementation-notes.md`。如果不得已必須偏離我們原先約定的方案，請選擇較安全的選項、記下你做了什麼與原因，然後繼續執行。等你回來檢視時，先讀這份檔案。）

---

## 5. 用第二個 Claude 挑戰第一個的結論

當你請同一個 Claude 檢查自己的分析時，本質上只是在請它驗證自己原有的假設。更有效的做法是：**把結論交給一個全新、獨立的 subagent，要求它盡力去推翻這些結論**。

![用第二個 Claude 挑戰結論：由獨立 subagent 實際執行程式碼嘗試反證，只保留經得起考驗的真問題](./assets/media/fig-how-to-hand-claude-code-bigger-work-05-second-claude.webp)

*圖：以對抗式雙 subagent 驗證結論——第一個列問題、第二個實測反證，過濾掉假警報並保留可重現的真漏洞。*

拿第 1 招的示範伺服器實測：第二個 subagent 實際啟動了 App 並送出多組惡意／異常請求，最後產出一份附有實際執行指令的清單，修正了第一個 subagent 的幾項誤判，並確實保留了兩種會讓伺服器崩潰的真實漏洞。

可複製提示詞：

> `Have one subagent list everything wrong with server.js. Then have a second, fresh subagent try to prove each finding wrong by running the code. Show me only the ones that survive, with what you ran.`
>
> （派一個 subagent 列出 `server.js` 所有的問題；接著派第二個全新的 subagent 實際執行程式碼，嘗試證明每項發現都是錯的。最後只顯示撐過反證的發現，並附上實際執行的指令。）

> **實用提醒**：跑兩個 subagent 成本較高，建議保留給關鍵程式碼。這招同樣適用於文件與寫作——請第二個 subagent 專門抓出缺乏依據的論點。在 Desktop App 中，可以從 **Background tasks** 面板即時查看各個 subagent 的工作進度。
>
> 如果遇到競態條件（race condition，例如兩個 worker 搶同一份工作），可以更進一步請 Claude 用 **TLA+** 建立模型模擬、找出觸發問題的事件序列，並在動手修復前先在真實程式碼中重現它。詳見我的專文：[Testing for coding agents](https://addyo.substack.com/p/testing-for-coding-agents)。
>
> 官方文件：[Best practices](https://code.claude.com/docs/en/best-practices)

---

## 6. 用 Stop Hook 在收尾前自動觸發測試

設定一個 **Stop hook**，讓 Claude 每次準備宣告完成時自動跑測試；只要有任何測試失敗，它就會回頭繼續修，避免你回來後只看到一句「已完成」外加一個壞掉的 build。

不過要注意：必須確保 Stop hook **不會和你的提示詞互相衝突**，而且專案一開始的測試本來就要是綠燈（可通過的）。

![使用 Stop Hook 自動觸發測試：在 Claude 準備結束回合時強制跑測試，失敗即阻擋並退回修復](./assets/media/fig-how-to-hand-claude-code-bigger-work-06-stop-hook.webp)

*圖：在 `.claude/settings.json` 配置 Stop Hook，確保收尾前自動驗證測試；若與提示詞限制衝突，連續阻擋 8 次後系統會自動介入中止迴圈。*

舉例來說，在一個簡單專案中，提示詞要求 Claude「只能修改某一個檔案」，但真正修好測試卻必須動到第二個檔案。結果就陷入了「Claude 遵守提示詞不改第二檔 ↔ Stop hook 反覆擋下」的僵局，最後由 Claude Code 強制介入中止。

可複製設定（`.claude/settings.json`）：

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          { "type": "command", "command": "npm test >&2 || { echo 'Tests failed'; exit 2; }" }
        ]
      }
    ]
  }
}
```

> **實用提醒**：把設定加入專案的 `.claude/settings.json` 並 commit 進 repo，這樣 Desktop App 與該 repo 的雲端工作階段都會自動執行。（注意：Project 底下的子執行緒目前不會觸發 Stop hook，該情境需仰賴 CI。）連續被阻擋 8 次後，Claude Code 會在第 9 次覆寫並結束回合；只要 Claude 再次呼叫工具，計數器就會歸零。若測試套件太慢，可只讓 Stop hook 跑核心子集。最後別忘了，測試只涵蓋你想到的情境，記得搭配第 1 招一起使用。
>
> 官方文件：[Stop hooks](https://code.claude.com/docs/en/hooks#stop)

---

## 7. 如果同件事你要糾正 Claude 兩次，就把它寫成規則

在對話裡臨時糾正 Claude 當然沒問題，但下週開新 session 時呢？難道又要重打一次？只要你發現自己在重複糾正同一件事，就該把它**固化成規則**。

![糾正兩次就寫成規則：把重複踩雷寫進 CLAUDE.md、找出反模式來源，並定期用 /doctor prompt-audit 清理](./assets/media/fig-how-to-hand-claude-code-bigger-work-07-make-rule.webp)

*圖：將重複糾正沉澱為精簡的 `CLAUDE.md` 規則或 Skill，並回頭盤點是否因缺少關鍵上下文所致。*

在一個示範專案裡有個舊版日期工具函式。照以下方式要求後，Claude 用一行清楚寫明了新版 helper 的名稱與路徑，甚至順手抓出專案裡還殘留著呼叫舊版 helper 的檔案（這正是誤導它的源頭）。

可複製提示詞：

> `You used the old date helper again. Add a short rule to CLAUDE.md so this doesn't happen next time, say where the new helper is, and show me the line before you save it.`
>
> （你又用到舊版的日期 helper 了。請在 `CLAUDE.md` 加一條簡短規則避免下次再犯，寫明新版 helper 的位置，並在存檔前先給我看那一行。）

有時候真正缺的不是規則，而是 Claude 根本沒看到你手上的資訊。你也可以這樣問它：

> `What would you have needed to see to get this right the first time?`
>
> （你當初需要看到什麼資訊，才能第一次就做對？）

答案可能是一份 log、一張 ticket 或一份它存取不到的設計文件。只要串接一次，整個專案後續的所有任務都能受惠。

> **實用提醒**：盡量把 `CLAUDE.md` 控制在 **200 行以內**（過長會稀釋規則效力）；若是完整工作流程，改寫成 **Skill**。兩者都在 repo 裡，雲端工作階段同樣能讀取。建議定期（至少每次換新模型時）清理 `CLAUDE.md`，可用 [`/doctor prompt-audit CLAUDE.md`](https://code.claude.com/docs/en/memory#audit-your-instruction-files) 檢視哪些規則建議刪除或改寫及原因，在你核准前不會做任何更動。
>
> 延伸閱讀：[When to add to CLAUDE.md](https://code.claude.com/docs/en/memory#when-to-add-to-claude-md)

---

## 8. 用自然語言告訴 Auto Mode 什麼能做、什麼不能做

如果你開啟了 **Auto Mode**（由模型自主判斷操作安全性，可在輸入框下方的模式選單切換），應該像帶新同事一樣，**用白話文清楚告訴它邊界在哪裡**——例如它不會憑空知道你專案裡的某個資料夾絕對不能被覆寫。

![用白話文設定 Auto Mode：透過 soft_deny、allow 與 permissions deny 規則劃清安全邊界](./assets/media/fig-how-to-hand-claude-code-bigger-work-08-auto-mode.webp)

*圖：在 `~/.claude/settings.json` 用自然語言定義 `soft_deny` 與 `allow`，並對絕對不可異動的目錄疊加 `permissions` 的 `Edit(...)` deny 規則。*

你可以用 `soft_deny` 告訴 Auto Mode 不該做哪些事，用 `allow` 放行它常卡住的日常安全操作。軟規則（`soft_deny`）可在特定要求下被覆寫，硬規則（`hard_deny`）則不可覆寫。

可複製設定（`~/.claude/settings.json`）：

```json
{
  "autoMode": {
    "soft_deny": [
      "$defaults",
      "Deleting or rewriting anything under data/tide-archive/"
    ],
    "allow": [
      "$defaults",
      "Restarting the harbor-log dev server on port 4000"
    ]
  }
}
```

> **實用提醒**：清單中務必保留 `"$defaults"`，以免覆蓋掉內建的預設安全行為。這段設定要寫在個人家目錄的 `~/.claude/settings.json`（專案內的 `settings.json` 會忽略它），Desktop App 與終端機都會讀取；但雲端工作階段跑在別台機器上，讀不到你的家目錄設定，因此**同時要在 repo 根目錄的 `CLAUDE.md` 用普通句子寫清楚**，Auto Mode 一樣會納入考量。
>
> 最後，如果有某個資料夾你**絕對不允許編輯**，別只靠 `soft_deny`——因為 Auto Mode 通常會直接核准專案內的檔案編輯而不經過這層檢查。請額外加上 `permissions` 的 deny 規則（例如 `Edit(data/tide-archive/**)`）並 commit 進專案的 `.claude/settings.json`（這樣雲端工作階段也會套用），同時保留 `soft_deny` 來防範像 `rm` 這類 shell 指令。
>
> 在終端機中，也可以從 `/permissions` 的 Auto mode 分頁調整，或執行 [`/auto-mode-setup`](https://code.claude.com/docs/en/auto-mode-config) 快速產生初稿。
>
> 延伸閱讀：[Configuring auto mode](https://code.claude.com/docs/en/auto-mode-config)

---

## 9. 把長時間任務搬上雲端，安心闔上筆電

執行耗時任務時，完全沒必要綁死你的筆電。直接[在雲端啟動](https://claude.dev/blog/claude-code-in-the-cloud/)（在 Desktop App 開新 session 時於 **Cloud** 選擇環境），接著就能放心闔上筆電，隨時透過 `claude.ai` 或手機追蹤進度。若本機已經跑到一半，點選工作階段標題旁的 `⋯` 選單，選擇 **Continue in cloud** 即可無縫接力。

![把長任務搬上雲端：支援多工作階段平行運作、Projects 統一編排、Remote Control 手機監控與終端機 --cloud/--teleport](./assets/media/fig-how-to-hand-claude-code-bigger-work-09-cloud.webp)

*圖：依任務情境切換 Cloud 雲端、Projects 統籌與 Remote Control（`/rc`），徹底擺脫本機掛機與筆電發熱的限制。*

你可以同時平行跑多個雲端工作階段，因為每個 session 都擁有獨立的 repo 副本。如果你不想一次管八個分頁、只想跟一個 Claude 對話，就開一個 [Project](https://code.claude.com/docs/en/claude-projects)——只要說清目標，讓它自己去啟動、管理與回報底下所有工作階段（Projects 目前仍在 beta 陸續推播中）。我們團隊裡現在很多人超過 **90%** 的工作都是這樣完成的。

```plaintext
Fix the flaky test in auth.spec.ts
```

> **實用提醒**：GitHub 只需連接一次，之後只要先把分支 push 上去，雲端就能拉到最新程式碼。從 Desktop App 轉移到雲端時，Claude 會收到先前的對話摘要，對話框也會提示是否會一併傳輸檔案。
>
> 若任務必須跑在本機但你不想守在電腦前，可在工作階段輸入 `/rc` 啟用 **Remote Control** 用手機監控（Desktop App 與終端機皆支援；筆電需保持開機、登入 Claude 帳號而非 API key，Team／Enterprise 需由 Owner 啟用）。
>
> **終端機指令對照**：
> - 啟動雲端任務：`claude --cloud "Fix the flaky test in auth.spec.ts"`
> - 轉移至 Desktop App：`/desktop`
> - 把雲端工作階段拉回終端機：`claude --teleport`（需先 commit 或 stash 本機變更、位於同一 repo，且 Claude 已 push 分支）
>
> 官方文件：[Cloud sessions](https://code.claude.com/docs/en/claude-code-on-the-web)｜[Desktop](https://code.claude.com/docs/en/desktop)｜[Remote Control](https://code.claude.com/docs/en/remote-control)

此外，我最近越來越喜歡用語音而不是打字跟 Claude 溝通——[Claude Duet](https://claude.com/resources/articles/claude-duet-waitlist-lifted) 與 Claude Code 的語音支援都非常順手。我很享受出門散個步、口頭交代幾個想法，回到家時 PR 和影片預覽就已經準備好的感覺！Duet 特別擅長主動推進工作，完成時再通知你，非常值得一試。

---

## 10. 把重複性的日常雜務自動化

有些雜務永遠做不完：測試會壞、文件會過時、dead code 永遠清不完。只要某項雜務你已經叫 Claude 做過兩次，就把它設成**雲端每週排程任務**，讓它在你闔上筆電時默默完成。

![將重複雜務設為雲端排程：固定時間自動巡檢 CI、修復 flaky tests 並開出附驗證證據的 Draft PR](./assets/media/fig-how-to-hand-claude-code-bigger-work-10-scheduled.webp)

*圖：在 Desktop App 側欄 Scheduled 或終端機 `/schedule` 設定雲端例行任務，每週自動消化技術債。*

在 Desktop App 側欄找到 **Scheduled**，點擊 **New task → Cloud**，選好 repo 並設定每週一早上 9 點執行。提示詞範例：

> `Go through our recent CI runs and pick the flakiest test that doesn't have an open pull request yet. Fix its root cause. Then open a draft pull request showing that it failed before, and passes 20 times in a row now. If you can't find one, or can't reproduce it, skip the pull request and tell me what you checked.`
>
> （檢視近期 CI 執行紀錄，挑出最不穩定且尚未有開啟中 PR 的測試，修復它的根本原因，然後開一個 Draft PR，附上修復前失敗、修復後連續通過 20 次的證據。如果找不到或無法重現，就別開 PR，直接告訴我你檢查了哪些項目。）

最適合當第一個自動化的任務，是那種「無聊、容易審查、卻永遠做不完」的維護工作。先從**單一 repo 的單一任務**開始；如果它開出不理想的 PR，你可以手動修正，但**別忘了順手請 Claude 更新排程指令**，否則下週它還是會犯同樣的錯。

> **實用提醒**：你不需要每一張 PR 都合併！Boris Cherny 的每日例行任務在幾週內跨多個應用開出了 **388 個 PR**，最後由真人審查並合併了其中 **180 個**。使用此功能需具備 Claude 訂閱與 GitHub repo，並會計入用量；Claude 在 GitHub 上的操作都會以你的帳號名義執行。預設會掛載你所有的 Connectors，建議移除該任務不需要的項目。目前此功能仍屬 Research Preview；終端機使用者可使用 `/schedule`。
>
> 官方文件：[Scheduled tasks](https://code.claude.com/docs/en/routines)

---

## 11. 讓 Claude 把 Pull Request 推進到「隨時可合併」

改完程式碼之後，最拖時間的往往是最後一哩路：開 PR、等 CI 跑完、修一個小 typo、再等一次測試、回應審查留言……。執行 **`/ship`** 可以一路幫你搞定這整段流程，你只要最後負責按下合併即可。

![用 /ship 與雲端 Auto-fix 護送 PR 到可合併狀態：先跑 git status 檢查未提交檔案，再交由 Claude 自動處理測試與審查意見](./assets/media/fig-how-to-hand-claude-code-bigger-work-11-ship.webp)

*圖：本機用 `/ship`（搭配 `git status` 事前檢查）、雲端則開 PR 後啟用 Auto-fix，自動修復失敗檢查與回應 Review 留言。*

注意：**務必先跑 `git status`**，因為 `/ship` 可能會把所有未提交的變更（包括你忘記刪的暫存檔）一併 commit；此外 `/ship` 只會檢查檔名是否疑似含機密，**不會掃描檔案內容**。（在 Desktop App 中，`git status` 跑在 Terminal 面板，`/ship` 打在對話框。）

```shell
git status
/ship
```

> **實用提醒**：在 Desktop App 中會先跳出確認卡片，在你點選 Allow 之前不會 commit 或 push。請保持工作階段開啟、電腦清醒且停在該分支上。想做輕量審查可用 `/ship low`，中止則用 `/ship stop`。記得**先關閉 GitHub 的 auto-merge**，以免檢查一過就被自動合併——雖然 Claude Code 獨自運作時會封鎖自身的 merge 指令，但並不保證萬無一失，若很在意請務必設定分支保護（branch protection）。
>
> **那雲端環境呢？** 雲端目前還沒有 `/ship`。做法是直接從工作階段建立 PR，接著在 Changes 卡片標題旁的 `⋯` 選單開啟 **Auto-fix**，Claude 就會在你闔上筆電的情況下，自動回應失敗檢查與審查留言（repo 需安裝 Claude GitHub App）。
>
> **版本與平台需求**：GitHub 需 Claude Code `2.1.333+`（Windows 為 `2.1.339+`）並登入 GitHub CLI；`/ship` 不會在公開 repo 自動 commit，需先自行在分支 commit（並改用終端機執行 `/ship`，Desktop App 不會 push 到公開 repo）。GitLab、Bitbucket 與 Azure DevOps 需 `2.1.348+`；若使用 API key 或第三方雲端供應商，僅提供審查與有限度的監控。
>
> 官方文件：[`/ship`](https://code.claude.com/docs/en/ship-command)｜[Auto-fix](https://code.claude.com/docs/en/claude-code-on-the-web#auto-fix-pull-requests)

---

## 12. 動眼審 Code 前，先決定你要審什麼

長時間運作的任務產出的變更量，可能遠超過你能逐行細讀的時間。因此，在開始讀程式碼之前，**先請 Claude 盤點：哪些改動最難回滾、它驗證了什麼、沒驗證什麼，以及它擅自做了哪些決定**。

![先決定要審什麼再讀 Diff：聚焦高風險與難以回滾的變更，搭配行內留言與 /btw 側邊對話加速審查](./assets/media/fig-how-to-hand-claude-code-bigger-work-12-review.webp)

*圖：在看 diff 前先要一份風險與驗證盤點報告，將人工審查精力集中在認證、計費、刪除資料與 migration 等高成本回滾區域。*

可複製提示詞：

> `Before I read the code: which of these changes would be hardest to undo if it's wrong? For each change, show me what you ran to check it. Then list what you didn't check, and any decision you made that I should know about.`
>
> （在我開始讀程式碼之前：這些變更中哪一項一旦出錯最難復原？針對每項變更，列出你實際跑了什麼來驗證它。接著列出你「沒有」檢查的項目，以及任何我應該知道、由你做出的決策。）

拿第 3 招的 CSV 匯出範例來說，Claude 回報它只用一組測試資料比對了新舊版本，並順帶指出舊程式碼裡一個奇怪的既有行為：「若兩個測站同名，系統會把它們同一分鐘的資料合併成同一列」——因為提示詞要求「輸出與目前完全一致」，它便刻意保留了這項行為。這兩點都是在合併前極有價值的警訊；但也別忘了，這仍是 Claude 的自述，**最好自己親手重跑其中一項關鍵檢查**。

接下來，點擊 Changes 卡片中的行數變更（例如 `+12 -1`），就能在對話旁展開 diff 檢視器；滑鼠移到某一行按 `+` 即可留下審查意見，送出後 Claude 會直接著手修改。與其逐行讀完 Claude 寫的每一行程式，不如把火力集中在**出錯時難以回滾或代價高昂的區塊**（如身分驗證、計費、資料刪除、資料庫 migration）；其餘部分則交給第 1、5、6 招的自動化驗證把關。

順帶一提，若想在任務**仍在進行中**就順便發問，可按 `Cmd+;`（Windows 為 `Ctrl+;`）或輸入 **`/btw`** 開啟側邊對話——它看得到目前工作階段的上下文，但回答不會干擾主對話脈絡。

> **實用提醒**：在雲端工作階段中，diff 檢視器可能漏掉尚未 push 的變更，記得請 Claude 先 commit 並 push。在終端機中，可用 `/diff` 在側邊欄檢視變更（需位於 git repo、開啟全螢幕模式 `/tui fullscreen`，且終端機寬度至少 110 欄）。
>
> 官方文件：[Review changes in the desktop app](https://code.claude.com/docs/en/desktop#review-changes-with-diff-view)｜[`/diff`](https://code.claude.com/docs/en/interactive-mode#review-changes-with-/diff)

---

## 結語

每當你完成一項大型任務，回頭想想：**剛剛還有哪個環節需要你親自介入？** 也許是你得手動貼一份 log，或是做了一個其實早就該寫進文件裡的決策。補齊那一個缺口，然後朝更大的目標前進。

手邊留一份「目前還做不到」的清單，等下一個新模型發佈時再拿出來試一次。別因為覺得 Claude 會失敗，就先自我設限把任務切小——**把完整目標交給它，一起摸索能力的邊界吧！**
