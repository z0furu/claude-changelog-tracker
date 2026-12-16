# 使用 Claude Code 交付程式碼的實用指南

開啟 pull request 之後，用 /ship 把後續工作交給 Claude Code。本文說明如何調整成符合你偏好的設定，讓你維持心流。

- 作者：Addy Osmani（Member of Technical Staff）
- 發布日期：2026-11-24
- 網址：<https://claude.dev/blog/the-work-after-you-open-a-pr/>

---

開啟 pull request 之後，通常還有一堆後續工作要處理：

- CI 失敗
- 審查回來，附帶六則留言
- main 的合併造成衝突

這些都是很小的任務，但每一件都會打斷你正在專注的工作。

在 Claude Code 團隊，這些後續工作通常由 agent 來做。舉例來說，它可以接手處理審查者發現的問題，等作者回來時，PR 已經更新過一輪了。

就我的經驗，這是一種更有生產力、也更愉快的寫程式方式。它把情境切換降到最低，讓我維持在心流狀態。

我們曾在[這裡](https://claude.dev/blog/solving-code-review-at-anthropic/)談過 Claude Code 團隊的程式碼審查流程，也在[這裡](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)談過其底層的驗證流程。**這篇文章要談的是如何把你自己的儲存庫設定成能這樣運作**，會用到我們最近隨著 [Claude Ship 發布](https://claude.com/resources/articles/introducing-claude-ship)新增的一些功能。

本文適合團隊使用 GitHub、但自己沒有管理員權限的開發者或技術主管。你現在就可以自己執行幾個指令開始，並把學到的東西存成儲存庫裡的檔案，供團隊審查。只有當團隊希望 agent 在團隊的 PR 上自動執行這些工作時，才需要管理員介入。

你仍然是這個流程的架構師，由你定義要打造什麼、如何打造，以及合併的門檻是什麼。

## PR 之後的流程

開啟 PR 之後，你會想要找出問題、處理問題，並對這項變更能否合併做出最終決定。

Claude Ship 是負責這些工作的三個 agent：Code Review、PR Steward（beta）與 Claude Approvals（beta）。Code Review 已正式推出，另外兩個仍在 beta 階段。`/ship` 則是你自己在 Claude Code 中執行的指令，可以在自己的 pull request 上試用 Claude Ship。它隨附於最新版的 Claude Code，即使管理員尚未啟用任何一個 agent 也能使用。前兩個步驟現在就可以部分自動化。最後一步則是一項決策，由你在分支保護規則，以及（如果團隊採用的話）政策檔案中設定。以下是搭配 Claude Ship 三個 agent 的分工方式：

| 你希望 Claude 做的事                  | 執行           | 執行位置                                   |
| ------------------------------------- | -------------- | ------------------------------------------ |
| 在其他人查看之前先找出 bug            | `/code-review` | 你的 session                               |
| 開啟 PR、審查它，並持續處理後續的回饋 | `/ship`        | 你的 session                               |
| 照看你已經開啟的 PR                   | `/steward`     | 你的 session                               |
| 在整個團隊的 PR 上自動執行這些工作    | Claude Ship    | 預設在 Anthropic 的雲端，由你的團隊設定    |

## 在你自己的 PR 上

### 今天就從 `/code-review` 開始

如果你只打算採用這篇文章中的一件事，那就在推送分支之前先審查它。在這裡抓到的 bug，比較不會在之後變成審查留言或失敗的檢查，把你從下一個任務中拉走。在 Claude Code 的提示字元輸入這個指令：

```text
/code-review
```

它會審查你分支上的 commit 與尚未提交的變更，找出正確性方面的 bug。以下幾種變化用法值得記住：

```text
/code-review high 1234       # review PR 1234 at high effort
/code-review --fix           # apply the findings to your working tree
/code-review --comment 1234  # post the findings on the PR
/code-review ultra           # run a deeper review in the cloud
```

effort 的範圍從 low 到 max。設為 low 時，你只會看到審查最有把握的發現。調得越高，看到的就越多，其中也包括一些它較沒把握的發現。Claude 會記住你上次使用的等級，所以如果風險程度改變了，請重新設定。

幾點注意事項：

- 使用 ultra 設定時要特別留意：它在雲端執行、需要登入 claude.ai，而且可能會在你的方案之外另行計費。試用之前請先閱讀 [ultrareview 文件](https://code.claude.com/docs/en/ultrareview)。
- 背景審查期間由 `--fix` 所做的編輯，可能不會被 `/rewind` 捕捉到。如果你想要能輕鬆還原，請先 commit。
- 本機的 `/code-review` 會讀取你的 `CLAUDE.md` 檔案，但不會讀取 `REVIEW.md`。這一點稍後會很重要。

你應該做的第一件事，是執行幾次 `/code-review`，了解它能抓到什麼，以及會在哪些地方判斷錯誤。這些資訊稍後會派上用場。

### 在下一個 PR 執行 `/ship`

準備好之後，輸入：

```text
/ship
```

如果你的分支還沒有 PR，`/ship` 會：

1. 提交你尚未提交的變更。它的行為等同於你執行了 `git add -A`，因此會遵守你的 `.gitignore`。必要時它會建立分支，並利用你的 session 來撰寫 commit 訊息。commit 之前會先通知你，你可以按 Esc 中止。
2. 以你的身分推送並建立 PR。
3. 使用 `/code-review` 執行程式碼審查，除非該 commit 已經由 Code Review 審查過。如果程式碼審查回報了任何問題，它會替你修正它判斷為成立的問題。
4. 監看 PR，最長七天。它會處理失敗的檢查、衝突與審查留言，並在 PR 合併或關閉時結束。

第一步中，`/ship` 會像你執行了 `git add -A` 一樣提交尚未提交的變更，這有時會讓人措手不及，所以執行 `/ship` 之前務必先執行 `git status`。

如果變更涉及檔名看起來像機密資訊的檔案，或是設定規則的檔案，例如 `CLAUDE.md`、`REVIEW.md`，或 `.claude/` 與 `.github/` 目錄中的任何內容，這個指令不會提交這些變更。你需要事先手動提交。

此外，如果你在公開儲存庫中工作，這個指令不會替你提交任何變更。你需要先手動提交所有尚未提交的變更才能繼續；如果 PR 已經存在，它也不會包含你尚未提交的變更。

**選用：指定 effort 等級、PR 或 bot**

```text
/ship high            # run at high effort
/ship 41              # work on pull request #41
/ship +my-lint-bot    # also read comments from my-lint-bot
/ship stop            # end the watch
```

這個指令預設會讀取你、具有寫入權限的人，以及 Claude GitHub App 的留言。你可以用 `+name` 的形式指定其他 bot。如果該 bot 留言，其內容會被視為一項需要對照程式碼查證的主張。

#### 讓 Claude 監看 PR

Claude 會以你的身分、在你的機器上監看 PR，並使用你的額度。闔上筆電就會停止監看，所以請保持 session 開啟、機器不休眠。你也需要登入 GitHub CLI（先執行 `gh auth login`），而且它只會監看由你開啟的 PR。

在 [auto mode](https://code.claude.com/docs/en/permission-modes) 以外的模式下，[監看](https://code.claude.com/docs/en/ship-command#what-claude-does-during-a-watch)會在每次出現提示時停下來，等你回應。在 bypass-permissions 模式下則不會監看。請注意，在 Windows 上，`/ship` 會開啟 PR 並進行審查，但不會啟動監看。

請確保監看有自己的 checkout。你需要讓該分支維持在 checkout 狀態。如果你打算直接投入下一個任務，請務必讓其中一項工作使用獨立的 worktree。

如果監看無法啟動，Claude 會說明原因，但仍會審查 PR。例如，如果你儲存庫的 `.claude/settings.json` 中有針對 Bash 的 `PreToolUse` 或 `PermissionRequest` hook，就無法執行監看。

此外，監看會在你離開時消耗模型回合，因此會計入你的方案用量或 API 帳單。第一次使用時，最好待在機器附近，確認用量符合你的預期。

#### 只在你信任的儲存庫上執行監看

監看會在必要時將基底分支合併到你的分支，然後執行測試之類的指令。換句話說，任何能夠將變更送進基底分支的人，都能在監看期間於你的機器上執行指令。**只有在你信任所有能將變更送進基底分支的人時，才在本機對該儲存庫執行監看。**

Claude 被指示絕不合併 PR，而 Claude Code 也會限制它在無人看管的回合中可執行的 gh 與 git 指令，防止直接合併或 force-push。監看自身的 commit 也會排除設定規則的檔案：`.github/`、`CODEOWNERS`、`CLAUDE.md`、`.claude/`、git hooks 等。

然而，這無法防範所有途徑。例如，測試指令碼同樣是以你的憑證執行；而如果你在某個回合中輸入訊息，該回合的限制就會解除。此外，如果啟用了 auto-merge，監看所做的修正可能最終正是讓 GitHub 得以合併的原因。

再者，Claude 在監看期間所做的 commit 與 push 不受你儲存庫中的 git hooks 影響，因此請確保所有必要的檢查都已加入 CI 與分支規則。

若要查看監看的完整條款，請在第一次使用前於產品中執行 `/ship terms`。

### 用 `/steward` 處理既有的 PR

許多 PR 並不需要再審查一次，而是需要有人照看它們直到合併。如果你有這樣的 PR，請 checkout 該分支並執行：

```text
/steward 41
```

它只會執行 `/ship` 的監看部分。它會監看你開啟的 PR，並做修正失敗的檢查、解決衝突、處理留言等工作，而不會先進行審查。

如果你沒有指定 PR 編號，它會監看目前分支的 PR。它同樣接受 `+name` 形式的 bot，前述的注意事項也同樣適用。

不過，如果 PR 已經標上 Steward 標籤，它就不會執行本機監看。而如果無法執行監看，`/steward` 就不會做任何事。

如果你想停止監看，可以使用 `/steward stop` 或 `/ship stop`。由於一個 session 一次只能執行一個監看，啟動新的監看會終止前一個。

不要把 `/steward` 和 PR Steward 搞混。後者是團隊服務，由管理員啟用後以 `claude[bot]` 的身分執行。`/steward` 指令則是以你的身分，在你的 session 中執行。

檢查呈現紅燈的 PR 是很好的起點。陷入衝突迴圈的 PR 也是不錯的對象。反過來說，正處於設計爭論中的 PR 就不適合，因為那是該由你來解決的爭論。

### Claude 會把較重大的決定上報給你

在監看過程中，Claude 被指示只做小幅變更，並將較大的變更往上呈報。例如：

- 要求重新設計某個東西，像是新的 API 或更大的範圍
- 它無法解決的安全性問題

針對同一個問題，它最多也只會推送 3 次，之後便會回報嘗試過的解法。

這大致等同於我們在[驗證那篇部落格文章](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)中的主張：如果我們反覆執行同一項檢查，而它在三輪之後仍然失敗，那麼做法很可能就是錯的。

到了這個地步，它會上報給程式碼的作者。

## 在你的儲存庫中

累積了幾個 PR 的經驗後，你會開始注意到一些模式。例如：

- 同一位審查者提出同樣的留言
- 某項 Claude 每次都得自己摸索的設定說明
- 某個不穩定（flaky）的檢查

你可以開始為團隊把這些寫下來，依據需要讀取的工具，放進以下幾個檔案之一：

| 一再重複的事情             | 放進                              | 由誰讀取                                                        |
| -------------------------- | --------------------------------- | --------------------------------------------------------------- |
| 程式碼應遵循的慣例         | `CLAUDE.md`                       | Claude Code、本機 `/code-review`、Code Review 與 PR Steward     |
| 關於 PR 如何審查的規則     | `REVIEW.md`                       | Code Review 與 PR Steward，不含本機 `/code-review`              |
| 如何啟動並實際操作應用程式 | `.claude/skills/verify/SKILL.md`  | Claude Code（驗證變更時）                                       |
| 這裡的 PR 應如何照看       | `.claude/skills/steward/SKILL.md` | `/ship`、`/steward` 與 PR Steward                               |

### 重複的留言變成審查規則

假設有同事兩度要求你確認新的查詢包含租戶（tenant）檢查。如果你使用本機審查，可以把這點寫進 `CLAUDE.md`，因為 `/ship` 使用 `/code-review` 進行審查。如果你的儲存庫已啟用 Code Review，則可以在根目錄的 `REVIEW.md` 中撰寫僅供審查使用的規則：

```markdown
# Review instructions

## What Important means here
Wrong results, leaked data or anything that blocks a rollback.
Style and naming are Nit at most.

## Always check
- Database queries are scoped to the caller's tenant.
- New API routes have an integration test.

## Keep it quiet
- Report at most five Nits.
- Skip generated files and lockfiles.
- Behavior claims need a file and line.
```

Code Review 不會讀取正在受審的 PR 中的 `REVIEW.md` 檔案。此外，有些指示（例如排除路徑與限制 nit 數量）只有在預設分支受到保護時才會遵守。

並非每則留言都該升級為規則。在我們團隊有一項原則：一個模式必須在至少 2 個 PR 中重複出現，才會考慮列為規則，接著由一個人核准加入該規則的 PR。這是個值得採用的門檻。你也應該視需要刪除規則。

### 重複的設定變成 verify skill

如果你發現自己一直在告訴 Claude 如何啟動應用程式、如何前往特定頁面，就應該乾脆把它寫下來。建立 `.claude/skills/verify/SKILL.md`，可以放在根目錄，也可以放在該程式碼所在的目錄。

```markdown
---
name: verify
description: Run the web app and exercise a change end to end. Use before committing.
---

1. Start the stack with npm run dev:stack.
2. Wait for /healthz on port 3000 to return 200.
3. Sign in with the seeded test account.
4. Exercise the changed flow in the browser and take a screenshot.
5. Report the steps you ran and what you saw. Don't report success without them.
```

請務必依你的情況修改其中的指令。

讓 Claude 執行幾次，並修正任何不穩定的行為。人們會忽略自己不信任的驗證。

### 重複的 PR 維護工作變成 steward 規則

這一項很容易被忽略。本機監看會從你的工作目錄讀取 `.claude/skills/steward/SKILL.md` 檔案。

在 Anthropic 雲端執行的 PR Steward，則會從預設分支讀取它。

```markdown
---
name: steward
description: House rules for looking after PRs in this repository
user-invocable: false
disable-model-invocation: true
---

- Regenerate the lockfile with npm install; don't edit it by hand.
- `e2e-nightly` is flaky. Re-run it once before looking for a cause.
- Run npm test and npm run lint before pushing a fix.
- Leave comments about API design to the author.
```

在上面的範例中，那兩項設定讓它不會出現在 / 選單中，也不會列入 Claude 自行挑選的 skill。

steward 檔案無法改變監看的限制。不過，任何能合併到該儲存庫的人都可以編輯這個檔案，因此請像審查 CI 變更一樣，仔細審查對它的變更。

如果你的團隊之後啟用 PR Steward，這些準則一旦進入預設分支，就會在 Anthropic 的雲端套用。

## 在整個團隊的 PR 上

### 將 PR 之後的流程標準化

在自己的幾個 PR 上執行過 `/ship` 之後，你就會清楚 Claude Ship 能在整個團隊的 PR 上做些什麼。本文其餘部分是為了你與管理員的那場對話而寫：該要求什麼，以及如何安全地推行。

要[開始使用](https://code.claude.com/docs/en/claude-ship#who-can-use-claude-ship)，你需要向管理員爭取一個儲存庫、幾位自願者，以及一段有限的時間，在你們自己的 pull request 上測試 Claude Ship。

1. **事先就預算限制達成共識。**
2. **保護儲存庫的預設分支。** 儲存庫管理員可以設定這項要求，確保任何更新都需要透過 PR，且最新一次推送必須獲得核准，同時確保 Claude GitHub App 不在略過（bypass）清單上。
3. **為這個儲存庫啟用 Code Review。** Owner（你的 Claude 組織中的管理員角色）可以啟用 Code Review。
4. **以 Manual 模式啟用 PR Steward。** 同一位 Owner 可以啟用 PR Steward，讓它在具有寫入權限的使用者留言 `@claude steward` 時啟動，或在作者選擇加入後自動啟動。留言 `@claude stop` 即可停止 Steward。
5. **建立 observe 模式的核准政策。** 這個檔案和其他檔案一樣，你可以在自己的 PR 中建立它；但由於合併這個檔案會為該儲存庫啟用 Approvals，請先徵得 Owner 同意。

PR Steward 的設計是不會核准或合併 pull request，因此請務必使用分支保護，要求在合併前取得你想要的核准。

PR Steward 會讀取審查者的留言，並據此執行某些動作。和任何解析文字的 agent 一樣，它可能被人們所說的話欺騙。請務必只在協作者可信任的儲存庫中使用它，並檢查 PR Steward 針對不受信任使用者的留言所做的變更。

### 設定你的第一份核准政策

在核准政策方面，Claude Approvals 會讀取預設分支上的 `.claude/approvals.yml` 檔案。一份簡單的初始政策可以是：

```yaml
# .claude/approvals.yml
version: 1
mode: observe
rules:
  - purpose: "A change takes two people."
    paths: ["**"]
    verdict: { claude: comments, seats: 2 }
    advisory: [claude/code_review]
  - purpose: "A change to the review rules takes two people."
    paths: ["**/.claude/**", "**/REVIEW.md", "**/CLAUDE.md", "**/CODEOWNERS", ".github/**"]
    nested: inherit
    verdict: { claude: comments, seats: 2 }
```

`seats` 是必須核准的人數，而作者可以占其中一個席位。

有一點需要留意。監看合併基底分支之後，最新的 commit 會是一個 merge commit，此時沒有人占用它的作者席位，因此 PR 作者應該留言 `@claude approve`。

當規則的 verdict 為 `claude: comments` 時，Claude 不會核准。如果有多條規則相符，則以最嚴格的為準。在 observe 模式下，檢查只會告訴你它原本會做出什麼決定，Claude 不會核准任何東西。

不要刪掉 advisory 那一行。一旦政策檔案進入預設分支，Code Review 就只會在 PR 符合有指名它的規則時自動啟動。少了那一行，你的自動審查就會直接停止。advisory 審查不會改變 verdict，並且會依照你現有的設定執行。指名 Code Review 的政策可能會啟動需計費的審查，即使在 Code Review 已關閉的地方也一樣。

如果你想看看在哪些地方，通過 Claude 審查可以降低某個路徑的要求，請把 advisory 那一行換成 override，並相應更新規則的 purpose，例如「When Claude's review passes, one is enough and Claude approves.」（當 Claude 的審查通過時，一個人就足夠，且 Claude 會核准。）

```yaml
    override:
      - { if: "claude/code_review = pass", verdict: { claude: approves, seats: 1 } }
```

這個 override 也指名了 Code Review，因此那些 pull request 仍會獲得自動審查。當審查通過時，override 會把規則的決定換成一個席位加上 Claude 的核准。作者可以填補那一個席位，因此檢查現在可能會回報 Claude 原本會核准。但 pull request 中的文字可能左右 Claude 的審查，一旦發生這種情況，這個 override 就會降低該 pull request 所需的條件。

如果有些路徑必須永遠由人把關，請把它們放進沒有 override 的規則中（見下一節的步驟 1）。合併之前，請先告知預算負責人。**以這種方式使用 Claude 審查的政策會開始產生 Code Review 費用，即使在 observe 模式下也是如此。** 不論你的 Code Review 設定為何，每次推送都可能計費。

你也可以建立自己的分類器，用來回答「這個 PR 是否與遷移有關？」之類的問題。[自訂分類器](https://code.claude.com/docs/en/approvals-classifiers#add-a-custom-classifier)放在預設分支的 `.claude/classifiers/<name>/def.yml`，而且每次執行都會計費，即使在 observe 模式下也一樣。一開始請先專注在路徑與 Code Review 的結果上。

### 監控並過渡到強制執行

我們團隊在[自家內部的 commit 關卡](https://claude.dev/blog/our-prs-doubled-every-45-days/)上，也採用與 observe 模式相同的流程。它會在 observe 模式下記錄原本會做出的決定，讓我們能在將其設為強制之前先分析誤判。你會在 Claude Approvals 檢查與相關留言中看到這些決定。

請記住，只有真正去監控，observe 模式才有價值。上線一到兩週後，回頭檢視已合併的 PR，看看這些決定與審查者的實際行為相比如何。

前兩列在你加入 override 之後才適用。

| 政策的判定 | 你的審查者             | 該怎麼做                                                                         |
| ---------- | ---------------------- | -------------------------------------------------------------------------------- |
| 會核准     | 核准，沒有補充意見     | 保留規則                                                                         |
| 會核准     | 要求修改               | 新增一條需要人核准的路徑規則；如果審查本來就應該抓到，則修正 `REVIEW.md`         |
| 需要兩個人 | 每次都是看一眼就核准   | 看過足夠多的案例後，考慮縮小規則範圍                                             |
| 需要兩個人 | 提出了實質的問題       | 保留規則                                                                         |

挑幾個 PR 實例逐一檢視。換作是你會怎麼決定？是哪條規則做出這個決定？你會改變什麼？請把最多的注意力放在第二列，並在放寬任何規則之前先修正這些問題。

在強制執行之前有件事要知道：Claude 的核准在 GitHub 上會算作真正的核准。如果某個 ruleset 只需要一個核准，光靠 Claude 的核准可能就足夠了。因此，請把你的政策與分支規則放在一起檢視。

如果你使用 auto-merge，又有只靠作者就能滿足的政策（例如上述的 override），就可能出現沒有任何人動手，PR 便已合併的情況。請針對每個路徑明確決定這樣是否可以接受，並寫下來。

接著依照以下順序收緊管控：

1. 對於永遠需要第二雙眼睛把關的路徑，使用沒有 if 或 override 的規則。任何分類器結果都無法覆寫它，而 `nested: inherit` 會將它帶入擁有自己政策的子目錄。

   ```yaml
     - purpose: "Auth, billing and CI take a person who isn't an author."
       paths: ["src/auth/**", "src/billing/**", ".github/**"]
       nested: inherit
       verdict:
         claude: comments
         seats: [{ count: 1, from: [humans, "!pr/authors"] }]
   ```

2. 移除 `mode: observe` 並合併。現在，只要規則指明由 Claude 核准的地方，Claude 就可以核准。

3. 大約五分鐘後，在開啟中的 PR 上留言 `@claude approvals rerun`，以清除所有過時的結果。重新執行可能會再次產生分類器費用。

4. 請儲存庫管理員將 Claude Approvals 檢查設為必要，並選擇 Claude app 作為其來源。在此之前，無論檢查結果為何，你的 PR 都可能被合併。

Claude Ship 與本機指令都使用 AI，可能會漏掉 bug、安全性問題與其他問題，因此請保留你現有的所有測試、掃描工具與審查者。

## 本週可以嘗試的事

我想清楚說明，對 Claude Code 團隊而言，呼叫 agent 的人要為變更負責，就如同那些內容是他們親手輸入的一樣。

你的團隊仍應為 PR 的範圍、設計、佐證，以及何時可以合併的規則負責。記住這些原則後，你可以從以下幾點著手：

1. **今天：** 在你目前的分支上執行 `/code-review`。記下它判斷錯誤與遺漏的地方。
2. **下一個 PR：** 在你信任所有可合併者的儲存庫中試用 `/ship`，並留在旁邊觀察。在另一個終端機與 git checkout 中，對既有的 PR 試用 `/steward`。
3. **週五之前：** 建立一個小型 PR，把你最常重複的規則寫進 `CLAUDE.md`、`REVIEW.md` 或某個 skill。請自己動手 commit，因為 `/ship` 不會提交規則檔案。將這個 PR 與 observe 模式的範例政策分享給團隊。

如果你這麼做了，我很想知道哪個規則檔案的影響最大，以及你選擇繼續親自處理哪些任務。
