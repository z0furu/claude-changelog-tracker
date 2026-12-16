# Claude Code mods 入門

從空資料夾開始打造你的第一個 Claude Code mod，再看看這套 API 還能做些什麼。

- 作者：Addy Osmani（Member of Technical Staff）
- 發布日期：2026-10-01
- 網址：<https://claude.dev/blog/getting-started-with-claude-code-mods/>

---

mod 是一個小型的 JavaScript 或 TypeScript 檔案，在你的 [Claude Code](https://claude.com/product/claude-code) session 內執行。它可以觀察正在發生的事、改變 Claude Code 的行為，或是繪製自己的 UI，在終端機或桌面應用程式中都適用。想試試看，不必先學會 API。執行 `claude`，然後描述你想要的 mod。當它詢問是否允許熱重載（hot reload）時選擇允許，mod 就會在該回合結束時出現。

Claude Code 原本就讓你能大幅調整它的行為：設定、權限規則、斜線指令、skills 和狀態列。mod 則更進一步：它們可以改寫或取代 Claude Code 所做的事，並繪製自訂 UI。在底層，mod 就是包在 plugin 裡的 hook，而每個 mod 都能即時看到 session 中發生的每一個事件。

因此，mod 讓你能把 Claude Code 調整成符合自己工作方式的樣子。你可以加上一個隨時都會查看的資訊顯示、在那些讓你緊張的指令前面設一道防護，或是依照你喜歡的閱讀方式打造一個檢視變更的畫面。

本指南會從空資料夾開始打造一個 mod：**Token Weather**，也就是繪製在提示輸入區上方的 context window 即時預報，大約 80 行程式碼。接著會導覽兩個較大的 mod：**Blast Radius** 與 **Replay Theater**，展示這套 API 還能做到什麼。三者的完整程式碼都放在 [anthropics/claude-code-playground](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods)。

[影片（終端機）：Token Weather、Blast Radius 與 Replay Theater 在終端機 session 中依序登場](https://claude.dev/media/a4e8983c1c68c9549dbf74a7478c8e2b7932e65d881a978d51a5191e2c7ce5ac.mp4) — 深色終端機中的三段示範，中間以標題卡分隔：Token Weather 的橫帶從 18% 的 Clear 一路升到 81% 的 Storm；Blast Radius 攔下 rm -rf build，並列出它會刪除的 9 個檔案；Replay Theater 則逐步播放將 greet 重新命名為 welcome 的過程。

[影片（桌面版）：Token Weather、Blast Radius 與 Replay Theater 在桌面版 Claude Code 中依序登場](https://claude.dev/media/22d3a880ab0b467434221682c05a569487d8d5c5adb91de208ef24242d36662d.mp4) — 在 Claude 桌面應用程式淺色的 Code 分頁中呈現同樣的三段示範，中間以標題卡分隔：Token Weather 的橫帶從 10% 的 Clear 升到 77% 的 Storm；Blast Radius 卡片列出 rm -rf build 會刪除的 9 個檔案；Replay Theater 則逐步播放將 greet 重新命名為 welcome 的過程。

[影片：隨著 context window 逐漸填滿，Token Weather 橫帶的變化：18% 為 Clear、67% 為 Showers、81% 為 Storm](https://claude.dev/media/1ee841af92c8762c69891048acf16f04442067349d5ae9715970324039765ca0.mp4) — 單行的終端機橫帶循環顯示三種預報：黃色太陽代表 Clear、藍色雨傘代表 Showers、粉紅色閃電代表 Storm，每種都附上以 200k 為上限的 token 數，以及近期回合的小型長條圖。

**Claude Code 2.1.287 或更新版本。** mod 預設啟用，所以不需要另外開啟任何東西。Claude Code 每次載入 mod 時，都會把對應你這個組建版本的型別宣告寫入該 mod 的 `.claude-plugin/types/` 資料夾；對你的版本來說，這些宣告就是最權威的依據。

## mod 的運作方式

mod 是一個 Claude Code plugin，其行為寫在 JavaScript 或 TypeScript 模組中：

- 資料夾就是一般的 plugin，包含一份 `.claude-plugin/plugin.json` manifest。
- `hooks/hooks.json` 在 `modules` 底下指定一個模組。
- 該模組匯出 `register(on, options)`。在其中，`on(event, matcher?, hook)` 用來加入 hook。

每個 hook 的形式都相同：

```javascript
on("tool.call", { tool: "Bash" }, async ($, e, next) => {
  // $    the mods API: ui, session, state, store, fs, process, clock, http, tool, command, model, ...
  // e    this event's input, as plain data
  // next passes e to the other plugins and then to Claude Code's own behavior
  return next(e);
});
```

hook 會像 middleware 一樣串成一條鏈。先執行你的 hook，`next(e)` 再把事件交給下一個 plugin，到了最底層，Claude Code 就會做它原本會做的事。hook 可以做以下三件事之一：

![事件會先經過你的 hook，再經過其他 plugin，最後到達 Claude Code。每一層都呼叫 next(e) 把事件往下傳，結果再一路傳回來。負責回應的 hook 則直接回傳，不呼叫 next。](./assets/media/fig-getting-started-with-claude-code-mods-01-mods-hook-chain.svg)

*圖：事件會先經過你的 hook，再經過其他 plugin，最後到達 Claude Code。每一層都呼叫 next(e) 把事件往下傳，結果再一路傳回來。負責回應的 hook 則直接回傳，不呼叫 next。*

| 動作 | 做法 | 範例 |
| --- | --- | --- |
| **觀察（Observe）** | `const r = await next(e); /* look */ return r` | 記錄每一次檔案編輯。在每回合結束後取一次讀數。 |
| **改寫（Rewrite）** | `return next({ ...e, command: safer })` | 改變鏈上後續各層所看到的內容。 |
| **回應（Answer）** | `return { deny: "…" }`，不呼叫 `next` | 拒絕工具呼叫。自行提供指令或工具的回應。 |

事件涵蓋工具呼叫、送出的提示、回合的開始與完成、session 的開始與結束、斜線指令，以及 `ui.render`：介面上每個部分在繪製時都會觸發。模組在自己的沙箱中執行，沒有 DOM，也沒有 Node，因此與外界的一切互動都要透過 `$`。

**這和 settings hook 有何不同。** [settings hook](https://claude.com/resources/articles/how-to-configure-hooks) 會針對每個事件執行一個 shell 指令，並透過 stdin 和 stdout 傳遞 JSON。mod 則只載入一次，並持續留在 session 中。它可以保存狀態、繪製會隨事件更新的 UI，也能反過來呼叫 Claude Code：開啟窗格、執行程序、註冊斜線指令，或註冊可供模型呼叫的工具。

**Claude Code 自己也在用。** Claude Code 本身的部分功能就是以 mod 打造的，包括 AGENTS.md 支援，以及對話旁的 `/diff` 窗格。它們的原始碼連同測試都放在公開的 [anthropics/claude-code](https://github.com/anthropics/claude-code) repository 的 `mods/` 底下，你可以讀讀看團隊是怎麼打造它們的。

## 打造你的第一個 mod：Token Weather

Token Weather 會在每回合結束後讀取 context window 的使用程度，並在提示輸入區上方繪製一行資訊：天氣圖示、百分比、已使用的 token 數與 window 上限、近期回合的小圖表，以及上一回合增加了多少。

| 已使用 | 預報 |
| --- | --- |
| 低於 25% | ☀ Clear（晴朗） |
| 25–49% | ☁ Cloudy（多雲） |
| 50–74% | ☂ Showers（陣雨） |
| 75–89% | ☇ Storm（暴風雨） |
| 90% 以上 | ☯ Compact soon（即將壓縮） |

以下是它在真實 session 中的樣子。每回合都會讀取更多檔案，橫帶也從 ☀ Clear 變成 ☂ Showers，再變成 ☇ Storm：

[影片（終端機）：Token Weather 在完整終端機 session 中歷經三個回合：200k window 的 18%、67%，再到 81%](https://claude.dev/media/eccd73c962a5b22578cf5bfd4fa214f6ecd9e602a1cb8df519db737b99932f05.mp4) — 深色終端機視窗中，每回合都要求 Claude 讀取更多 Python 檔案，提示輸入區上方的橫帶則從黃色的 Clear 變成藍色的 Showers，再變成粉紅色的 Storm。

[影片（桌面版）：Token Weather 在桌面版 Claude Code 中歷經三個回合：200k window 的 10%、54%，再到 77%](https://claude.dev/media/96e98ae4d0f6fe3369dbd264e7764764e7b288eeab5b5c246b2acf8c414c235a.mp4) — Claude 桌面應用程式淺色的 Code 分頁中，每回合都要求 Claude 讀取某個氣象站服務的更多內容，先是日誌與讀數，再來是測試；提示輸入框上方的橫帶則從黃色的 Clear 變成藍色的 Showers，再變成粉紅色的 Storm。

### 捷徑：讓 Claude 幫你打造

你可以跳過那六個步驟。Claude Code 知道怎麼寫 mod，所以你只要描述想要的 mod，剩下的交給它就好。用 `claude` 啟動一個 session，然後貼上以下提示：

```text
Make me a Claude Code mod called token-weather: a live forecast of my context window, shown in the band above the prompt.

What it should show, on one line:
- A weather icon and word for how full the context window is: under 25% ☀ Clear (yellow), 25–49% ☁ Cloudy (cyan), 50–74% ☂ Showers (blue), 75–89% ☇ Storm (magenta), 90% and up ☯ Compact soon (red).
- The percentage used, then the tokens used out of the window, like "134.4k / 200k".
- A small chart of the last 12 turns, drawn with ▁▂▃▄▅▆▇█.
- How much the last turn added, like "▲ +98.3k last turn".

It should update after every turn.
```

Claude 會詢問一次，是否要為這個 session 開啟熱重載。選擇允許後，橫帶就會在 Claude 的回合結束時出現在提示輸入區上方。從這時起，每次變更都會就地重新載入，所以你可以繼續要求微調（「讓 Storm 從 70% 開始」、「在最後加上美元費用」），並看著橫帶隨之改變。這個 mod 只會在目前的 session 中載入，其資料夾之後也會被清除，所以如果想保留它，請把資料夾複製出來，再像其他 plugin 一樣安裝（[步驟 6](https://claude.dev/blog/getting-started-with-claude-code-mods/#step-6-share-it)）。

請注意，這段提示只描述了你想看到什麼。寫提示並不需要懂 API。Claude Code 內建的 mod 撰寫指南涵蓋了「怎麼做」的部分：狀態該存在哪裡才能在重新載入後保留、如何用 `claude plugin validate` 檢查 plugin，以及該 hook 哪些事件。改掉「What it should show」底下那幾行，它就是你的 mod，而不是我們的了。

如果你想先看看它是怎麼組成的，或是想檢查 Claude 寫了什麼，就繼續往下讀。

### 步驟 1：建立資料夾

先確認你的 Claude Code 版本夠新：

```shell
claude --version   # 2.1.287 or later
```

建立以下結構：

```text
token-weather/
├── .claude-plugin/
│   ├── plugin.json
│   └── types/            (written by Claude Code when it loads the mod)
├── hooks/
│   ├── hooks.json
│   └── token-weather.mjs
├── types/
│   └── index.d.ts        (added in step 3)
└── tests/
    └── token-weather.test.ts   (added in step 5)
```

`.claude-plugin/plugin.json` 是標準的 plugin manifest：

```json
{
  "name": "token-weather",
  "version": "0.1.0",
  "description": "A live forecast of the context window, drawn above the prompt.",
  "author": { "name": "You" }
}
```

`hooks/hooks.json` 指向模組。一個 mod 只會有一個模組：

```json
{
  "modules": ["./token-weather.mjs"]
}
```

### 步驟 2：畫點東西

提示輸入區正上方的橫帶是一個名為 `AbovePrompt` 的元件。Claude Code 本身不會在那裡繪製任何東西，所以很適合作為第一個目標。hook 它的 `ui.render` 事件，並回傳一棵元素樹：

```javascript
// hooks/token-weather.mjs
export function register(on) {
  on("ui.render", { component: "AbovePrompt" }, ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e);
    return Box({
      paddingX: 1,
      children: [Text({ color: "yellow", bold: true, children: "☀  Clear skies" })],
    });
  });
}
```

這些元素並不是全域變數。`$.ui.resolve(e)` 會回傳適用於目前繪製介面（surface）的建構函式，因為 Claude Code 所繪製的每種介面，支援的元素都略有不同。JSX 也可以用，以 `h` 作為 factory。

載入 plugin 並啟動 session：

```shell
claude --plugin-dir ./token-weather
```

「☀ Clear skies」會出現在提示輸入區上方。讓 session 保持開啟。這個資料夾會受到監看，所以每次存檔都會就地重新載入模組，不必重新啟動。寫 mod 之所以有趣，大半要歸功於這種快速的回饋循環。

**提示：** 熟悉基本形式之後，就可以像[捷徑](https://claude.dev/blog/getting-started-with-claude-code-mods/#the-shortcut-let-claude-build-it)那樣，向 Claude 描述下一個 mod。它會把 plugin 寫進一個資料夾，並在同一個 session 中熱重載。

### 步驟 3：讀取真實數字並保存在 `$.state`

`$.session.usage()` 回傳的數字與狀態列相同。`context.tokens` 是產生上一次回應時所依據的輸入量，`context.window` 是模型的 window 大小，而 `context.percent` 是前者除以後者的百分比。這個呼叫是免費的：只有在你要求 `breakdown` 時，它才會送出計算 token 數的請求。

在 session 開始時以及每回合結束後各取一次讀數：

```javascript
on("session.start", async ($, e, next) => {
  const result = await next(e);
  await takeReading($);
  return result;
});

on("turn.complete", async ($, e, next) => {
  const result = await next(e);
  if (!e.agentId) {
    await takeReading($); // main-loop turns only, not subagents
  }
  return result;
});
```

兩個 hook 都先呼叫 `next(e)`，然後才進行觀察。兩者都不會改變實際發生的事。

**讀數該存在哪裡。** 模組層級的 `let readings = []` 看似理所當然的選擇，但熱重載等於全新載入：`register` 會再次執行、`session.start` 會再次觸發，模組變數也會重新開始。請改把歷史紀錄放進 `$.state`。它會在整個 session 期間，把具名的值保存在宿主端，重新載入後依然存在。

```javascript
// Held by the host, so the history survives a hot reload of this file.
const readings = { plugin: "token-weather", key: "readings" };

async function takeReading($) {
  const { context } = await $.session.usage();
  if (!context?.window) return;
  const tokens = context.tokens ?? 0;
  const percent = context.percent ?? Math.round((tokens / context.window) * 100);
  const { value: history = [] } = await $.state.get(readings);
  await $.state.set(readings, [...history, { tokens, window: context.window, percent }].slice(-HISTORY));
}
```

狀態值要在 plugin 的**型別契約（type contract）**中宣告，也就是 manifest 所指向的一個小型 `.d.ts` 檔案。新增 `types/index.d.ts`：

```typescript
export type TokenWeatherReading = { tokens: number; window: number; percent: number };

declare module "claude-code" {
  interface PluginState {
    "token-weather": { readings: TokenWeatherReading[] };
  }
}
```

然後在 `plugin.json` 中加入 `"types": "./types/index.d.ts"`。如果跳過這一步，`claude plugin validate` 會以錯誤攔下你，並指出修正方式：`token-weather.readings is not declared: the manifest's types contract must name it in interface PluginState { … }`。

作為回報，你不費力就能獲得自動重繪。在 render hook 執行期間呼叫 `$.state.get`，會讓該次繪製訂閱這個值，因此之後每次 `$.state.set` 都會重繪橫帶。你完全不需要呼叫 `$.ui.invalidate`。

### 步驟 4：繪製預報

以下是完整的模組：

```javascript
// Token Weather: a live forecast of the context window, above the prompt.

const HISTORY = 12;
const BARS = "▁▂▃▄▅▆▇█";
const FORECAST = [
  { upTo: 25, icon: "☀", word: "Clear", color: "yellow" },
  { upTo: 50, icon: "☁", word: "Cloudy", color: "cyan" },
  { upTo: 75, icon: "☂", word: "Showers", color: "blue" },
  { upTo: 90, icon: "☇", word: "Storm", color: "magenta" },
  { upTo: Infinity, icon: "☯", word: "Compact soon", color: "red" },
];

// Held by the host, so the history survives a hot reload of this file.
const readings = { plugin: "token-weather", key: "readings" };

export function register(on) {
  on("session.start", async ($, e, next) => {
    const result = await next(e);
    await takeReading($);
    return result;
  });

  on("turn.complete", async ($, e, next) => {
    const result = await next(e);
    if (!e.agentId) {
      await takeReading($); // main-loop turns only, not subagents
    }
    return result;
  });

  on("ui.render", { component: "AbovePrompt" }, async ($, e, next) => {
    const { value: history = [] } = await $.state.get(readings);
    if (e.props.hasSurvey || history.length === 0) {
      return next(e);
    }
    const { Box, Text } = $.ui.resolve(e);
    return band(Box, Text, history, e.props.bodyColumns);
  });
}

async function takeReading($) {
  const { context } = await $.session.usage();
  if (!context?.window) return;
  const tokens = context.tokens ?? 0;
  const percent = context.percent ?? Math.round((tokens / context.window) * 100);
  const { value: history = [] } = await $.state.get(readings);
  await $.state.set(readings, [...history, { tokens, window: context.window, percent }].slice(-HISTORY));
}

function band(Box, Text, history, columns) {
  const now = history[history.length - 1];
  const f = FORECAST.find((b) => now.percent < b.upTo);
  const parts = [
    Text({ color: f.color, bold: true, children: `${f.icon}  ${f.word}` }),
    Text({ children: `  ${now.percent}% of context` }),
    Text({ dimColor: true, children: `  ${short(now.tokens)} / ${short(now.window)}` }),
  ];
  if (columns >= 60) {
    parts.push(Text({ dimColor: true, children: "   last turns " }));
    parts.push(Text({ color: f.color, children: sparkline(history) }));
    if (history.length > 1) {
      parts.push(Text({ dimColor: true, children: trend(history) }));
    }
  }
  return Box({ flexDirection: "row", paddingX: 1, children: parts });
}

function sparkline(history) {
  const top = Math.max(...history.map((r) => r.tokens), 1);
  return history.map((r) => BARS[Math.floor((r.tokens / top) * (BARS.length - 1))]).join("");
}

function trend(history) {
  const delta = history[history.length - 1].tokens - history[history.length - 2].tokens;
  if (delta === 0) return "  steady";
  return delta > 0 ? `  ▲ +${short(delta)} last turn` : `  ▼ ${short(-delta)} last turn`;
}

function short(n) {
  if (n >= 1_000_000) return `${+(n / 1_000_000).toFixed(1)}M`;
  if (n >= 1_000) return `${+(n / 1_000).toFixed(1)}k`;
  return String(n);
}
```

有三個細節值得你照搬到自己的 mod：

- **元件的 props 位於 `e.props`。** `hasSurvey` 表示有問卷要使用這條橫帶，因此 hook 會以 `next(e)` 讓位給它。`bodyColumns` 是橫帶的實際寬度；當對話紀錄旁停駐著窗格時，它會比終端機窄。請依照它來決定元素樹的大小。只有 `e.component`、`e.surface`、`e.requestId` 和 `e.viewport` 位於 `e` 的最上層。
- **沒有東西要畫時就往下傳。** 回傳 `next(e)` 會把橫帶交還給 Claude Code 和其他 mod。
- **使用單一寬度的符號，不要用 emoji。** ☀ ☁ ☂ ☇ ☯ 在每種終端機字型中都能對齊。

存檔後，執行中的 session 就會套用變更。經過幾個讀取大型檔案的回合後，橫帶會從 Clear 變成 Showers 再變成 Storm，就像本節開頭的錄影一樣。

### 步驟 5：驗證與測試

`claude plugin validate` 會以和 Claude Code 相同的方式讀取 manifest 與模組原始碼，並回報該模組 hook 與呼叫了哪些東西：

```text
$ claude plugin validate ./token-weather
  > types ./types/index.d.ts declares state: token-weather.readings
  > ./token-weather.mjs hooks: session.start, turn.complete, ui.render{component=AbovePrompt}
  > ./token-weather.mjs calls: $.session.usage (via takeReading), $.state.get, $.state.set (via takeReading), $.ui.resolve
  > ./token-weather.mjs state writes: token-weather.readings
  > ./token-weather.mjs state reads: token-weather.readings
✔ Validation passed
```

`claude plugin test` 會在真正的 Claude Code runtime 上執行 plugin 的 `*.test.ts` 檔案。測試以 `on` 註冊的 hook，在鏈上會排在 mod *之後*執行，並以 stub 模擬 Claude Code 原本會給的回應，所以你能精確控制 `$.session.usage()` 回傳的內容：

```typescript
// tests/token-weather.test.ts
import { describe, expect, test } from "claude-code/testing";

describe("token-weather", () => {
  test("the band follows the context window", async ($, on) => {
    // Hooks registered here run after the mod and stub what Claude Code would answer.
    let tokens = 36_100;
    on("session.start", ($, e) => ({ cwd: e.cwd }));
    on("session.usage", () => ({
      value: { startedAt: 0, rateLimits: [], context: { tokens, window: 200_000, percent: Math.round(tokens / 2_000) } },
    }));
    on("turn.complete", () => ({ text: "" }));

    await $.session.start({ surface: "terminal", isInteractive: true, cwd: "/work" } as any);
    const ui = await $.ui.mount({
      plugin: "token-weather",
      surface: "terminal",
      component: "AbovePrompt",
      props: { hasSurvey: false, isWorking: false, maxRows: 10, bodyColumns: 120 },
    } as any);
    expect(await ui.find({ type: "Text", text: /Clear/ })).toBeDefined();

    tokens = 134_400;
    await $.turn.complete({ reason: "answer", answer: "ok", durationMs: 1 } as any);
    expect(await ui.find({ type: "Text", text: /Showers/ })).toBeDefined();
    expect(await ui.find({ type: "Text", text: /67% of context/ })).toBeDefined();
    expect(await ui.find({ type: "Text", text: /▲ \+98\.3k last turn/ })).toBeDefined();
    await ui.unmount();
  });
});
```

```text
$ claude plugin test ./token-weather
(pass) token-weather > the band follows the context window
 1 pass
 0 fail
```

這個測試也檢查了步驟 3 提到的重繪行為。橫帶會在 `turn.complete` 之後更新，而 mod 從未主動要求重繪。

### 步驟 6：分享出去

mod 就是 plugin，所以發布方式也一樣。把它放進 marketplace 即可，而 marketplace 可以簡單到只是一個含有 `.claude-plugin/marketplace.json` 的資料夾：

```json
{
  "name": "my-mods",
  "owner": { "name": "You" },
  "plugins": [{ "name": "token-weather", "source": "./token-weather" }]
}
```

```shell
claude plugin marketplace add ./my-mods
claude plugin install token-weather@my-mods --scope user
```

若想拿你的版本和成品對照，請參考 anthropics/claude-code-playground 中[完整的 Token Weather mod](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/token-weather)。

## 分享你的 mod

mod 是 Claude Code plugin，所以分享方式和其他 plugin 完全相同，沒有新東西要學。把 mod 連同 marketplace 檔案放進 GitHub repo，這個 repo 就成了你的 marketplace。任何人都能從中安裝，而你只要照常 push 就能更新。

在 Claude Code 中安裝只需要三個指令：

```text
/plugin marketplace add your-org/my-mods
/plugin install token-weather@my-mods
/reload-plugins
```

重新載入後 mod 就會啟動。如果沒有出現，請重新啟動 Claude Code。

mod 是在你電腦上的 Claude Code 內執行的程式碼，擁有與 Claude Code 相同的存取權限，而且是由發布者撰寫，並非 Anthropic。所以請用安裝套件的態度來安裝 mod：先讀過 repo，而且只安裝你信任的人所發布的內容。在你執行指令之前，不會安裝任何東西。

Claude 目錄接受包含 mod 的 plugin，你可以到 [claude.ai/directory/manage](https://claude.ai/directory/manage) 提交自己的作品，這樣別人不需要你提供連結也找得到它。

## 另外兩個 mod

Token Weather 只會觀察和繪製。接下來的兩個 mod 則會介入事件、開啟窗格並接收輸入。

兩者的完整程式碼都在 anthropics/claude-code-playground：[Blast Radius](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/blast-radius) 與 [Replay Theater](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/replay-theater)，各自附有說明打造過程的 README。

### Blast Radius：在危險指令執行前，先看它會改變什麼

當 Claude 以 `rm -rf`、`git reset --hard`、`git clean`、force push 或資料庫 migration 呼叫 Bash 時，Blast Radius 會先攔住這次呼叫。它會算出該指令將影響哪些東西，並開啟一個帶有 **Proceed** 和 **Cancel** 的窗格。按 `2`，Claude 會收到附上原因的拒絕；按 `1`，指令就會原封不動地執行。

[影片（終端機）：Blast Radius 攔下 rm -rf build，並列出它會刪除的 9 個檔案（1.1 MB）。Cancel 會拒絕執行；第二次嘗試時，Proceed 則讓它執行。](https://claude.dev/media/75748f2aa5232025acdbe254ddea99a0b573152035fd289437d2953b8f6061e7.mp4) — 深色終端機中，Claude 被要求刪除 build 資料夾，一個黃色邊框的 Blast Radius 窗格顯示該指令、列出 build/ 底下將被刪除的檔案，並提供編號的 Proceed 與 Cancel 選項。

[影片（桌面版）：在桌面版中，Blast Radius 攔下 rm -rf build，並列出它會刪除的 9 個檔案（498 KB）。Cancel 會拒絕執行；第二次嘗試時，Proceed 則讓它執行。](https://claude.dev/media/3a6c6f96319a339b88ae1221b1269daab8c9f01c71184630235abed7aa91ef23.mp4) — Claude 桌面應用程式淺色的 Code 分頁中，Claude 被要求清除舊的建置輸出，一張黃色邊框的 Blast Radius 卡片顯示該指令、列出 build/ 底下將被刪除的檔案，並提供編號的 Proceed 與 Cancel 選項。

它使用三個 hook：針對 Bash 的 `tool.call`，以及針對 `Pane` 和 `AbovePrompt` 的 `ui.render`。其核心就是上方表格中的「回應」動作：

```javascript
on("tool.call", { tool: "Bash" }, async ($, e, next) => {
  const risk = classify(String(e.command ?? ""));
  if (risk === null) return next(e);                 // everything else runs as normal

  const report = await measure($, risk, await $.session.cwd());  // git status, git clean -n, du, ...
  held = { command: e.command, risk, report, decision: null };
  const opened = await $.ui.open({ id: "blast-radius", title: "Blast Radius", focus: true });
  if (!opened.isPlaced) held.where = "band";         // too narrow for a pane: draw above the prompt

  while (held.decision === null && !next.signal.aborted) {
    await $.process.run(["sleep", "0.25"]);          // time inside $ calls doesn't count against the hook's time limit
  }
  if (held.decision === "proceed") return next(e);   // let it run
  return { deny: `Blast Radius held this command: the user pressed Cancel. It would have: ${report.summary}.` };
});
```

它示範了以下技巧：

- **用 `$.process.run` 進行 dry run。** 報告來自各工具自己的指令：`git status --porcelain`、`git clean -n`、`git log HEAD..origin/main`、`showmigrations`。引數以 argv 陣列傳入，因此路徑中的任何內容都不會被當成 shell 程式碼執行。
- **攔住呼叫。** hook 每次被派發時，有 10 秒屬於自己的執行時間，但在 `$` 呼叫中等待的時間不計入。這個迴圈會以短暫的 `sleep` 程序持續等待，直到某個按鈕的 `onPress` 設定了決定；當 `next.signal` 中止時（你按下了 Esc），它就會放棄。
- **帶快速鍵的按鈕。** `Button({ label: "Proceed", hotkey: "1", onPress })` 可以用滑鼠點擊、用 Tab 加 Enter，或直接按數字鍵操作。
- **退而使用橫帶。** 終端機夠寬時，會把窗格停駐在對話紀錄旁。當 `$.ui.open` 回應 `isPlaced: false` 時，同一份報告會改為繪製在提示輸入區上方：

![沒有側邊窗格的終端機：提示輸入區上方的黃色邊框方塊顯示指令、將被捨棄且含有未提交變更的兩個檔案，以及編號的 Proceed 與 Cancel 選項。](./assets/media/ac53d89fc2dbe36603c30639b12fdc7edcfba5072b9b417e656a65a2d196cc37.png)

*在 120 欄寬時，Blast Radius 把 git reset --hard 的報告繪製在提示輸入區上方的橫帶中*

它是安全網，不是權限系統。它讀取的是指令文字，所以 `$(…)`、別名，以及會呼叫 `rm` 的腳本都能繞過它。若要強制封鎖，請使用權限規則。

### Replay Theater：逐步檢視上一回合的編輯

在回合執行期間，Replay Theater 會記錄每一次 Edit 和 Write 呼叫：包括檔案，以及變更前後的文字。回合結束時，提示輸入區上方會出現一則提示訊息。按下 `r`（或輸入 `/replay`），就會有一個窗格以一次一個 diff 的方式帶你走過這些編輯，並附上一列編號步驟，以及 **Prev**、**Next** 和 **Close** 按鈕。

[影片（終端機）：Replay Theater：橫跨 3 個檔案、共 5 次編輯的重新命名後出現的提示訊息，接著在窗格中播放步驟 1 到 5](https://claude.dev/media/e616623b87187bf2439108f0f566448fa74f8cfee6fd5b4c5d8703da2ce4e331.mp4) — 深色終端機的對話紀錄中，以紅綠 diff 呈現將 greet 重新命名為 welcome 的過程，提示輸入區上方有洋紅色的 Replay 提示訊息，接著洋紅色邊框的窗格以一次一個 diff 的方式逐步播放編輯，並附有 Prev、Next 和 Close 按鈕。

[影片（桌面版）：桌面版的 Replay Theater：橫跨 4 個檔案、共 6 次編輯的重新命名後出現的提示訊息，接著在窗格中播放步驟 1 到 6](https://claude.dev/media/3cda5555b57901647c1c4001055481b38482816c883a68ea3a5245e5a4bf8fad.mp4) — Claude 桌面應用程式淺色的 Code 分頁中，Claude 在四個檔案中將 greet 重新命名為 welcome，提示輸入框上方出現帶有 Replay 按鈕的洋紅色 Replay 提示訊息，接著洋紅色邊框的窗格以一次一個 diff 的方式逐步播放編輯，並附有 Prev、Next 和 Close 按鈕。

它從不阻擋或更改任何編輯，只負責觀察：

```javascript
on("tool.call", async ($, e, next) => {
  if (EDIT_TOOLS.has(e.tool)) state.pending.push(...(await stepsFor($, e)));  // old/new text → diff
  return next(e);                                                              // the edit runs untouched
});

on("turn.start", ($, e, next) => { if (!e.agentId) state.pending = []; return next(e); });

on("turn.complete", async ($, e, next) => {
  const r = await next(e);
  if (!e.agentId && state.pending.length) state.replay = state.pending;       // one replay per turn
  return r;
});

on("session.start", async ($, e, next) => {
  const r = await next(e);
  await $.command.register({ name: "replay", description: "Step through the last turn's file edits" });
  return r;
});
on("command.run", { command: "replay" }, async ($, e) => ({ text: (await openReplay($)) ? "Replaying" : "No edits" }));
```

它示範了以下技巧：

- **事件配對。** `turn.start` 和 `turn.complete` 一前一後，把其間的編輯歸成每回合一份重播，而 `e.agentId` 則讓 subagent 的回合不被納入分組。
- **註冊斜線指令。** 在 `session.start` 中呼叫 `$.command.register`，然後在 `command.run` 上回應它。
- **讀取檔案。** 對於 Write，`$.fs.read` 會在寫入生效的前一刻取得舊內容，因此 diff 是真實的。
- **擺放位置由介面決定。** 全螢幕時，窗格會停駐在右側。在 80 欄寬時，它會以行內方式在提示輸入區上方開啟。無論哪種情況，mod 繪製的都是同一棵元素樹。

![高而窄的終端機視窗，提示輸入區上方有一個洋紅色邊框的方塊：編號步驟列、檔案 greet.js、一行 diff，以及 Prev、Next 和 Close 按鈕。](./assets/media/bb2b908077c752f4e43672b5d5e7b0d262756bf27303d0884634cd142487f996.png)

*80 欄寬時的 Replay Theater，以行內方式繪製在提示輸入區上方*

## 四個值得養成的習慣

- **善用 Claude Code 為你寫好的型別。** 每次載入你的 mod 時，Claude Code 都會把對應你這個組建版本的宣告寫入該 mod 的 `.claude-plugin/types/` 資料夾，因此你的編輯器和 `tsc -p` 不需額外步驟就能運作。每個事件、`$` 上的每個方法，以及每個元素的 props，都以它們為參考依據。
- **從 `e.props` 讀取 props。** `hasSurvey`、`bodyColumns` 等都位於那裡，而不是在 `e` 本身。
- **為熱重載預做準備。** 每次存檔都會再次執行 `register` 和 `session.start`，所以請把資料存在 `$.state`，而不是模組變數。
- **畫面沒有出現時，去看日誌。** 執行 `claude --debug`，找找看有沒有哪一行指出某個 hook 回傳了未通過驗證的元素樹。

## 你會打造什麼 mod？

這裡的三個 mod 各自源自一個問題：*我的 context 有多滿？*、*這個指令即將刪除什麼？*，以及 *Claude 剛剛改了什麼？* 你的問題會不一樣，而這正是重點所在。以下是一些可以作為起點的點子：

- 以 `$.session.usage()` 取得資料的費用或速率限制計量表，透過 `$.ui.status` 顯示為狀態列
- 一個 `prompt.submit` hook，把團隊慣例加進每一則提示
- 一個列出 Claude 在這個 session 中讀過哪些檔案的窗格，作為它看過內容的即時地圖
- 一個專注計時器，在較長的回合結束時以 `$.ui.toast` 送出 toast 通知
- 一個針對你的技術堆疊調校的 `tool.call` 防護，例如正式環境的 kubectl context 或 `terraform apply`

### 分享你打造的成果

做出了每天都在用的 mod 嗎？把它發到 X 或 LinkedIn，附上執行中的 GIF 或螢幕截圖，讓其他開發者看看有哪些可能性。把 plugin 放進 marketplace（[分享你的 mod](https://claude.dev/blog/getting-started-with-claude-code-mods/#sharing-your-mod)）並附上連結，喜歡的人只要三個指令就能安裝。
