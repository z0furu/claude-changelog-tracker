# 防 AI 味提示詞：讓 AI 輸出「設計決策紀錄（Design Decision Log）」

前 Anthropic Claude Code 團隊成員 Thariq Shihipar（`@trq212`）在 X 分享了一段用來**避免 AI 產出「slop（敷衍、充滿 AI 味的成品）」**的簡短提示詞，並附上一段實際輸出的 **Design decision log** 範例截圖。核心做法是要求 AI 在實作過程中持續記錄所有「提示詞未明講、但實作中途自己拍板」的品味與設計決策，並在最後連同考慮過的替代方案與選擇理由一併輸出，讓開發者能一眼審視並微調。

- 作者：Thariq Shihipar（`@trq212`，前 Anthropic Claude Code 團隊成員）
- 發布日期：2026-12-26
- 原文主貼文：[x.com/trq212/status/2136923689232855137](https://x.com/trq212/status/2136923689232855137)
- 範例輸出附圖推文：[x.com/trq212/status/2136923893533376975](https://x.com/trq212/status/2136923893533376975)

---

## 1. 原文提示詞（可直接複製使用）

Thariq 在主貼文中寫道：「一段我最近很喜歡用來避免 slop 的提示詞（*a prompt I've been liking to avoid slop*）：」

```prompt
while implementing this, keep a running list of the taste and design decisions you run into that weren't in my prompt. Output them for me at the end, along with the other options you considered for each one.
```

### 繁體中文對照版

```prompt
在實作這個任務的過程中，請持續記錄所有我沒有在提示詞裡明確指定、但你中途遇到的品味與設計決策。完成後請將它們全部列出來給我，並針對每一項附上你考慮過的其他替代方案與選擇理由。
```

---

## 2. 範例輸出截圖：Design decision log

在緊接於後的回覆推文（`an example output`）中，Thariq 分享了一張實際執行後的輸出截圖。模型在實作一個「文件內嵌對話／選段預覽」介面後，於收尾自動產出一張名為 **Design decision log** 的三欄決策表（`Decision`、`Other options considered`、`Why`）：

![Thariq 分享的 Design decision log 範例輸出表格，列出 6 項未在提示詞指定的介面品味與設計決策、其他考慮過的選項以及採用原因](./assets/media/fig-design-decision-log-prompt-to-avoid-slop-01-example.jpg)

*圖：原推文附圖——AI 完成實作後輸出的 `Design decision log` 範例表（來源：[@trq212](https://x.com/trq212/status/2136923893533376975)）。*

### 附圖完整內容中英對照表

| 設計決策（Decision） | 考慮過的其他選項（Other options considered） | 採用原因（Why） |
| --- | --- | --- |
| **三行行內預覽**（`Three-line inline preview`） | 懸停預覽、迷你編輯器、側邊欄（`Hover preview, miniature editor, side panel`） | 立刻提供實用脈絡，同時不讓輸入框過於擁擠（`Immediately useful without crowding the composer.`） |
| **靜止的橘色游標**（`Stationary orange caret`） | 閃爍游標、段落整段反白（`Blinking caret, paragraph highlight`） | 定位精準，且視覺上安靜不干擾（`Precise and visually quiet.`） |
| **沿用原稿字體排版**（`Match the manuscript typography`） | 標準聊天介面字體（`Standard chat typography`） | 讓摘錄片段感覺是原文件的一部分（`Makes the excerpt feel like part of the document.`） |
| **空白行以鄰近文句包圍顯示**（`Surround blank lines with nearby prose`） | 顯示空白預覽、只顯示文件標題（`Empty preview, document title alone`） | 讓空白的插入點也能帶有明確語意上下文（`Gives an empty insertion point meaningful context.`） |
| **每個對話各自獨立錨定位置**（`Keep each chat anchored independently`） | 凍結靜態快照、永遠跟隨最新游標（`Frozen snapshot, follow the latest cursor`） | 即使文件經過編輯，仍保留你原本指涉「這裡」的語意（`Preserves what you meant by "here" across edits.`） |
| **點擊摘錄片段即可跳轉導覽**（`Click the excerpt to navigate`） | 僅供閱讀的被動摘錄、另設獨立跳轉按鈕（`Passive excerpt, separate navigation button`） | 少一個需要學習的介面控制項（`One fewer control to learn.`） |

---

## 3. 為什麼這段提示詞能減少「AI 味（Slop）」

在沒有明說每一個細部規格的情況下，AI 實作介面或功能時必然會遇到大量**未定義的品味與互動取捨**（例如預覽高度、游標要不要閃爍、空白狀態怎麼呈現、點擊行為怎麼綁定）。這段提示詞的結構把三個關鍵訊號攤在陽光下：

1. **只挑出「你沒說的決定」（`that weren't in my prompt`）**：過濾掉你原本就指定好的需求，把注意力集中在 AI 自己補完的灰色地帶，避免報告冗長失焦。
2. **攤開「沒被選中的替代方案」（`other options you considered`）**：光看最後結果很難察覺原本有哪些更好或更貼合產品調性的做法；把替代方案並排列出，能讓你在幾秒內辨識「其實我更想要側邊欄或段落反白」。
3. **說明「為何這樣選」（`Why`）**：如範例表格所示，加上一句精簡理由後，你可以直接判斷 AI 的設計前提是否與你的產品原則一致——若前提錯了，下一輪一句話就能精準扭轉，而不必大海撈針重看整份 diff。

---

## 4. 實務套用方式

這段提示詞不綁定特定框架或模型，適合直接融入日常 Claude Code 或各類 AI 開發工作流：

- **單次功能／介面實作尾段附註**：在交付 UI 元件、互動流程或重構任務的 prompt 最後直接貼上原句，要求完成後附上三欄 `Design decision log`。
- **快速二次修正（Taste Steering）**：收到決策表後，直接針對不認同的列次指定改換替代方案（例如：「第 1 項改用側邊欄，第 2 項改為段落反白」），省去反覆描述現況的溝通成本。
- **搭配專案規範或審查清單**：在需要嚴格把關產品品味的專案中，可將此要求寫進 `CLAUDE.md` 的 UI／功能交付區塊，或作為開啟 Pull Request 描述時的「自主決策摘要」，與程式碼審查流程互補。
