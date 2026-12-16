# 雲端上的 Claude Code：雲端 session 實戰指南

當 Claude Code 在自己專屬的機器上執行時會有哪些改變、哪些工作流程最能從中受益，以及如何一次就順利連接 GitHub。

- 作者：Addy Osmani（Member of Technical Staff）
- 發布日期：2026-10-06
- 網址：<https://claude.dev/blog/claude-code-in-the-cloud/>

---

你大概是在自己筆電的終端機裡執行 [Claude Code](https://claude.com/product/claude-code)。這樣的 session 在三個方面依賴這台筆電：

- 它共用你的工作目錄（working tree），因此同一個 repository 上的兩個 session 可能會編輯到相同的檔案，並搶用同一個連接埠。
- 它以你的憑證執行。
- 當電腦進入睡眠或 Wi-Fi 斷線時，它就會停止。

[雲端 session](https://code.claude.com/docs/en/claude-code-on-the-web) 則是讓 Claude Code 在它自己的機器上執行。每項任務都會取得一台全新的虛擬機器，你的 repository 已 clone 到新的分支上，環境設定也已經完成。

你可以從 [claude.ai/code](https://code.claude.com/docs/en/web-quickstart)、[Claude 行動應用程式](https://code.claude.com/docs/en/mobile)、[Desktop 應用程式](https://code.claude.com/docs/en/desktop#run-long-running-tasks-in-the-cloud)、你的[終端機](https://code.claude.com/docs/en/claude-code-on-the-web#from-terminal-to-cloud)以及 [Slack](https://code.claude.com/docs/en/slack) 啟動雲端 session，接著從瀏覽器、行動應用程式和 Desktop 追蹤進度。工作完成後，成果會放在一個分支上，你可以將它轉成 pull request。

雲端 session 已包含在你的 Pro、Max、Team 或 Enterprise 方案中，無須額外付費：雲端機器不會另外收費，session 使用的也是與 Claude Code 其他功能相同的用量額度。視你的方案而定，可能需要由組織擁有者先[啟用雲端 session](https://claude.ai/admin-settings/claude-code)。

為了撰寫這份指南，我在一個小型範例 repository 上實際執行了四個雲端 session。它們的對話紀錄、diff 和耗時會穿插在全文中。螢幕截圖裡的 repository 和使用者是虛構的，但工作內容、輸出和數字都來自這些 session。

雲端 session 的主要優勢之一，是你可以同時執行多項任務，而不會互相干擾。以下是我在 16 秒內陸續啟動的三個 session，各自在自己的機器上執行。如果是在我的筆電上，我就得一個接一個執行，或是花時間避免它們互相妨礙。

[影片：同一個 repository 上三個雲端 session 的真實時間軸，以第一個 session 啟動後的秒數計算。斜線長條是重新建立範例 repository 的設定步驟（正常使用時會由 GitHub clone 取代），每個圓點代表一次工具呼叫。](https://claude.dev/media/84f43e2c4f4d1dce037e0807473d5bc41652ecd6a8dbffa5a835407a9bcc180f.mp4) — 三台 VM 中三個雲端 session 的時間軸，彼此在 16 秒內陸續啟動。在斜線的設定長條之後，不穩定測試的修正在第 65 秒完成，測試套件執行 40 次、0 次失敗；文件改寫在第 62 秒完成，修正了 5 處文件錯誤；結構化日誌的變更在第 87 秒完成，產出 JSON 日誌和 5 個新測試。

## 三項任務、一個 repository、三台機器

範例 repository 名為 **tidepool**，是一個小型 Node API，用來預測三座虛構港口的潮汐。它有三個很常見的問題：有一個測試大約每四次執行就會失敗一次、API 文件描述了程式碼早已不再讀取的參數，以及 logger 是用字串串接來組成每一行日誌。

我在 16 秒內陸續啟動了三個雲端 session，每個問題各一個。我是以程式化方式啟動的，而且因為 tidepool 不在 GitHub 上，每個 session 都會先根據提示詞中的檔案重新建立 repository。如果是真實的 repository，你可以略過這個步驟；從終端機啟動時，每個 session 只需要一個 `claude --cloud` 指令。這三個提示詞精簡後如下：

```shell
claude --cloud "npm test fails maybe one run in four. Find the flaky test, fix the root cause in the code (not the test), and prove it by running the suite at least 30 times in a row."
claude --cloud "docs/API.md is out of date with src/server.js. Rewrite it so every endpoint, parameter, default and response shape matches the code. Start the server and run each curl example to check it."
claude --cloud "Make src/logger.js emit one JSON object per line, keep LOG_LEVEL, and log method, path, status and duration_ms as fields. Add a test for the logger."
```

這三個 session 分別執行了 61、65 和 72 秒，並在第一個 session 啟動後 87 秒內全部完成。重新建立 repository 大約占了每次執行時間的三分之一到略多於一半。結果如下。

- **不穩定的測試。** Claude 在 `TtlCache.get` 中找到一個競態條件（race）。快取只有在 loader 完成後才會儲存值，因此如果在載入期間對同一個 key 進行第二次 `get`，就會再次呼叫 loader。Claude 將快取改為儲存進行中的 promise，並在載入失敗時移除該項目，接著連續執行 `npm test` 40 次，沒有任何失敗。
- **文件。** Claude 啟動伺服器，對每個端點執行 curl，找出舊文件的五處錯誤：列出了 API 從未回傳的欄位、記載了程式碼會忽略的 `days` 參數、高度單位實際上是公尺卻寫成英尺、漏掉了 `/next-high` 端點，也沒有寫出錯誤回應。它還發現格式錯誤的 `from=` 值會回傳空清單和 200 狀態碼，並將這一點記載為注意事項，而沒有去修改未被要求更動的伺服器程式碼。
- **Logger。** Claude 撰寫了 JSON logger，將請求日誌改為結構化欄位，並新增五個測試。它提交 commit 時有一個測試失敗，因此 Claude 重新執行快取測試八次，看到其中五次失敗，並追查出失敗原因正是第一個 session 正在修正的同一個競態條件。它提出了相同的修正方式，但因為快取不在任務範圍內而沒有更動，並在摘要中說明測試套件並未全數通過。

![claude.ai/code 顯示 Structured logging session：展開的 src/server.js diff，將以字串組成的請求日誌替換為 logger.info('request', { method, path, status, duration\_ms })，以及 claude/structured-logging 的分支列與 Create PR 按鈕。](https://claude.dev/media/6dfaea2721b24b4bcaeb1ecd1888d0b592776c363e69f8563a1db7ea97413659.png)

*claude.ai/code 介面中的三個 session，在本機執行並重播它們的真實對話紀錄。設定步驟已修剪，路徑顯示在 /home/user 底下，側邊欄最下方的三個標題是填充內容，模式標籤顯示的是預設值。*

![Fix the flaky test session：修補 cache.js 並執行測試套件 40 次的指令、其輸出 runs=40 fails=0，以及 Claude 對 TtlCache.get 競態條件的說明。](https://claude.dev/media/caa714fdd2f78736773e380b98b2491123ef497120b00760b9bef931c21a29c0.png)

*Fix the flaky test session*

![Update the tidepool API docs session：Claude 對舊版 docs/API.md 五處錯誤的摘要。](https://claude.dev/media/a195ee38cd704981526163e2824c10fc9ba813b2dce9045ce2d6ab8651159a70.png)

*Update the tidepool API docs session*

[影片：同一個本機版本的 20 秒錄影：在三個 session 之間點選切換，接著捲動 logger session 的對話紀錄](https://claude.dev/media/f821b611fd96e1d6e5ef41e731d1c13a0b9d2fd5fa09d2e0c593f9d38a1a5095.mp4) — 在側邊欄的三個 session 之間點選切換，接著捲動 logger session 的對話紀錄。

logger 的結果說明了為什麼雲端 session 適合平行工作。每個 session 都有自己的 repository 副本、自己的處理程序和自己的分支。文件 session 和 logger session 都各自啟動了 API 伺服器來測試，彼此互不影響。如果是在同一台筆電上，兩個 agent 在同一份 checkout 中工作就會編輯到相同的檔案，而且除非各自選用不同的連接埠，否則還會發生衝突。

也正因為這樣的隔離，logger session 無法取得第一個 session 正在進行的快取修正。請沿著檔案邊界拆分平行任務，以合理的順序合併分支，並預期某個 session 可能會回報另一個 session 已經在修正的問題。

## Claude Code 雲端 session 的底層運作

雲端 session 是在 Anthropic 代管的基礎架構上執行的 Claude Code session，也可以透過[自行託管環境](https://code.claude.com/docs/en/self-hosted-environments)在你組織自己的機器上執行。下圖展示了各個組成部分，圖後的四項重點則是真正會改變你工作方式的部分。

![你可以從瀏覽器、手機、Desktop、終端機、Slack 或 routine 啟動 session。它在全新的 VM 中執行，其中包含位於 claude 分支上的 repository clone、處於 auto 模式的 Claude Code，以及你的環境設定。GitHub 流量會經過一個將你的 token 保存在 VM 外的代理；其他流量則經過套用網路允許清單的安全代理。最終產出是一個分支和一個 pull request。](https://claude.dev/media/7c0f2a65796202281cbc6ededff3f0dbfe216aca98e3831640eec064e2b85165.png)

*雲端 session 的結構。agent 能接觸到的一切都在 VM 內，你的 GitHub token 和網路政策則在 VM 外。*

- **每項任務都有自己的機器。** 每次都是全新的 VM，你的 repository 會 clone 到新的分支上，因此 session 之間無法動到彼此的檔案或連接埠。請參閱[已安裝的工具](https://code.claude.com/docs/en/cloud-environments#installed-tools)。
- **你的 GitHub token 永遠不會進入 VM。** token 由代理保管，session 取得的是短期憑證，只能推送到自己的工作分支。請參閱 [GitHub 代理](https://code.claude.com/docs/en/cloud-environments#github-proxy)。
- **Repository 的 Claude 設定會一起帶過去，你的個人設定則不會。** `CLAUDE.md`、rules、skills、agents 和 commands 會隨 repo 一起移動，而你的 `~/.claude` 會留在筆電上。請參閱[雲端 session 中的設定](https://code.claude.com/docs/en/settings#settings-in-cloud-sessions)。
- **閒置的 VM 會被回收。** 重新開啟 session 時，你會取得一台全新的 VM，對話內容則會還原，因此請將你在意的工作成果提交 commit。請參閱[環境到期](https://code.claude.com/docs/en/claude-code-on-the-web#environment-expired)。

關於規格、[權限模式](https://code.claude.com/docs/en/permission-modes)和網路層級，請參閱[雲端環境文件](https://code.claude.com/docs/en/cloud-environments)。

## 本機還是雲端？

雲端 session 並不會取代本機 session，大多數人兩者都用。下表列出兩者的差異，表格後的段落則說明各自適合的時機。

|                           | 本機 session                                                                   | 雲端 session                                                                                                 |
| ------------------------- | ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| 執行位置                  | 你的機器                                                                       | 每項任務一台全新的 VM                                                                                        |
| 筆電睡眠或離線時          | session 停止                                                                   | session 繼續執行                                                                                             |
| 同一個 repo 上的多項任務  | 需要分開的 worktree、連接埠，並小心處理                                        | 每項任務一台 VM 和一個分支                                                                                   |
| agent 可以接觸的範圍      | 你的使用者帳號能存取的一切，包括 SSH 金鑰、雲端 CLI 和 `~/.claude`             | repository、你設定的網路層級、你啟用的 connector，以及僅限該 session 的 GitHub 憑證                          |
| 啟動或追蹤的位置          | 那台機器，或透過 remote control 使用手機                                       | 瀏覽器、手機、Desktop、終端機、Slack、API 呼叫或排程                                                         |
| 核准方式                  | 任何模式，包括逐一指令核准                                                     | Auto、Accept edits 或 Plan                                                                                   |
| 最終產出                  | 工作目錄中的變更                                                               | 一個分支，需要時再加上一個 pull request                                                                      |
| 運算資源                  | 你的機器                                                                       | 不另收運算費用；使用你方案的額度                                                                             |

當任務需要只有你的機器才有的東西時，請留在本機。這包括存有真實本機資料的資料庫、需要透過 VPN 連線的服務、GPU、手機模擬器，或是你桌上的硬體。如果是需要緊密視覺回饋的工作，希望在幾秒內就從自己的瀏覽器看到每次變更，也請留在本機；當你的組織採用 [Zero Data Retention](https://code.claude.com/docs/en/zero-data-retention) 時也是如此，因為它會停用雲端 session。

有兩項功能介於這兩種選項之間。**Remote control** 讓 session 留在你的機器上，並讓你從手機或瀏覽器操控它。**[自行託管環境](https://code.claude.com/docs/en/self-hosted-environments)**目前為 Team 和 Enterprise 的 beta 功能，可在你組織自己的基礎架構上執行雲端 session，因此能夠連線到私有網路。

如果以上情況都不適用，這項任務就很適合放到雲端。下一節將介紹最能從中受益的工作流程。

## 七種適合雲端 session 的工作流程

這些工作流程善用了表格中的差異：每項任務有獨立的機器、session 在你離開時仍持續執行，以及最後有一個分支供你審查。

### 1. 平行清理待辦清單

假設你有五個互不相關的小修正。在本機上，你得一個接一個處理，或是設定五個 worktree，並讓它們的連接埠和安裝內容互相分開。在雲端，你可以啟動五個 session，然後審查五個分支。

```shell
claude --cloud "Fix the flaky test in auth.spec.ts"
claude --cloud "Update the API documentation"
claude --cloud "Refactor the logger to use structured output"
```

`claude --cloud` 會以你目前的分支 clone 你的 GitHub remote，因此請先推送本機的 commit。在 VM 啟動期間，CLI 會顯示設定步驟的即時檢查清單，並將你輸入的內容排入佇列。

請將每項任務寫成一張獨立完整的工單，說明哪裡有問題、完成的樣子是什麼，以及如何證明。不穩定測試的提示詞就指明了它的證明方式：連續執行測試套件至少 30 次。該 session 執行了 40 次。

當這些任務屬於同一項較大的工作時，**[project](https://claude.com/blog/projects-redesigned)**（Pro 和 Max 的公開 beta）會執行一個協調者對話，為你啟動並追蹤雲端 session，接著依狀態將它們分組：進行中、等待你處理，以及可供審查。

### 2. 讓它證明修正有效

不穩定的測試是最能說明「需要反覆證明」的工作：你必須一次又一次執行測試套件，又不希望這個迴圈占用你正在工作的機器。在雲端，Claude 修補了快取，並用一個指令將整個測試套件執行了 40 次。

![不穩定測試 session 的 Bash 步驟：修補 src/cache.js 以快取進行中的 promise，接著以迴圈執行測試套件 40 次，輸出為 runs=40 fails=0。](https://claude.dev/media/6ce551ccd1a1cd64a0f9c0fb8b8116e1ca1e260a9f5de861de798e0fe578afe6.png)

*四十次執行，零次失敗：不穩定測試 session 的真實指令與輸出，在本機執行的 claude.ai/code 介面中重播。Claude 在一個步驟中修補了 src/cache.js，並以迴圈將完整測試套件執行 40 次。路徑顯示在 /home/user 底下。*

VM 不收運算費用，用的也不是你的 CPU，所以儘管要求徹底的證明。你可以將測試套件執行 200 次、在 50 個 commit 之間 bisect 找出回歸問題、執行緩慢的整合測試層，或是像文件 session 那樣啟動應用程式並用 curl 測試。

Claude 的每個回合仍會計入你的方案用量，但在單一指令內進行長時間測試的成本很低。[前景指令](https://code.claude.com/docs/en/cloud-environments)預設在 2 分鐘後逾時（最長 10 分鐘），之後會在背景繼續執行，最多再 30 分鐘。你可以在環境的變數中使用 `BASH_DEFAULT_TIMEOUT_MS` 和 `BASH_MAX_TIMEOUT_MS` 提高預設值。

### 3. 在桌前規劃，在雲端建置，在終端機收尾

對於較大的變更，請先在來回討論成本較低的地方敲定做法。以 plan 模式啟動 Claude，一起擬定計畫，提交計畫並推送。

```shell
claude --permission-mode plan
# ...agree on the plan, save it to docs/migration-plan.md, commit and push...
claude --cloud "Execute the migration plan in docs/migration-plan.md"
```

在雲端 session 建置期間，你的終端機可以用來處理其他工作。完成後，將 session 拉回本機，親手收尾。

```shell
claude --teleport            # pick a cloud session
claude --teleport <session-id>
```

Teleport 會檢查你是否位於同一個 repository、擷取該 session 的分支並 checkout，然後將整段對話載入你的終端機。你的工作目錄必須是乾淨的（它會詢問是否要 stash），而且該分支必須已經推送。在 Claude Code 內，`/teleport`（或 `/tp`）會開啟相同的選擇器，先輸入 `/tasks` 再按 `t` 也可以。Desktop 應用程式則提供反方向的操作，它的 **Open in** 選單可以將本機 session 送到雲端。

### 4. 用手機查看進度

Claude 應用程式中的 Code 分頁會連接到相同的 session。你可以從手機啟動任務、追蹤進度、調整方向、回答 Claude 提出的問題，或是要 Claude 監看某個 pull request。

手機很適合用來提出那些等你回到鍵盤前就會忘記的問題。我給了第四個 session 一個你會在手機上輸入的那種問題：tidepool 如何預測潮汐，以及在時間區間的邊緣可能會出什麼錯？它執行程式碼來檢查自己的答案，並找到一個真正的 bug。迴圈從未檢查第一個或最後一個取樣點，因此如果滿潮剛好落在區間的起點，API 就會漏掉它。

![手機寬度的 claude.ai/code 顯示 Claude 答案的開頭：predictTides 有兩個邊緣問題，已透過實際執行確認，並附有 How it works 段落。](https://claude.dev/media/b07f3e2a23b519b872849b868c7ff83d07521d5e36a4fd7e9d4c0b0fb4f0701f.png)

*從手機提出的問題：瀏覽器中以手機寬度顯示的 claude.ai/code（並非原生應用程式），在本機執行並重播第四個 session 的真實答案*

![答案的結尾：一張表格，列出各測站回報的滿潮與乾潮有多常出現等高的相鄰取樣點，以及建議的修正方式。](https://claude.dev/media/350260c5c66006b458f3f1512cf039933643e404080ac8aaa8c0451b23374d51.png)

*Claude 針對範例資料執行程式碼來檢查每項論點，且沒有更動任何檔案*

### 5. 將 CI 失敗和審查意見交給 Claude

在 repository 上安裝 Claude GitHub App 後，雲端 session 就能監看 pull request，並對發生的事件採取行動。在 claude.ai/code 的 session 中，從 CI 列開啟 **Auto-fix**。你也可以在終端機的 PR 分支上執行 `/autofix-pr`、要求行動應用程式監看該 PR，或是將 PR 網址貼到 session 中。

對於失敗的檢查和審查意見，Claude 會推送明確的修正，並說明它改了什麼。遇到任何模稜兩可或涉及架構的問題，它會詢問你。審查討論串中的回覆會以你的 GitHub 使用者名稱發布，並標示為 Claude Code。Claude 不會收到與 base 分支發生合併衝突的通知，因此請要求它 rebase。它的留言也可能觸發 Atlantis 之類由留言驅動的自動化流程。

### 6. 不必親自動手就能開始工作

**Routine**（research preview）是為了完成某項任務而儲存的一組資源，例如提示詞、repository、connector 和環境。每次執行都是一個由觸發條件啟動的雲端 session。觸發條件可以是排程（最頻繁為每小時一次）、對該 routine 專屬端點的 HTTP 呼叫，或是 GitHub 事件，例如開啟 pull request 或發布 release。你可以在 claude.ai/code/routines、Desktop 應用程式，或在 CLI 中使用 `/schedule` 建立 routine。Routine 執行時不會出現核准提示，並且預設會推送到以 `claude/` 為前綴的分支。

這裡還有兩個較小的工具可以幫上忙。你可以從任何已登入的機器（包括 CI 工作）將後續指示排入執行中的 session。

```shell
claude -p "The integration tier is green now; rebase on main and push" --cloud <session-id>
```

你也可以將預先填好的 session 加入書籤。像 `claude.ai/code?prompt=Triage+the+newest+issues&repositories=acme-labs/tidepool` 這樣的網址，會開啟 claude.ai/code，並已填入提示詞和 repository。

### 7. 執行你無法完全信任的程式碼

貢獻者的 pull request、新相依套件的安裝指令碼，或是你五分鐘前才 clone 的 repository，都可能執行你沒有讀過的程式碼。在你的筆電上，這些程式碼執行時，旁邊就是你的 SSH 金鑰、雲端 CLI 的登入 session 和瀏覽器設定檔。在雲端 session 中，它則是在用完即丟的 VM 裡執行，上述東西一概沒有，只有僅限該 session 的 GitHub 憑證，以及[你可以限縮的網路](https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents)。

若要以最嚴格的方式執行，請將環境的網路存取設為 **None**；也可以維持 **Trusted**，它允許存取套件 registry、GitHub 和主要的雲端 SDK 主機。即使設為 None，Claude Code 仍會向 Anthropic API 傳送請求，因此資料仍可能經由這條路徑離開 VM，而且 session 仍然可以推送到自己的分支。所有對外流量都會經過一個記錄主機名稱的代理。

## 順利連接 GitHub，不再卡關

如果你的第一個雲端 session 出了問題，最可能的原因就是 GitHub。大多數問題都源自雲端 session 需要兩種不同的 GitHub 權限。

- **使用 GitHub 登入**會讓 Claude 知道你是誰。
- 在帳號或組織上**安裝 Claude GitHub App**，則決定 Claude 能看到其中哪些私有 repository。

公開 repository 只需要第一項即可。私有 repository 則需要第二項，且必須安裝在擁有這些 repository 的帳號或組織上。如果你已連接 GitHub 卻找不到某個私有 repository，通常是因為擁有它的帳號或組織尚未安裝該 App。

| 你已連接的項目                             | 公開 repo    | 你的私有 repo                | 組織的私有 repo               | Auto-fix、GitHub 觸發條件、project  |
| ------------------------------------------ | ------------ | ---------------------------- | ----------------------------- | ----------------------------------- |
| 僅使用 GitHub 登入                         | 可           | 否                           | 否                            | 否                                  |
| ＋ 在個人帳號上安裝 App                    | 可           | 可                           | 否                            | 你的 repo                           |
| ＋ 在組織上安裝 App（由擁有者核准）        | 可           | 僅在你的帳號上也有安裝時     | 可                            | 組織的 repo                         |
| `/web-setup`（你的 `gh` token）            | 可           | 可                           | 你的 token 能存取的範圍       | 否，需要 App                        |

### 路徑 A：在瀏覽器中連接（建議）

在 [claude.ai/connect-github](https://claude.ai/connect-github) 連接你的 GitHub 帳號，接著在擁有你 repository 的帳號或組織上安裝 Claude GitHub App。如果是組織，通常需要由擁有者核准安裝。[快速入門](https://code.claude.com/docs/en/web-quickstart)會逐步說明每個步驟。

![Code with Claude anywhere 畫面，附有 Connect to GitHub 按鈕。](https://claude.dev/media/ff85ccc8f6a5ae3f2212014490ad5850c9bdb622908e85b8e33a8177cfc18942.png)

*步驟 1，使用 GitHub 登入。claude.ai/code 的新手引導畫面，在本機以範例資料執行；插圖中的 repository 名稱和 Research preview 標籤是產品本身圖像的一部分。*

![Connect your repositories 畫面，要求你在自己的 repository 上安裝 Claude GitHub App，附有 Skip 和 Connect repositories 按鈕。](https://claude.dev/media/84004dce66bdcb7f9b4529e584e715f5d6e3d3930409689ca48df28aac45e685.png)

*步驟 2，安裝 Claude GitHub App*

如果 GitHub 沒有將你導回 claude.ai/code，[claude.ai/connect-github](https://claude.ai/connect-github) 的連接頁面可以顯示一份簡短的檢查清單，列出常見原因。其中之一是單一登入（single sign-on）步驟，如果你略過它，組織的 repository 就會被隱藏。

![Didn't finish connecting 畫面，附有五項提示：登入正確的 GitHub 帳號、在單一登入步驟授權每個組織、如果看到 GitHub connection not completed 就重新開始、先連接自己的帳號，之後再讓擁有者核准組織存取權，或從終端機執行 /web-setup。](https://claude.dev/media/0855b55ac62191f9b92cd9f5f1d5ab2d8181b03eb155678dd859cc7c8f8722ed.png)

*如果 GitHub 沒有將你導回：產品本身針對 GitHub 連接中斷所提供的檢查清單，來自在本機執行的 claude.ai/code 介面中的快速設定新手引導流程*

Auto-fix、由 GitHub 觸發的 routine 和 project 也都依賴這個 App，因此即使你以其他方式連接，也請安裝它。

### 路徑 B：從終端機使用 /web-setup 連接

如果你已經在使用 `gh` CLI，請在 Claude Code 內執行 `/web-setup`，將你的 `gh` token 傳送到你的 Claude 帳號。之後無論是否安裝 App，session 都能存取該 token 可存取的任何 repository。操作說明請參閱[從終端機連接](https://code.claude.com/docs/en/web-quickstart#connect-from-your-terminal)。在 Team 和 Enterprise 方案中，必須先由擁有者開啟 [Quick setup](https://code.claude.com/docs/en/claude-code-on-the-web#quick-setup-for-team-and-enterprise)。

### 路徑 C：一次性任務可略過 GitHub

在沒有 GitHub remote 或未安裝 App 的 repository 中執行 `claude --cloud`，Claude Code 會上傳你 repository 的 bundle，而不是 clone 它。只有當你的 GitHub 連接對該 repository 具有推送權限時，session 才能將變更推送回去。文件中列出了 [bundle 包含和不包含的內容](https://code.claude.com/docs/en/claude-code-on-the-web#send-local-repositories-without-github)。

### 如果你管理 Team 或 Enterprise

擁有者有一份簡短的檢查清單：在 [claude.ai/admin-settings/connectors](https://claude.ai/admin-settings/connectors) 開啟 GitHub connector、在 [Claude Code 管理設定](https://claude.ai/admin-settings/claude-code)中允許雲端 session、在組織的 repository 上安裝 Claude GitHub App（或核准成員的請求），並決定是否開啟 [Quick setup](https://code.claude.com/docs/en/claude-code-on-the-web#quick-setup-for-team-and-enterprise)。使用 IP 允許清單或 GitHub Enterprise Server 的組織還有一個額外步驟。請參閱 [IP 允許清單](https://code.claude.com/docs/en/claude-code-on-the-web#limitations)和 [GitHub Enterprise Server](https://code.claude.com/docs/en/github-enterprise-server) 的文件。

### 如果還是無法運作

| 你看到的情況                                          | 原因                                                                                                          | 解決方式                                                                                                                                                                                              |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 選擇器中找不到某個私有 repository                     | 擁有它的帳號或組織尚未安裝 App，或 App 的 repository 存取範圍排除了它                                         | 在該處安裝 App，或在你的 GitHub 設定中將該 repository 加入 App 的 Repository access                                                                                                                   |
| 出現錯誤訊息，表示你必須是組織擁有者才能連結該組織    | 組織封鎖了成員資格檢查，通常是因為有待處理的 App 權限請求、IP 允許清單，或 SAML 單一登入                      | 由擁有者在組織的 GitHub App 設定中接受待處理的權限請求、為已安裝的 GitHub App 開啟 IP 允許清單繼承，或（在 SAML 下）授予 Claude 該組織的存取權                                                        |
| 剛連接完成，卻找不到某個組織的 repository             | 該組織使用 SAML 單一登入，而其授權步驟被略過了                                                                | 在 GitHub 的「Single sign-on to your organizations」步驟中，先點選每個組織旁的 **Authorize** 再繼續。如果你已經略過，請在 GitHub 設定中為該組織授權 Claude，然後重新連接                              |
| 每個雲端 session 都因驗證錯誤而失敗                   | 你的 Claude 組織使用 IP 允許清單                                                                              | 請支援團隊將 Anthropic 託管的服務設為例外                                                                                                                                                             |

其他問題請參閱文件中的[疑難排解](https://code.claude.com/docs/en/claude-code-on-the-web#troubleshooting)，包括[連接 GitHub 後沒有出現任何 repository](https://code.claude.com/docs/en/web-quickstart#no-repositories-appear-after-connecting-github)。若要完全中斷 GitHub 連接，請使用 claude.ai/customize/connectors。

## 提供 session 檢查自身工作所需的一切

能夠執行測試的 session，會在交回工作之前先自行檢查。少了這一點，你審查的就是沒有人執行過的變更。本指南示範的價值，大多來自 Claude 實際執行各種東西：將測試套件執行 40 次、啟動伺服器並執行 curl、在區間邊緣計算潮汐。只要花十分鐘設定環境，就能讓 Claude 有辦法執行這些檢查。

![Add cloud environment 對話框，名稱為 tidepool、網路存取為 Trusted、LOG\_LEVEL=debug，以及一個使用 apt-get 安裝 shellcheck 的設定指令碼。](https://claude.dev/media/aba93ba97b08d40ee9705338d22e861ed592cc8a7e32b8ddd715b6545b3c4fcd.png)

*在 claude.ai/code 介面中新增雲端環境，於本機以範例值執行：名稱、網路存取層級、.env 格式的變數，以及設定指令碼*

- **從 Default 環境開始。** 它使用 Trusted 網路存取、沒有變數，也沒有設定指令碼，對大多數 JavaScript、Python、Go 和 Rust repository 來說已經足夠。
- **用設定指令碼處理機器層面的設定。** 它會在 Claude Code 啟動前以 root 身分執行，因此可以使用 `apt install`。它必須以 0 結束，否則 session 不會啟動；也應該在大約五分鐘內完成，環境才能被快取。之後，新的 session 會從磁碟上已有你所需工具的快照啟動。當你變更指令碼或允許的主機時，快取就會重建，此外大約每七天也會重建一次。
- **用 [SessionStart hook](https://claude.com/resources/articles/how-to-configure-hooks) 處理專案層面的設定。** 將 `npm install` 和類似步驟放進 repository 的 `.claude/settings.json` 中的 hook，讓它們在本機和雲端以相同方式執行。如果某個步驟只應在雲端執行，請檢查 `CLAUDE_CODE_REMOTE`。Repository hook 會在單一 repository 的 session 中載入。
- **每個 session 都要啟動服務。** 快取儲存的是檔案，執行中的處理程序不會保留下來。請要求 Claude 執行 `service postgresql start`，或在 SessionStart hook 中執行。
- **選擇可行的最小網路層級。** Trusted 涵蓋常見的 registry。使用 Custom 加入私有 registry，只有在任務需要開放的網際網路時才使用 Full。變更會在大約一分鐘內套用到執行中的 session。
- **不要將機密資訊放進共用變數。** 任何使用該環境的人都看得到環境變數。在 Pro 和 Max 上，環境的 API credentials 會在 VM 外，將金鑰附加到傳送至你指定主機的請求，因此金鑰永遠不會出現在變數中。
- **將指令寫進 CLAUDE.md。** 你個人的 `~/.claude` 不會傳到雲端 VM。如果 Claude 需要知道如何執行整合測試，就必須由 repository 來說明。

## 值得養成的習慣

- **一項任務，一個 session。** 小而獨立的 session 更容易審查，捨棄時的成本也更低。
- **要求提供證據。** 指明能證明任務完成的指令，並在看 diff 之前先閱讀 Claude 的摘要。
- **執行 `claude --cloud` 前先推送。** VM 是從 GitHub clone 的，因此未推送的 commit 不會傳到那裡。
- **長時間任務要邊做邊 commit。** 閒置的 VM 可能會被回收。
- **在 diff 檢視中審查。** 行內留言會彙整到你的下一則訊息中，而 **Create PR** 可以開啟正式 PR、草稿，或 GitHub 的撰寫頁面。
- **在 Claude 工作時調整方向。** 你在 Claude 工作時傳送的訊息會排入佇列，而且你可以收回已排入佇列的訊息。
- **分享 session。** 在 Team 和 Enterprise 上，將 session 的可見範圍設為 Team，審查者就能閱讀變更是如何完成的。來自雲端 session 的 commit 會帶有 `Claude-Session` trailer，可連回對話紀錄。
- **留意你的用量額度。** 平行的 session 會同時消耗你方案的額度，因此五個 session 的消耗速度大約是一個的五倍。Routine 有自己的每小時上限，而 [project](https://code.claude.com/docs/en/claude-projects) 每天最多可以啟動 200 個新討論串。

## 常見問題

**誰可以使用雲端 session？** Pro、Max 和 Team 方案，以及擁有 premium 席次或 Chat + Claude Code 席次的 Enterprise 使用者，並以 claude.ai 帳號登入。使用 Console API 金鑰或第三方供應商時無法使用。請參閱[雲端 session 文件](https://code.claude.com/docs/en/claude-code-on-the-web)。

**我的資料會到哪裡去？** Anthropic 會儲存 session 的對話紀錄，保留多久取決於你的方案和模型改進設定。VM 會在閒置後被回收，刪除 session 則會移除其資料。請參閱[資料使用](https://code.claude.com/docs/en/data-usage)和[安全性](https://code.claude.com/docs/en/security)。

**Claude 會用我的雲端 session 資料進行訓練嗎？** 雲端 session 遵循與 Claude Code 其他功能相同的政策。在 Team、Enterprise 和 API 上，除非你的組織選擇加入，否則 Anthropic 不會使用你的程式碼或提示詞訓練模型。在 Free、Pro 和 Max 上，則取決於你的[模型改進設定](https://claude.ai/settings/data-privacy-controls)。請參閱[資料使用](https://code.claude.com/docs/en/data-usage)。

**它能處理我的大型 repository 嗎？** VM 大約有 4 個 vCPU、16 GB RAM 和 30 GB 磁碟空間。請將繁重的安裝作業放進[設定指令碼](https://code.claude.com/docs/en/cloud-environments#setup-scripts)，讓它們只執行一次，並保存到快取的快照中。

**GitLab 或 Bitbucket 呢？** `claude --cloud` 可以從任何 git repository 上傳 bundle，但 session 無法將變更推送回這些主機。Team 和 Enterprise 支援 [GitHub Enterprise Server](https://code.claude.com/docs/en/github-enterprise-server)。請參閱[平台限制](https://code.claude.com/docs/en/claude-code-on-the-web#limitations)。

**平行分支發生衝突時會怎樣？** 各個 session 並不知道彼此的存在。請先合併一個分支，然後[向下一個 session 傳送後續指示](https://code.claude.com/docs/en/claude-code-on-the-web#send-follow-ups-from-the-cli)，例如 `claude -p "rebase on main and fix any conflicts" --cloud <session-id>`。

**我會失去本機的工具嗎？** 使用者層級的設定不會一起帶過去，因此請將團隊需要的內容移到 repository 中：將 skills 和 commands 提交到 `.claude/` 底下、將專案範圍的 MCP 伺服器加入 `.mcp.json`，並在 `CLAUDE.md` 中記載測試指令。[雲端 session 中的設定](https://code.claude.com/docs/en/settings#settings-in-cloud-sessions)列出了每個 session 會讀取的內容。

## 五分鐘內開始使用

設定大約需要五分鐘。之後，你就可以交辦任務、闔上筆電，回來時就有一個可供審查的分支。

1. 開啟 claude.ai/code，或在 Claude Code 中執行 `/login`，以你的 claude.ai 帳號登入。
2. 連接 GitHub，並在你的 repository 所在之處安裝 Claude GitHub App。
3. 選擇 repository 和 Default 環境。
4. 從你的待辦清單中挑一項任務交給 Claude，並附上能證明任務完成的指令。
5. 關閉分頁。稍後用手機查看進度，然後在 claude.ai/code 審查 diff 並建立 pull request。
