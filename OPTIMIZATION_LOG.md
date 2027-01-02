# Claude Changelog 每日網頁優化紀錄

本檔案由每日 09:00（Asia/Taipei）自動化任務維護，記錄每次實作與驗證通過的網頁優化項目，避免重複改動。

## 2026-12-23 — 手機頂欄品牌簡稱防截斷 ＋ 桌機 `/` 快捷鍵快速搜尋
- **改動摘要**：
  - 於窄螢幕手機版（`<= 680px`）將頂部標題自動切換為官方簡稱「Claude 日誌」，徹底解決 390px 寬度下「Claude Changel...」遭截斷的問題。
  - 為桌機搜尋列新增 `/` 鍵盤快捷鍵（非輸入狀態下按 `/` 直接聚焦並全選搜尋框，附帶可自動隱藏的 `/` 按鍵提示徽章），並支援於搜尋框內按 `Esc` 一鍵清除關鍵字或失焦返回。
- **影響檔案**：`index.html`
- **驗證結果**：`.venv/bin/pytest` 全數通過（19/19 passed，含資料完整性與桌機／手機 Playwright E2E 測試）。

## 2026-12-24 — 深色模式「一張圖看懂」圖解護眼柔光 ＋ 燈箱原色切換
- **改動摘要**：
  - 針對深色優先介面（`data-theme="dark"`），將 `--surface-diagram` 調整為與 `#FAF6F0` 圖解底色相符的霧面暖灰 `#d7d4ce`，並套用 `brightness(0.86) saturate(0.94)`（懸停時微升至 `brightness(0.95) saturate(0.98)`），降低亮底圖解與閱讀器內嵌圖片在暗色模式下的刺眼眩光（亮度約降 28%），同時保持文字對比與原有色彩層次；淺色模式維持原樣不受影響。
  - 於圖解放大燈箱工具列新增僅在深色模式顯示的「原色」切換按鈕（具 `aria-pressed` 與說明文字，並將偏好持久化於 `localStorage`），點擊即可隨時切換 100% 原色與護眼柔光；同步微調行動版燈箱工具列按鈕間距，確保 390px 螢幕單列完整呈現不溢出。
  - 於 `prefers-reduced-motion: reduce` 規則納管新增的圖解與燈箱過渡樣式，並補充桌機與手機 Playwright 回歸測試。
- **影響檔案**：`index.html`、`tests/test_e2e_desktop.py`、`tests/test_e2e_mobile.py`、`OPTIMIZATION_LOG.md`
- **驗證結果**：`.venv/bin/pytest` 全數通過（21/21 passed，含新增的深色模式圖解柔光與原色切換測試、手機燈箱工具列無水平溢出測試），並完成桌機與手機視覺截圖檢視。

## 2026-12-25 — 搜尋關鍵字高亮標記（`<mark>`）＋ 符合欄位提示 ＋ 中文輸入法（IME）防抖搜尋
- **改動摘要**：
  - 於 `:root` 與 `html[data-theme="dark"]` 新增高對比 `--mark-bg`／`--mark-fg`／`--mark-bd` 色彩 token（淺色對比 16.09:1、深色對比 9.71:1），皆遠高於 WCAG 2.2 AA 4.5:1 標準，且與既有藍色強調色及行內程式碼樣式清楚區隔。
  - 新增純文字層級的 XSS 安全與跳脫實體安全高亮函式（`escapeRegExp`、`highlightPlainText`），先依反引號切分再高亮，避免誤傷 HTML 標籤、實體或正則特殊字元（如 `v2.1.`），同步高亮卡片標題、摘要、展開後的四大明細區塊與行內程式碼，並為符合關鍵字的標籤加上 `.tag-match` 樣式。
  - 新增 `getCardMatchHint()`：當收合卡片的標題與摘要未直接出現關鍵字時，顯示簡潔的「符合於：運作機制／適用方案／啟用方式／標籤⋯⋯」提示膠囊（精簡檢視模式下若僅摘要符合亦會標註「核心摘要」；展開卡片後自動隱藏）。
  - 為桌機與手機搜尋框（`#searchInput`、`#mobileSearchInput`）補上 `compositionstart`／`compositionend` 偵測，避免繁體中文注音／拼音組字期間重複觸發 192 筆資料篩選與畫面閃爍；補充桌機與手機 Playwright E2E 回歸測試。
- **影響檔案**：`index.html`、`tests/test_e2e_desktop.py`、`tests/test_e2e_mobile.py`、`OPTIMIZATION_LOG.md`
- **驗證結果**：`.venv/bin/pytest` 全數通過（23/23 passed，含新增的搜尋高亮、正則字元跳脫、符合欄位提示、標籤高亮、IME 組字保護與手機版無水平溢出測試），並完成桌機深／淺色與手機深色視覺截圖及 WCAG 對比度實測。

## 2026-12-26 — 全文翻譯閱讀器「章節目錄（TOC）＋ 預估閱讀時間」
- **改動摘要**：
  - 新增 `estimateReadingMinutes()`：針對繁中／英文混合技術長文估算閱讀時間（排除程式碼區塊與網址圖片語法，中文字 380 字/分、英文 220 詞/分，並為程式碼區塊加計閱讀緩衝，最低 1 分鐘），以膠囊樣式（`約 N 分鐘閱讀`）呈現於 `#readerMeta` 與目錄摘要列；同時將 `.reader-head-sub` 改為 `flex-wrap`，消除手機換行時行首多餘分隔點。
  - 擴充 `renderMarkdownToHtml()` 支援選填的 `tocOut` 陣列收集 `##` 章節標題（自動忽略程式碼區塊內的 `#` 註解，並以 `stripInlineMd()` 清除行內語法），在包含 2 個以上章節的文章（目前 60/65 篇指南）渲染語意化可收合的 `<details id="readerToc">` 章節目錄（桌機 4 章以上採雙欄排版、手機單欄防溢出，並自動偵測原標題已含編號者省略重複序號）。
  - 點擊目錄章節可在 `#readerBody` 內平滑捲動定位（尊重 `prefers-reduced-motion`）並將焦點移至目標標題（不改動網址 hash 以免影響分享深連結與返回紀錄），長文結尾亦新增「回到頂部與目錄」按鈕；同步為 `#readerBody` 內段落、清單與引言補上 `overflow-wrap: anywhere`，修復手機版長網址造成的橫向溢出。
  - 實測對比度均高於 WCAG 2.2 AA 標準（深色 8.94:1～16.24:1、淺色 6.90:1～16.67:1），並於 `prefers-reduced-motion: reduce` 納管新增的目錄與返回頂部過渡樣式；新增桌機與手機 Playwright E2E 回歸測試。
- **影響檔案**：`index.html`、`tests/test_e2e_desktop.py`、`tests/test_e2e_mobile.py`、`OPTIMIZATION_LOG.md`
- **驗證結果**：`.venv/bin/pytest` 全數通過（25/25 passed，含新增的閱讀器章節目錄、預估閱讀時間、焦點移動、URL 保留與手機版零水平溢出測試），並完成桌機深／淺色（含已編號與未編號指南）與手機深色視覺截圖確認。

## 2026-12-27 — 全文翻譯閱讀器「程式碼／Prompt 區塊語言標籤＋一鍵複製＋Prompt 自動換行」
- **改動摘要**：
  - 擴充 `renderMarkdownToHtml()`，新增 `formatCodeLangLabel()` 與 `buildReaderCodeBlockHtml()`，解析所有 fenced code block（目前 15 篇以上指南、共 127 個區塊，涵蓋 37 個 `prompt` 與 18 個 `shell` 等）的語言標記並轉為易讀標籤（`Prompt`、`Shell`、`JSON`、`JavaScript`、`TypeScript`、`Python`、`YAML`、`Markdown`、`純文字` 等；未標記則顯示 `內容`），對 `prompt` 類型採用暖琥珀色標籤強化辨識。
  - 為每個區塊頂部加入統一深色工具列與一鍵「複製」按鈕（複用既有的 `copyTextToClipboard()` 與 `showToast()`），點擊後複製原始程式碼／提示詞內容、切換為「已複製」勾選狀態並顯示 Toast 提示，1.8 秒後自動復原（以 `WeakMap` 控管計時器避免連點閃爍），失敗時提示手動選取；手機版（`<= 680px`）將按鈕觸控高度提升至 `34px`。
  - 視覺截圖檢視時發現長篇繁中 `Prompt` 區塊預設不換行會需橫向捲動，因此僅針對 `[data-code-kind="prompt"] pre` 啟用 `white-space: pre-wrap; overflow-wrap: anywhere;`，確保桌機與手機皆可直接讀完提示詞全文，同時保留 `Shell`／`JSON` 等程式碼區塊的縮排與橫向捲動。
  - 實測新增配色對比度皆遠高於 WCAG 2.2 AA 4.5:1 標準（`9.57:1`～`16.39:1`），將 `.reader-code-copy-btn` 納入 `prefers-reduced-motion: reduce` 規則，並補充桌機與手機 Playwright E2E 回歸測試。
- **影響檔案**：`index.html`、`tests/test_e2e_desktop.py`、`tests/test_e2e_mobile.py`、`OPTIMIZATION_LOG.md`
- **驗證結果**：`.venv/bin/pytest` 全數通過（27/27 passed，含新增的語言標籤、Prompt 換行與 Shell 保留不換行檢查、剪貼簿複製內容驗證、狀態復原及手機版零水平溢出測試），並完成桌機深／淺色與手機深色視覺截圖確認。

## 2026-12-28 — 桌機主列表「回到頂部＋目前瀏覽日期」浮動膠囊
- **改動摘要**：
  - 針對桌機長列表瀏覽情境（目前收錄 194 則內容、總頁高約 41,676px），於主列表容器內新增浮動「回到頂部＋目前瀏覽日期」膠囊按鈕（`#backToTopBtn`），捲動超過 `420px` 後平滑顯現，並以 `requestAnimationFrame` 節流的被動捲動監聽與 `tabular-nums` 等寬字體即時顯示目前頂部所屬的日期區塊（`#backToTopDate`，例如 `2026-12-26`）；頁面篩選、重設或視窗縮放時亦自動同步更新。
  - 按鈕置於 `.shell` 內（`z-index: 38`），開啟全文閱讀器或圖解燈箱時會自動隨背景標記為 `inert` 不殘留焦點；位於頂部時採 `visibility: hidden` 避免鍵盤 Tab 誤停。點擊後平滑捲動回頂端（尊重 `prefers-reduced-motion: reduce`），以鍵盤啟動（`e.detail === 0`）時會將焦點移回 `#mainContent` 以銜接頂部閱讀順序。
  - 手機版（`<= 680px`）維持既有底部快捷導覽列「最新」的返頂功能，隱藏浮動膠囊以避免遮擋卡片 CTA 或與 Toast 提示重疊；同步將 `.back-to-top-btn` 納入 `prefers-reduced-motion: reduce` 規則，並補充桌機與手機 Playwright E2E 回歸測試。
  - 實測深／淺色模式及懸停狀態文字對比度皆遠高於 WCAG 2.2 AA 4.5:1 標準（深色預設 `17.96:1`／日期 `9.9:1`、深色懸停 `5.9:1`／日期 `17.45:1`；淺色預設 `18.58:1`／日期 `7.69:1`、淺色懸停 `6.7:1`／日期 `18.72:1`）。
- **影響檔案**：`index.html`、`tests/test_e2e_desktop.py`、`tests/test_e2e_mobile.py`、`OPTIMIZATION_LOG.md`
- **驗證結果**：`.venv/bin/pytest` 全數通過（29/29 passed，含新增的桌機返頂膠囊顯隱、目前日期追蹤、Modal `inert` 阻隔與手機版隱藏防遮擋／零水平溢出測試），並完成桌機深／淺色（1440px）與筆電寬度（1024px）視覺截圖確認。

## 2026-12-29 — 全文翻譯閱讀器「上一篇／下一篇」相鄰文章連續導覽
- **改動摘要**：
  - 針對單日經常同步多篇完整繁中翻譯指南與工作坊的閱讀情境（目前共收錄 71 篇翻譯文章，如今日一次新增 4 篇 Claude Workshop），於 `#readerOverlay` 底部 `.reader-bottom-nav` 新增 `getReaderNavContext()` 與 `buildReaderBottomNavHtml()`，顯示目前篇次進度（如 `第 2 / 71 篇翻譯文章`；若處於來源／搜尋／收藏等篩選清單則顯示 `目前篩選・第 X / Y 篇翻譯`）與「上一篇（較新）／下一篇（較舊）」導覽卡片（含發布日期與最多兩行標題）。
  - 切換相鄰文章時複用 `guideCache` 避免重複閃爍載入畫面，自動捲回頂部與重設閱讀進度條，並採 `history.replaceState` 同步 `?item=<id>&view=reader` 網址（避免瀏覽器返回鍵堆疊多層歷史紀錄）；若原先由分享深連結進入單篇焦點模式，切換後關閉閱讀器會自動恢復完整列表；同時將焦點移至 `#readerTitle`（`tabindex="-1"`）以利螢幕閱讀器即時播報新篇標題。
  - 桌機採雙欄排版（僅單側存在時自動對齊該側欄位），手機版（`<= 680px`）自動改為單欄大觸控面積堆疊（實測卡片高度 `>= 62px` 且零水平溢出），並將 `.reader-article-nav-btn` 與 `.reader-article-nav-meta` 納入 `prefers-reduced-motion: reduce` 規則；補充桌機與手機 Playwright E2E 回歸測試。
  - 實測深／淺色模式及懸停狀態對比度皆通過 WCAG 2.2 AA 4.5:1 標準（深色預設：進度 `9.61:1`／方向與日期 `8.94:1`／標題與返頂 `16.24:1`、深色懸停 `5.03:1`；淺色預設：進度 `7.75:1`／方向與日期 `6.9:1`／標題與返頂 `16.67:1`）。
- **影響檔案**：`index.html`、`tests/test_e2e_desktop.py`、`tests/test_e2e_mobile.py`、`OPTIMIZATION_LOG.md`
- **驗證結果**：`.venv/bin/pytest -v` 全數通過（31/31 passed，含新增的閱讀器上下篇連續導覽、篇次顯示、URL 替換、焦點轉移、深連結關閉復原與手機版零水平溢出測試），並完成桌機深／淺色（1280px）與手機深色（390px）視覺截圖確認。

## 2026-12-30 — 首屏「今日／最新更新速覽」＋ 一鍵篩選最新日
- **改動摘要**：
  - 針對使用者每日點擊 Telegram 通知或收合左側日期時間軸瀏覽時，無法於首屏立即確認「今日是否有新更新」與「最新批次數量／來源／全譯篇數」的痛點，新增 `formatMonthDay()`、`getLatestDigestStats()`、`renderLatestDigest()` 與 `jumpToLatestDigest()`：依 `data.json` 的 `last_synced_at` 與最新項目日期自動區分「今日有新更新（綠色 `.is-today` 狀態）」、「今日無新更新・最近更新日」與一般最新日三種情境，並於 `title`／`aria-label` 提供完整來源組成、繁中全譯篇數與圖解張數摘要。
  - **桌機版**：於 `#heroStats` 新增可點擊的 `#heroLatestBtn` 膠囊（具 `aria-pressed`、`tabular-nums` 與 `min-height: 28px`，與相鄰統計膠囊等高齊平）；1440px 單行呈現不擋主視覺星芒、1024px 自動優雅換行。點擊後自動清除來源與其他篩選條件並只看最新日，再點一次即可切回全部更新。
  - **手機版（`<= 680px`）**：由於行動版隱藏大型 Hero，於 `.control-strip` 下方（非 sticky 區，不佔用捲動高度）新增單列緊湊型 `#mobileLatestDigest` 速覽列與 `#mobileLatestDigestBtn`（`min-height: 30px`）；僅在未套用篩選／搜尋／收藏時顯示，點擊篩選最新日後自動隱藏以避免與啟動條件膠囊重複，清除條件後立即恢復，首屏仍完整保留 2 張更新卡片且零水平溢出。
  - 將 `.hero-latest-pill` 與 `.mobile-latest-btn` 納入 `prefers-reduced-motion: reduce` 規則，補充桌機與手機 Playwright E2E 回歸測試（涵蓋真實無新更新日與 route 模擬今日新上線雙狀態）。
  - 實測深／淺色模式及各種狀態對比度皆通過 WCAG 2.2 AA 4.5:1 標準（桌機深色：預設 `9.89:1`／選取 `7.36:1`／今日更新 `10.79:1`；桌機淺色：預設 `7.69:1`／選取 `5.79:1`／今日更新 `6.34:1`；手機深色：狀態 `9.61:1`／按鈕 `16.24:1`／今日狀態 `12.22:1`／今日按鈕 `9.85:1`；手機淺色今日：狀態 `7.13:1`／按鈕 `6.34:1`）。
- **影響檔案**：`index.html`、`tests/test_e2e_desktop.py`、`tests/test_e2e_mobile.py`、`OPTIMIZATION_LOG.md`
- **驗證結果**：`.venv/bin/pytest -v` 全數通過（33/33 passed，含新增的桌機 Hero 與手機速覽列顯隱、一鍵篩選與切換復原、今日更新狀態模擬及零水平溢出測試），並完成桌機深／淺色（1440px）、筆電寬度（1024px）與手機深／淺色（390px）視覺截圖確認。

## 2026-12-31 — 全文翻譯閱讀器「閱讀字級調整（A− / 100% / A＋）」＋ 偏好持久化
- **改動摘要**：
  - 針對站內 72 篇完整繁體中文翻譯長文（中位數約 11.5KB、最長達 76.6KB）於桌機與手機閱讀時的舒適度需求，於 `#readerBody` 頂部（圖解與目錄上方，採非 sticky 排版以免佔用行動版捲動視窗高度，且不擁擠固定頂欄）新增精簡的閱讀字級分段控制列（`A−`／`100%`／`A＋`），支援四段縮放：`90%`（`sm`）、`100%`（`md`，預設）、`112%`（`lg`）、`125%`（`xl`），並將偏好持久化於 `localStorage`（`claude-changelog-reader-font`），切換「上一篇／下一篇」與重新整理後皆自動保留。
  - 新增 `--reader-scale`、`--reader-code-scale` 與 `--reader-line-height` CSS 變數：正文、標題（`h1`／`h2`／`h3`）、表格與行內程式碼（`0.82em`）等比縮放，程式碼區塊則採較溫和的縮放比例（`0.94`～`1.12`）並微調行高（`1.76`～`1.82`），同時固定目錄、程式碼工具列與導覽卡片等 UI 元素字級，避免放大文章時介面膨脹或造成手機水平溢出。
  - 邊界按鈕採 `aria-disabled="true"`（而非原生 `disabled`）避免鍵盤按下 `Enter` 到達最大／最小字級時遺失焦點，搭配 `.sr-only` `aria-live="polite"` 播報字級變更與 `tabular-nums` 等寬數字防跳動；自訂字級時中間重設按鈕會亮起 `.is-custom` 狀態，點擊一鍵回復 `100%`。手機版（`<= 680px`）將觸控高度提升至 `36px`，並將 `.reader-font-btn` 納入 `prefers-reduced-motion: reduce` 規則。
  - 實測深／淺色模式對比度皆通過 WCAG 2.2 AA 4.5:1 標準（深色：標籤 `9.61:1`／`A− A＋` `16.24:1`／`100%` `8.94:1`／自訂重設 `5.90:1`；淺色：標籤 `7.75:1`／`A− A＋` `16.67:1`／預設重設實測 `>= 5.96:1`／自訂重設 `6.70:1`），並完成桌機深／淺色（1440px）與手機深／淺色（390px）視覺截圖確認及補充 Playwright 回歸測試。
- **影響檔案**：`index.html`、`tests/test_e2e_desktop.py`、`tests/test_e2e_mobile.py`、`OPTIMIZATION_LOG.md`
- **驗證結果**：`.venv/bin/pytest -v` 全數通過（35/35 passed，含新增的閱讀器字級四段縮放、比例驗證、`aria-disabled` 焦點保留、上下篇與重整持久化、重設按鈕及手機版 `125%` 零水平溢出測試）。

## 2027-01-01 — 卡片「全譯・圖解」辨識與一鍵直開 ＋ 篩選器「內容形式」條件
- **改動摘要**：
  - 針對目前 200 則收錄內容中有 73 則包含完整繁體中文全譯（`translation_path`）與「一張圖看懂」圖解（`diagram`），但收合卡片於桌機版（特別是精簡列表模式）無法一眼辨識，也無法在篩選面板跨來源篩選含全譯／圖解文章的痛點，新增獨立可控的「內容形式」辨識徽章、直開按鈕與篩選條件。
  - **卡片直開與辨識**：
    - 桌機與手機卡片徽章列皆為含圖解項目顯示精簡的「圖解」膠囊按鈕（`.card-diagram-btn`，含向量圖示），無須展開卡片即可一鍵開啟全螢幕圖解燈箱。
    - 桌機版於卡片右上角工具列新增「閱讀全譯」按鈕（`.card-reader-btn`，`height: 28px`），可直接從收合卡片或精簡列表一鍵開啟全文翻譯閱讀器；手機版標準檢視維持既有底部大觸控「閱讀全文 →」按鈕避免重複，僅於手機版精簡檢視收合狀態補上精簡「全譯」膠囊（`.card-compact-tr-badge`）。
    - 同步將 `.card-meta-row` 改為 `align-items: flex-start`（手機版改為 `flex-wrap: nowrap` 搭配 `.card-badges { min-width: 0; flex: 1 }`），修復長作者名稱導致手機版展開箭頭 `∨` 換行懸空的排版問題。
  - **進階篩選「內容形式」**：於 `#filterPanel` 的「發佈狀態」與「熱門標籤」之間新增 `#contentFilterGroup`（「含繁中全譯」「含一張圖看懂」雙獨立條件，具 `aria-pressed` 與動態計數；目前來源無相關項目且未選取時自動透過 `.filter-group[hidden] { display: none; }` 隱藏），同步整合至 `#filterBadgeCount`、手機底部 Dock 徽章、`#activePillsRow` 可移除條件膠囊、`#mobileLatestDigest` 顯隱判斷與所有重設／最新日／分享深連結流程。
  - 將 `.card-diagram-btn` 與 `.card-reader-btn` 納入 `prefers-reduced-motion: reduce` 規則；實測深／淺色對比度皆通過 WCAG 2.2 AA 4.5:1 標準（桌機深色：`圖解` `8.94:1`／`閱讀全譯` `7.36:1`；桌機淺色：`圖解` `6.90:1`／`閱讀全譯` `5.79:1`；手機深色：`圖解` `8.94:1`；手機精簡深色：`全譯` `6.74:1`；手機淺色：`圖解` `6.90:1`），桌機 1024px 與手機 390px 皆零水平溢出。
- **影響檔案**：`index.html`、`tests/test_e2e_desktop.py`、`tests/test_e2e_mobile.py`、`OPTIMIZATION_LOG.md`
- **驗證結果**：`.venv/bin/pytest -v` 全數通過（37/37 passed，含新增的桌機收合卡片直開圖解／全譯、內容形式篩選與空來源自動隱藏、手機標準與精簡模式按鈕及零水平溢出測試），並完成桌機深／淺色（1440px）、精簡模式、筆電寬度（1024px）與手機深／淺色（390px）視覺截圖確認。

## 2027-01-02 — 進階篩選「日期區間快篩（近 7／14／30／90 天）」＋ 起訖日防呆自動對調
- **改動摘要**：
  - 針對桌機回溯檢視與手機操作 `<input type="date">` 較繁瑣的痛點，於 `#filterPanel` 的「日期區間」欄位新增 `#datePresetWrap` 快捷區間膠囊（`近 7 天`／`近 14 天`／`近 30 天`／`近 90 天`），以 UTC 安全日期運算（`shiftDateStr()`）並錨定 `lastSyncedAt` 與最新項目日期的較新者（`getDateRangeAnchor()`）即時計算目前來源分頁下的動態筆數（如今日 `all` 分頁分別為 `5`／`30`／`178`／`187` 則）；點擊會自動同步起訖日並清除單日選取、再點一次可取消選取，並於重繪後保留按鈕鍵盤焦點與 `aria-pressed`／`aria-label` 狀態；`#activePillsRow` 亦同步顯示如 `區間：近 7 天（12/27–1/2） ✕`。
  - 新增 `handleDateInputChange()` 修復既有邊界問題：當使用者手動選取起始日晚於結束日時（原會靜默回傳 0 筆結果），自動對調起訖日期、同步兩個日期輸入框並顯示 Toast 提示（`起始日晚於結束日，已自動對調區間`）。
  - 視覺截圖與 WCAG 2.2 AA 檢測後同步修正三項細節：手機版（`<= 680px`）將 `#datePresetWrap:not([hidden])` 改為 `2×2` 等寬網格（按鈕 `172.5×34px`）消除孤立換行；為 `.date-input` 補上深／淺色對應的 `color-scheme`，使深色模式原生月曆圖示清晰可見；將 `.chip-count` 透明度由 `0.72` 調整為 `0.9`（`.chip.selected .chip-count` 設為 `1`），使全部晶片計數對比度皆通過 WCAG 2.2 AA 4.5:1 標準（桌機深色：預設文字 `10.20:1`／計數 `8.35:1`／選取 `4.70:1`／作用中膠囊 `5.15:1`；桌機淺色：預設文字 `7.35:1`／計數 `5.69:1`／選取 `5.17:1`／作用中膠囊 `5.79:1`），並將 `.chip` 納入 `prefers-reduced-motion: reduce` 規則。
- **影響檔案**：`index.html`、`tests/test_e2e_desktop.py`、`tests/test_e2e_mobile.py`、`OPTIMIZATION_LOG.md`
- **驗證結果**：`.venv/bin/pytest -v` 全數通過（39/39 passed，含新增的桌機快篩動態計數、來源切換、再點取消、焦點保留、反向日期自動對調與手機 2×2 排版零水平溢出測試），並完成桌機與手機深／淺色視覺截圖及 WCAG 對比度實測。
