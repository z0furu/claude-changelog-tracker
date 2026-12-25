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
