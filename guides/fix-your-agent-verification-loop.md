# 該修好你的 Coding Agent 驗證迴圈了（＋ Addy Osmani 延伸補充）

驗證（Verification）是目前 AI 輔助開發中造成 Code Review 瓶頸的最大原因。Warp 的 DevEx 工程負責人 **Ben Holmes（`@BHolmesDev`）** 以團隊實戰經驗出發，拆解如何從 **Lean（精簡測試）**、**Fast（加速工具鏈）** 到 **Robust（QA Agent、屬性測試、模型檢查與數學驗證）** 全面重建 Agent 驗證迴圈；而 **Addy Osmani（`@addyosmani`）** 亦於轉發推薦時補上一條關鍵心法：**每當有 Bug 漏網，就讓驗證迴圈本身跟著升級，形成會複利成長的防護網**。

- 原文作者：Ben Holmes（`@BHolmesDev`，Warp DevEx Engineering Lead）
- 延伸補充：Addy Osmani（`@addyosmani`）
- 發布日期：原文 `2026-12-29`｜Addy Osmani 補充 `2026-12-31`
- Warp 官方全文：[warp.dev/blog/fix-your-agent-verification-loop](https://www.warp.dev/blog/fix-your-agent-verification-loop)
- X 原文貼文：[x.com/bholmesdev/status/2138010573598032078](https://x.com/bholmesdev/status/2138010573598032078)
- Addy Osmani 補充貼文：[x.com/addyosmani/status/2138534760326774900](https://x.com/addyosmani/status/2138534760326774900)
- 延伸影音教學：[Formal Verification Tutorial on YouTube](https://www.youtube.com/watch?v=V549brOY5ow)（涵蓋 `fast-check`、`TLA+` 與 `Bend`）

---

## TL;DR：重建 Agent 驗證迴圈的實戰清單

當寫程式本身已經高度自動化，真正卡住團隊的是 **審查與合併時的信任危機**——你看到的 PR 只寫著「跑了 141 個測試全部通過」，卻不知道測試到底有沒有測在刀口上、Agent 有沒有真的打開畫面操作過、還有哪些邊界狀態沒被覆蓋。

1. **Lean（修剪測試花園的雜草）**：Agent 會模仿專案裡既有的測試習慣。透過 Matt Pocock 的 [`/tdd` skill](https://www.aihero.dev/skills-tdd) 揪出壞模式，刪掉與實作細節強耦合的脆弱測試，關鍵漏斗（如定價頁、註冊流程）改用真實 E2E 工具（如 [Playwright](https://playwright.dev/)）。
2. **Fast（加速 Linter 與 Test Runner）**：Agent 幾乎每一輪對話都會重跑測試與 lint。將舊工具升級（`Jest → Vitest`、`ESLint → Oxlint / Biome`、`TypeScript v5 → v7`）、開啟快取（`eslint --cache`），並讓 Agent 針對 CI 平行化與分片做最佳化。
3. **Robust（導入 QA Agent、屬性測試與形式驗證）**：超越傳統「單元 → 整合 → E2E」金字塔，加上 Computer-Use QA Agent（Pre-merge 沙盒錄影＋Post-merge Staging 自動 Revert）、屬性測試（`fast-check`、Go fuzzing）與狀態機模型檢查（`TLA+`、`TLA-ts`）。
4. **Compounding（Addy Osmani 補充心法）**：每次 Review 抓到漏網 Bug，不只叫 Agent 修掉，更要追問「**為什麼你自己的測試沒抓到？**」，並把教訓轉成新的屬性測試、lint 規則或 `verify` skill 步驟，且**持續讓人類審查驗證層本身**。

---

## 1. Make it Lean：把測試修剪回真正關鍵的行為

Agent 非常喜歡寫測試——更精確地說，**它們會忠實複製你專案裡已經存在的測試寫法**。如果程式碼庫原本示範的是好習慣，每個 PR 都會有高品質測試；反之，如果放任壞測試蔓延，你很快就會得到一堆冗長、跑得慢又測不到重點的噪音測試。

Warp 團隊在行銷網站（許多改動由非工程師透過 Agent 提交）做了一次盤點，發現上百個幾乎沒有價值的測試檔案，讓每一輪對話白白多等 2～3 分鐘，甚至慢到設計師乾脆放棄用 Agent 嘗試新點子。

### 最常見的三類「雜草測試」

| 失敗模式 | 典型症狀 | Warp 團隊的處理方式 |
| --- | --- | --- |
| **與內部實作高度耦合** | 深入檢查元件內部實作，例如用 CSS regex 與 HTML 字串拼接做[快照測試](https://jestjs.io/docs/snapshot-testing)，只要改文案或版面就炸掉。 | **直接全數刪除**，改為只驗證對外可見行為。 |
| **失真的自造 Mock 環境** | 專案未預裝 E2E 工具時，Agent 為了「硬湊」整合測試，會發明一堆全域 stub 模擬真實網頁與第三方服務（如 ChiliPiper）。 | 導入真實的 **[Playwright](https://playwright.dev/)**，寫出更短、更準確的端對端斷言。 |
| **測了低價值的非關鍵區域** | 對內部工具（如 Brand Playground）套用與正式商務頁面同等級的測試嚴格度，維護與等待成本不成比例。 | 明確界定測試邊界，只對關鍵流程投入嚴格覆蓋。 |

### 實測成效

透過 Matt Pocock 的 [`/tdd` skill](https://www.aihero.dev/skills-tdd) 盤點並修剪後，Warp 行銷網站的測試數量從 **340 個精簡到 122 個**，CI 執行時間從 **102 秒驟降至 17.5 秒（快了將近 6 倍）**。Lauren Tan（`@poteto`）把這種定期清理壞模式的習慣稱為「**園藝與拔草（gardening / pulling weeds）**」——在壞範例被 Agent 大規模複製前，先把它連根拔起。

---

## 2. Make it Fast：幫靜態檢查與測試工具鏈提速

把測試修剪到精華之後，下一步是壓低工具本身的執行延遲。根據 2026 State of JS 調查，仍有 **82%** 開發者使用 ESLint、**78%** 使用 Jest。在 Warp 的舊設定下，跑一次 `pnpm lint`（TypeScript + ESLint + Prettier）在行銷站要 40～50 秒，在 Warp Factories 全端專案更高達 100 秒。

### Web 專案立即可用的加速清單

1. **立刻開啟 ESLint 快取（`eslint --cache`）**：成本最低、回報最快的一招。開啟快取後，Warp 各個 repo 的重複執行時間從 **1 分多鐘縮短到 2 秒以內**。
2. **將 CI 測試 Runner 平行化與分片（Parallelize & Shard）**：在 GitHub Actions 等雲端 Runner 上，單元測試與原生端對端測試的 CPU／記憶體平衡點不同。可以直接請 Agent 以「最短 CI 時間」為目標反覆實驗（hillclimb），產出比較報表後拍板基準設定。
3. **把基礎規則卸載給 Rust-based Linter（[Oxlint](https://oxc.rs/docs/guide/usage/linter) / [Biome](https://biomejs.dev/)）**：ESLint 以 JavaScript 執行是最大瓶頸，Oxlint（已過 1.0）與 Biome 速度可快上數個數量級；由於兩者目前尚未 100% 覆蓋所有 ESLint 外掛（如 React Compiler、Tailwind CSS、內部客製外掛），Warp 採用 **Oxlint 跑多數規則＋ESLint 補剩餘規則**的混合架構。

### 實測成效

在 Warp 最大的程式碼庫中，混合架構讓冷快取 lint 時間從 **1 分 14 秒降到 50 秒（減少 33%）**——其中約 30 秒仍來自 ESLint 的 React Compiler 規則（隨著 React Compiler 近期移植至 Rust，未來還有大幅下降空間）；加上 `eslint --cache` 後續只需 **2 秒**。搭配精簡後的測試，原本 **15～20 分鐘**的 Agent 迭代週期直接壓縮到短短幾分鐘。

---

## 3. Make it Robust：超越傳統測試金字塔的防線

當測試又快又精簡後，真正決定你敢不敢按下 Merge 的問題浮現了：

> *「PR 上寫著 `Testing: Ran 141 tests, 100% passing.`——這些測試真的窮舉了所有可能情境嗎？前端畫面符合設計預期嗎？萬一出了問題，有人抓得住嗎？」*

Ben Holmes 提出三層超越「單元 → 整合 → E2E」的進階驗證武器：

### 3.1 Computer-Use QA Agent（合併前沙盒＋合併後自動回滾）

給 Agent 一個可預測的雲端或本機沙盒、專屬測試資料庫、權限隔離的測試帳號，以及瀏覽器與 Computer-Use 工具，讓它像真人 QA 一樣點擊操作並錄影存證。考量為每個 PR 分支都開一套完整 Staging 成本過高，Warp 採用 **Pre-merge / Post-merge 混合策略**：

- **Pre-merge（合併前）**：在類似本機開發的 **Mock 環境**執行（登入與外部服務如 Slack、Linear、Agent API 皆 mock），自動把操作截圖與錄影附在 PR 上，驗證前端視覺與核心業務邏輯。
- **Post-merge（合併後）**：PR 合併進 Staging 後，觸發 **Live QA Agent** 帶著隔離帳號與 Stripe 測試額度走完真實端對端流程；一旦抓到致命錯誤，**自動開啟乾淨的 Revert PR**，把問題擋在正式上線之前。

Warp 以開源的 [Factory Blueprint](https://github.com/warpdotdev/open-factory-spec) 規格將這套流程編排成多階段工作流（`merge-gate` → `post-merge-live-qa` → 驗證通過推進 `prod-feature-flag-wakeup`，失敗則自動導回修復或回滾）：

![Warp Factory Blueprint 流程圖，展示 PR 通過 merge-gate 後進入 post-merge-live-qa 階段，在隔離環境驗證 staging 變更，確認失敗時自動觸發 revert](./assets/media/fig-fix-your-agent-verification-loop-01-blueprint.png)

*圖：Warp 團隊實際運作的 Factory Blueprint，`post-merge-live-qa` 會在 Staging 發布後自動驗證，發現異常即路由至自動回滾（來源：[Warp Blog](https://www.warp.dev/blog/fix-your-agent-verification-loop)）。*

### 3.2 Property-Based Testing（屬性測試）：填補 90% → 99% 的盲區

手寫單元測試與 E2E 測試就像靠人力列舉「壞狀態（bad states）」，頂多覆蓋 80%～90%。要再往上推，不需要窮舉案例，而是**改寫「無論輸入為何都必須成立的規則（Properties）」**，交給取樣工具（JS/TS 的 [`fast-check`](https://fast-check.dev/)、Golang 內建 [Go fuzzing](https://go.dev/doc/security/fuzz/)）自動生成數千筆極端輸入嘗試推翻它，並自動縮減（shrink）成最小反例。

例如在 Ben 自己開發的 Markdown 編輯器 [Hubble.md](https://github.com/bholmesdev/hubble.md) 中，定義了一條規則：**「任何 Markdown 經過 `Markdown → HTML → Markdown` 往返序列化都不應遺失資料」**，並以 `fast-check` 抽樣 5,000 份含特殊符號與格式字元的文本：

```typescript
import fc from "fast-check";
import { describe, it } from "vitest";

const literal = fc.string({
  unit: fc.constantFrom("a", "b", " ", "é", "📝", "*", "_", "~", "`", "[", "]", "(", ")", "#", "!"),
  minLength: 1,
  maxLength: 40,
});

describe("Markdown serialization properties", () => {
  it("preserves literal punctuation as text across a round trip", () => {
    fc.assert(
      fc.property(
        literal.map((v) => v.trim()).filter(Boolean),
        (value) => {
          expectInlineRoundTrip([text(value)]);
        },
      ),
      { numRuns: 5_000 },
    );
  });
});
```

這段簡短測試一跑，立刻抓出 **8 個真實邊界 Bug**，包含一個看似無害卻極容易漏掉的案例：**段落開頭存成單一 `#` 字元**。

### 3.3 Model Checking（模型檢查：TLA+ / TLA-ts）：專抓並發與 Race Condition

對任務關鍵系統（如 AWS S3 或多裝置雲端同步引擎），就算通過 10,000 次隨機抽樣，事故仍可能藏在第 10,001 次交錯時序裡。**TLA+**（搭配 TLC 檢查器）將系統建模為「**狀態機（States + Actions）**」與「**不變量（Invariants）**」，以圖搜尋方式把相同狀態去重，在設定邊界內（遵循 AWS 實務的「小範圍假說 Small Scope Hypothesis」，通常 2～3 個客戶端即可暴露絕大多數並發 Bug）窮舉每一條執行路徑。

在 Ben 為 Hubble.md 打造的雲端同步服務中，定義了 `Edit(client)`、`SyncRead(client)`、`SyncWrite(client)` 三種動作與一條核心不變量：**「同步筆記時，絕不可在未產生衝突檔的情況下默默覆蓋另一台裝置的未讀編輯」**。TLC 一口氣探索了 **46,826 個狀態**，成功揪出「本機存檔無聲覆蓋遠端變更」的競態條件——若靠人工寫單元測試，幾乎不可能覆蓋這 4.6 萬種交錯路徑。

> **採用 TLA+ 前需留意的兩項限制**：
> 1. **規格檔與實作可能漂移**：`.tla` 檔獨立於應用程式之外，需要同步維護（新專案如 [TLA-ts](https://www.tla-ts.com/) 正嘗試將 TypeScript 直接轉譯為 TLA+ 來縮小落差）。
> 2. **只保護你寫出的規則**：與屬性測試一樣，前提是人類先定義對的不變量。

### 3.4 前沿趨勢：數學驗證的程式語言（Bend、Rattle、Blood）

如果把驗證推到極致——讓錯誤在數學上不可能發生——目前已有新一代語言把定理證明器（類似 Lean）直接帶入一般應用開發：

- **[Bend](https://bend-lang.com/)**：可在 `.bend` 檔寫實作並編譯為 JavaScript，同時透過 `law` 區塊以數學證明驗證「對所有可能輸入皆成立」。例如驗證 Markdown 檔案搬移時反向連結永遠正確更新：

```text
import Base
import ./paths.bend as Paths

law source_move:
  for +oldSource: Paths.Path
  for +oldLink: Paths.Link
  for +newSource: Paths.Path
  {Paths.resolve(newSource, Paths.rebase(newSource, Paths.resolve(oldSource, oldLink))) == Paths.resolve(oldSource, oldLink) : Paths.Path}
```

- **[Rattle](https://github.com/anthropics/rattle)**（Anthropic）：定位在比 Rust 更進一步的效能，並結合專屬證明輔助工具 **AnTT** 驗證程式正確性。
- **[Blood](https://blood-lang.org/)**（OpenCode 團隊）：同樣主打以形式化保證提升可靠度與效能。

Ben 認為現在直接遷移到這些新語言還太早，但隨著 Agent 撰寫證明的能力成熟，未來很可能走向「**人類只定義 `laws`，實作與數學證明全部交給機器**」的新分工。

---

## 4. Addy Osmani 的關鍵補充：讓驗證迴圈隨每一次漏網 Bug 複利進化

在轉發推薦 Ben Holmes 這篇文章時，**Addy Osmani（`@addyosmani`）** 補上了一條極具實戰價值的「**閉環進化心法**」（原文發布於 [2026-12-31](https://x.com/addyosmani/status/2138534760326774900)）：

> **Addy Osmani 原文摘錄**：
> *"This is a good post on helping agents verify their work.*
>
> *Another tip is your verification loop should improve whenever a bug slips through.*
>
> *If you run into a bug while reviewing, ask the agent to fix it and then ask why the bug wasn't detected by the agent's own tests. Perhaps it never ran the app or maybe the bug was in the agent's test case as well as in the code. Convert this insight into a property test, lint rule or add an explicit step to the agent's verify skill, so that the next time it encounters a similar issue, it can prevent it.*
>
> *Keep humans reviewing the verification layers too. Don't assume they are perfect.*
>
> *One piece of advice that hasn't expired since a year ago is to find a way for your agent to check its work. I think this is because this is a compounding piece of advice - each validation mechanism you add helps future agents."*

### Addy 補充的四大實務要點

1. **每次漏網 Bug 都是升級驗證迴圈的觸發點**：不要只讓 Agent 把 Bug 修完就結案——修完後立刻追問：「**為什麼你原本的測試沒有抓到這個 Bug？**」
2. **揪出測試層的根本盲點**：漏抓往往不是運氣差，而是結構性缺口——例如 **Agent 根本沒實際啟動應用程式操作**，或者 **Agent 在寫程式碼與測試案例時犯了同一個錯誤假設**（shared misunderstanding）。
3. **把事後洞見固化成永久防線**：將這次檢討的結論立刻轉化為三種具體資產之一：
   - 一條新的 **Property Test（屬性測試）**；
   - 一條自動把關的 **Lint 規則**；
   - 或是寫進 Agent 的 **`verify` skill** 成為必跑檢查步驟，讓下次遇到同類問題時能自動攔截。
4. **人類也要持續審查「驗證層本身」**：別把測試、linter 或 QA Agent 當作絕對完美——**驗證層同樣需要人類定期 Review 與校正**。

> **為什麼「讓 Agent 自行驗證成果」是一年來唯一還沒過時的建議？**
> Addy 指出，這是因為驗證機制具備**複利效應（compounding）**：你今天補上的每一層驗證防線，都會持續強化未來每一位 Agent 的產出品質。
> （延伸閱讀：Addy 稍早發表的《[Claude Code 團隊如何看待驗證](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)》，詳述 Claude Code 團隊如何以 `verify` skill、E2E 與差異測試維持 ~90% AI 寫碼的品質。）

---

## 5. 建議落地路線（從最低門檻開始）

不需要一次把整套形式驗證搬進專案，兩位作者的建議可以整合成一條漸進式升級路徑：

1. **Day 1（馬上見效）**：用 `/tdd` 審視現有測試，刪掉與實作強耦合的脆弱單元測試；打開 `eslint --cache` 或升級 Oxlint／Vitest，先把每輪迭代壓回秒級。
2. **Week 1（建立複利習慣）**：把 Addy 的「**漏網 Bug 追問法**」變成 Review 固定動作——每抓到一個漏網 Bug，就問 Agent 為何測試沒抓到，並補一條屬性測試（`fast-check`）、lint 規則或 `verify` skill 步驟。
3. **Month 1（深化防線）**：為核心使用者流程導入瀏覽器／Computer-Use **QA Agent**（合併前附截圖錄影、合併後 Staging 驗證）；對高風險狀態同步或金流／權限邏輯，再導入 **TLA+ / TLA-ts** 模型檢查。
