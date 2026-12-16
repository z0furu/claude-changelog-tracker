# 打造有效的 Agent 自動化

參考實作逐步解說與常見失敗模式

- 作者：Lance Martin 與 CJ Avilla（Member of Technical Staff）
- 發布日期：2026-10-08
- 網址：<https://claude.dev/blog/building-effective-agent-automations/>

---

隨著 AI 加快我們的工作步調，要跟上進度也變得越來越難。在 Anthropic，我們經常使用[簡單的 agent 自動化](https://claude.com/resources/articles/how-an-anthropic-japan-business-development-representative-runs-his-day)來幫忙。它們通常[按排程執行](https://claude.com/resources/articles/whats-new-in-claude-managed-agents)，在背景蒐集脈絡，並主動告訴我們需要知道的事。但要打造有效的 agent 自動化並不容易：它們可能在沒有人察覺的情況下失去對某個來源的存取權，或是沒有遵循我們的偏好。

我們使用 [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview)（beta）打造了一個參考實作，它會按排程讀取自訂來源（例如 Slack 和 GitHub repo）、追蹤自上次執行以來的變動，並發布你需要知道的內容（例如發到 Slack）。在本文中，我們會逐步解說每個步驟、分享參考實作，並提供一個可在 [Claude Code](https://claude.com/product/claude-code) 中執行的指令，替你設定好這個 agent。

## 取得程式碼

參考實作在[這裡](https://github.com/anthropics/claude-quickstarts/tree/main/managed-agents/daily-brief)。若想要互動式的逐步引導，請在 Claude Code 中執行下方指令。`claude-api` skill 可以依照本文的指引協助你設定 agent：

```prompt
/claude-api managed-agents-onboard https://claude.dev/blog/building-effective-agent-automations/
```

要使用這個參考實作，你需要一個 Slack app（[從 manifest 建立](https://api.slack.com/apps?new_app=1\&manifest_yaml=display_information%3A%0A%20%20name%3A%20Daily%20brief%0A%20%20description%3A%20Posts%20one%20short%20brief%20each%20weekday%20morning.%0Afeatures%3A%0A%20%20bot_user%3A%0A%20%20%20%20display_name%3A%20Daily%20brief%0A%20%20%20%20always_online%3A%20false%0A%20%20app_home%3A%0A%20%20%20%20home_tab_enabled%3A%20false%0A%20%20%20%20messages_tab_enabled%3A%20true%0A%20%20%20%20messages_tab_read_only_enabled%3A%20true%0Aoauth_config%3A%0A%20%20scopes%3A%0A%20%20%20%20bot%3A%0A%20%20%20%20%20%20-%20channels%3Ahistory%0A%20%20%20%20%20%20-%20chat%3Awrite%0Asettings%3A%0A%20%20org_deploy_enabled%3A%20false%0A%20%20socket_mode_enabled%3A%20false%0A%20%20token_rotation_enabled%3A%20false%0A)）以及一個 [GitHub token](https://github.com/settings/personal-access-tokens/new)。我們提供的檔案（如下所示）是 Claude API 資源的設定，包括 agent、它的環境、memory store、vault 與 deployment。

```text
daily-brief/
├── agent.md                        模型、工具、指示
├── deployment.md                   排程、時區、預算、輸入訊息
├── environment.yaml                網路允許清單
├── memory_store_preferences.yaml   使用者偏好
├── memory_store_state.yaml         agent 的書籤、帳本、筆記與執行紀錄
├── vault.yaml                      存放憑證的 vault
├── claude-lock.json                資源 ID，由 ant apply 寫入
└── slack/manifest.yaml             一個 bot app
```

[`ant apply`](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/apply) 是 ant CLI 中的一個指令，它會讀取這些檔案，在你的 Claude API workspace（平台儲存並執行這些資源的地方）中建立資源，並將 ID 記錄到 `claude-lock.json`。

我們會在以下各節使用這個指令。設定完成後，自動化會按排程在 Anthropic 的基礎設施上執行，因此[你的電腦上不需要一直開著任何程式](https://claude.dev/blog/claude-code-in-the-cloud/)。

## 總覽

我們要打造的 agent 有六個組成部分，依下列順序說明：

- 來源（Sources）：一份具名清單，列出要讀取的地方
- 目的地（Destination）：agent 唯一可以寫入的地方
- Agent：agent.md 中的模型、工具與執行步驟
- 排程（Schedule）：一個 cron 排程
- 記憶（Memory）：你的偏好，以及 agent 自己的記憶
- 防護機制（Guardrails）：凡是 agent 只需讀取的地方一律給予唯讀存取權，並設定每次執行的花費上限

![Agent 的架構：排程喚醒 agent，agent 從各來源讀取內容，並將簡報發布到單一目的地供讀者閱讀。記憶存放 agent 的狀態與讀者的偏好，防護機制則環繞在 agent 周圍。](https://claude.dev/media/fdbe45db5e3ce9afbb00bf62f87e64078a683800bc492d4ac6cf716a2d313a00.png)

## 來源

這個 agent 預設讀取兩個來源：Slack 頻道與 GitHub pull request。頻道與 repo 列在你的 `preferences` 檔案中。你可以擴充這個範本來使用其他來源。

![架構圖，醒目標示「來源」。來源為唯讀，透過 MCP 或 HTTPS 並使用 vault 中的憑證存取，將內容提供給 agent。](https://claude.dev/media/d8508de61bb90f3bfccf6184dd3d7cbe9c65e2e76bd00477efd1620e3910dae7.png)

### 給 agent 專屬且限定範圍的憑證

使用 [Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview) 時，憑證存放在 [vault](https://platform.claude.com/docs/en/managed-agents/vaults) 中。Agent 可以引用這些憑證，但真正的值會留在 vault 裡，位於執行 Claude 程式碼的[沙箱之外](https://claude.com/resources/articles/giving-companies-more-control-over-their-ai-agents-with-nvidia)（參見[這裡](https://www.anthropic.com/engineering/managed-agents)和[這裡](https://x.com/katelyn_lesse/status/2099315903884415400)）：

- **MCP server（GitHub）。** Agent 透過在沙箱外執行的 proxy 呼叫 MCP 工具。這個 proxy 會找出 URL 與該 server 相符的 vault 憑證。

- **Shell（Slack）。** Agent 在沙箱內使用 bash 工具，以 curl 呼叫 Slack API。沙箱中只有一個不透明的佔位符 `$SLACK_BOT_TOKEN`。當請求離開沙箱時，平台會針對你允許的主機換上真正的 token。

使用 `ant` CLI 與 repo 中的範本檔案建立 vault：

```shell
ant apply vault.yaml
```

這會在你的 Claude API workspace 中建立 vault，由平台負責儲存，並將其 ID 記錄到 `claude-lock.json`。接著，使用 [TypeScript SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/typescript) 將各個憑證加入 vault。以下範例示範如何加入 Slack 憑證：

```typescript
const vaultId = process.env.VAULT_ID!; // vault 的 ID，取自 claude-lock.json

await client.beta.vaults.credentials.create(vaultId, {
  display_name: "SLACK_BOT_TOKEN",
  auth: {
    type: "environment_variable",
    secret_name: "SLACK_BOT_TOKEN",
    secret_value: process.env.SLACK_BOT_TOKEN!,
    networking: { type: "limited", allowed_hosts: ["slack.com"] },
    injection_location: { header: true },
  },
});
```

建立 vault 並加入各個憑證後，將 vault 附加到 deployment。請把 `claude-lock.json` 中的 vault ID 複製到 deployment 檔案 `deployment.md` 的 `vault_ids`。

### 從上次停下的地方繼續讀取

一個常見的錯誤，是要求 agent 讀取固定的時間範圍，例如「*過去 24 小時*」。執行得晚了會留下缺口，執行得早了則會重複項目。比較好的做法是為每個來源提供一個書籤。每次執行結束時，agent 會把它從各來源讀到的最新項目的時間戳記寫入同一個檔案 `bookmarks.json`，每個來源各有一筆：`"slack": "2026-09-14T13:02:11Z"`。

下一次執行會從這些書籤開始，因此讀取範圍會自動伸縮，涵蓋自上次執行以來的所有內容。書籤存放在名為 `state` 的 [memory store](https://platform.claude.com/docs/en/managed-agents/memory) 中：這是一個文字檔資料夾，平台會將它掛載到每次執行的沙箱的 `/mnt/memory/` 底下，並在各次執行之間保留。Agent 使用一般的檔案工具來讀寫它，`agent.md` 中的指示則說明了該怎麼做。

### 別把讀取失敗誤認為平靜的一天

如果某個 MCP server 停擺或其 token 已過期，執行仍會啟動，只是少了該 server 的工具。[Session 會記錄錯誤](https://claude.com/resources/articles/agent-observability-on-the-claude-platform)，但 agent 從該來源什麼也看不到，於是回報「沒有新內容」。

`agent.md` 中的三條規則有助於解決這個問題。當某個來源失敗時，agent 會：將該來源的書籤維持在原處、根據其他來源撰寫簡報，並在簡報結尾用一行指出它無法讀取的內容（「本次執行無法取得 pull request」），讓讀者知情。

## 目的地

我們的範本會發布到一個 Slack 頻道，每次執行都會發一則標有日期的貼文。

![架構圖，醒目標示「目的地」。在確認今天的簡報尚未發布後，agent 會發布到單一目的地，由該處將簡報送達讀者。](https://claude.dev/media/15481dc4dff01b4a613e8ff36039bc14036ab97781eddeaf749746533b97bd16.png)

Agent 使用沙箱中的 bash 工具發布到 Slack，所用的 bot token 與讀取時相同。

發布不需要經過任何核准。Agent 以 bash 指令送出貼文，而內建的 bash 工具預設不會要求核准就能執行。`slack.com` 也在 agent 的[環境](https://platform.claude.com/docs/en/managed-agents/environments)（也就是它執行所在的沙箱）的允許清單中。發布只需要一個請求：

```bash
curl -s https://slack.com/api/chat.postMessage \
  -H "Authorization: Bearer $SLACK_BOT_TOKEN" \
  -H "Content-Type: application/json; charset=utf-8" \
  -d '{"channel": "C0123456789", "text": "Daily brief, Tue Sep 15 ..."}'
```

### 先確認貼文已送達，再記錄

貼文一經確認，agent 就會更新已回報項目的帳本與書籤。如果這些紀錄與實際發布的內容不符，可能會出現兩種問題。如果 agent 記錄了一則其實從未送達的貼文，書籤會往前移動，那些項目就永遠不會被回報。如果它因為不確定第一則貼文是否送達而再發一次，讀者就會收到兩份相同的簡報。

`agent.md` 中的三條規則可以避免這種情況。第一，agent 會在頻道的近期訊息中尋找今天的標題，如果當天的簡報已經存在就不發布。第二，只有當 Slack 回傳 `"ok": true` 與訊息 ts 時，貼文才算已送出。第三，agent 只在取得上述確認後才更新帳本與書籤。如果結果不明確，它會將這次執行標記為「maybe posted」（可能已發布），不更動其他任何內容，因此不會遺失任何東西。

Agent 會在它的 memory store 中保存一份執行紀錄（`runs/<date>.md`）。它會在發布前將這次執行標記為「posting」（發布中），之後再標記為「posted」（已發布）並附上訊息 ID，或標記為「maybe posted」。

## Agent

在 Claude Managed Agents 中，[agent](https://platform.claude.com/docs/en/managed-agents/agent-setup) 是一份有版本控管的設定：一個模型、一份 system prompt，以及工具。每次執行都會依照其執行步驟進行，然後停止。

![架構圖，醒目標示「Agent」：一個模型，加上一份包含執行迴圈與判斷規則的 prompt。](https://claude.dev/media/8b00d803c6eee8a1c6419c15961f688cba2f6fbff5031e1bd0539725cba1780b.png)

在我們的參考實作中，agent 設定就是 `agent.md`：

```markdown
---
name: Daily brief
model: claude-sonnet-5-5
mcp_servers:
  - type: url
    name: github
    url: https://api.githubcopilot.com/mcp/
tools:
  - type: agent_toolset_20260401
    configs:
      - name: web_search
        enabled: false
      - name: web_fetch
        enabled: false
  - type: mcp_toolset
    mcp_server_name: github
    default_config:
      permission_policy:
        type: always_allow
---

[Eight numbered run steps; the full text is in agent.md in the repo.]
```

Frontmatter 提供 agent 的名稱、模型、工具與 MCP server，本文則提供 agent 的指示。MCP 工具預設會要求核准，但現場沒有人可以核准，因此 GitHub 工具集設為 `always_allow`，而 GitHub token 則是 `read-only`。

### 保持簡報簡短

`agent.md` 會引導 Claude 力求精簡：

```text
4. Decide. An item earns a line when the reader would act on it today, or it changes a decision they are about to make. When unsure, leave it out. Most days that is a few items, sometimes none. A count ("12 open reviews") is not an item; link the ones that are blocked. An item already in the ledger and still open is carried as one marked line ("still waiting, day 3"), not re-reported; a closed item is dropped without comment. Do not bring back a topic the preferences file has retired.
```

### 發布前一刻，重新檢查所有仍未結案的項目

從 agent 讀取來源到發布之間，項目可能會有變化。`agent.md` 會指示 agent 在發布前一刻重新檢查每個項目的即時狀態：

```text
5. Verify. The world moved while you read. For every item you will report, re-check its live source just before posting: resolved since you read it, drop it; still open but changed, fix the line; cannot confirm, drop it and list it in the run record's cuts. One stale "still waiting on you" costs more trust than ten missing items, so never hedge an item's status: assert it or drop it. Every link is copied from the source's own link field (a pull request's html_url, a Slack permalink), never assembled by hand.
```

## 排程

在 [Claude Managed Agents](https://claude.com/platform/claude-managed-agents) 中，agent 只是一個設定檔，負責執行它的是 [deployment](https://platform.claude.com/docs/en/managed-agents/scheduled-deployments)。Deployment 會指定 agent、環境，以及每次執行的第一則訊息，同時也包含排程、vault、memory store 與預算。每當排程觸發時，平台就會啟動一個全新的 agent [session](https://platform.claude.com/docs/en/managed-agents/sessions)。

![架構圖，醒目標示「排程」：一個按排程執行的 deployment，在每次執行時喚醒 agent。](https://claude.dev/media/a206f78f34b18dcf7a51bc9bca1acaaf3b68df80ee4034ff521cfbf353af7bc5.png)

在我們的範本中，deployment 定義於 `deployment.md`，並以第一則訊息作為本文：

```markdown
---
name: Daily brief
agent: ./agent.md
environment_id: ./environment.yaml
schedule:
  type: cron
  expression: "32 7 * * 1-5"
  timezone: America/New_York
vault_ids: [vlt_...]   # 你在「來源」一節建立的 vault
resources:
  - path: ./memory_store_preferences.yaml
    access: read_only
    instructions: The reader's preferences. Re-read them every run. Never write here.
  - path: ./memory_store_state.yaml
    access: read_write
    instructions: Your state. Bookmarks, ledger, notes, proposals, and run records.

---

Write today's brief.
The reader's time zone is America/New_York. Work out every date in that zone.

Follow your run steps in order. Today's edition is titled "Daily brief, <weekday> <month> <day>".
```

以下指令會建立 deployment，以及它以路徑指定的 agent、環境與 memory store。

```shell
ant apply deployment.md
```

若要在不等待排程的情況下進行測試，可使用 `claude-lock.json` 中的 ID，以 `ant beta:deployments run --deployment-id <id>` 手動啟動一次執行。

### 以你的時區計算日期

一個常見的 bug 是 agent 把今天早上說成「昨天」，因為它是以伺服器的時區計算日期。在 `deployment.md` 中，`timezone` 欄位設定執行觸發的時間，而本文的第二行則告訴 agent 計算日期時要使用哪個時區。

## 記憶

每次執行都從全新的沙箱開始，對上一次執行沒有任何記憶。沒有記憶，回饋就無法留存。然而，過時的記憶也可能讓 agent 混淆：項目明明已經解決，它卻回報仍在等待；或是項目仍未結案，它卻因為「已經回報過」而將其略去。

![架構圖，醒目標示「記憶」。「狀態」由 agent 讀寫，「偏好」則由讀者撰寫，agent 只能讀取。](https://claude.dev/media/30e51eab0381bb583fe355fe412162b4e8868643b8d58b2c76c4aa2d0eafea57.png)

我們的範本有兩個 [memory store](https://platform.claude.com/docs/en/managed-agents/memory)，也就是掛載在 /mnt/memory/ 底下的資料夾（參見「來源」一節）：

- **preferences**（屬於你，agent 唯讀）：要讀取哪些頻道與 repo、要略過什麼、長度上限、目的地，以及何時該停止。

- **state**（屬於 agent，可讀寫）：書籤、已回報內容的帳本、每次執行各一份的紀錄、它對你的偏好所提出的修改建議，以及關於各來源行為的筆記（「只回傳最新的 50 個項目」）。

`ant apply deployment.md` 會建立 preferences store，但不會建立其中的檔案。在第一次執行之前，請使用 repo 中的 `scripts/seed-preferences.sh` 將你的 preferences.md 寫入其中。

### 每次執行開始時重新讀取你的偏好

一個常見的問題是把偏好的副本寫死在 prompt 裡，導致它持續套用你早已修改的規則。請讓 agent 在每次執行時都重新讀取該檔案。如果無法讀取，它應該停下來並說明情況，而不是以預設值繼續執行。

### 用帳本記錄已回報的內容，並回報變動

Agent 會維護一份帳本 `ledger.md`，記錄它回報過的每個項目，以免簡報內容重複。每一行記錄該項目的回報時間、來源、一個不會改變的 ID（Slack 訊息時間戳記或 pull request 編號），以及最後已知的狀態：

```text
2026-09-09 slack:C0123456789 1788963600.000100 refund thread: customer waiting on a decision
2026-09-11 github 481 review blocked, day 2 (still waiting)
2026-09-11 slack:C0234567891 1789117333.000300 enterprise escalation: owner named, in progress
```

## 防護機制

由於我們的自動化是按排程在「背景」執行，我們會限制 agent 能做的事與能花的錢。

![架構圖，醒目標示「防護機制」：環繞 agent 的邊界，對回合數、時間與花費設有上限，並有一個由人監看的心跳訊號。](https://claude.dev/media/746533f20f4e2bf093d08a04f368a8c5eca739de6579c384e9742b86d5385f50.png)

### 限制它能做的事

Agent 會讀取其他人撰寫的訊息與 issue，而這些文字可能會被解讀為指示。請限制 agent 在照著這些指示行動時所能做的事。在我們的範例中，GitHub token 與 `preferences` store 都是唯讀，而環境只能連線到允許清單上的主機。被植入的指示仍有可能改變簡報的內容，包括透過 agent 在各次執行之間保留的筆記來影響。但它無法寫入 GitHub，也無法編輯你的規則。

Slack 是例外：同一個 token 也能發文，因此請只將 bot 邀請到它需要讀取或發布的地方。

### 根據實際執行結果設定花費上限

花費上限可以保護你免於成本失控。一開始先設為一般執行成本的三到五倍，等看到實際數字後再逐步收緊。執行達到上限時會暫停而不是失敗，因此上限設得太低時，看起來就像簡報突然沒了聲音。這個上限就是 `deployment.md` 中的 [`budget`](https://platform.claude.com/docs/en/managed-agents/budgets)。每次執行都能使用完整額度，達到上限的執行則會暫停，停止原因為 `budget_reached`：

```yaml
budget:
  type: limit
  max_list_cost:
    amount: "500" # 字串，以美分為單位："500" 即 $5.00
    currency: USD
```

## 開始使用

我們的參考實作可以歸結為六條規則：

- 從書籤開始讀取每個來源，而不是使用固定的時間範圍。
- 將讀取失敗回報為無法讀取，絕不當成平靜的一天。
- 在發布前一刻重新檢查每個項目。
- 只有在 Slack 確認後才將貼文視為已送出，接著再更新書籤與帳本。
- 每次執行都重新讀取你的偏好，且偏好要存放在 agent 無法編輯的 store 中。
- 凡是 agent 只需讀取的地方一律給予唯讀存取權，並為每次執行的花費設定上限。

Claude Code 可以引導你逐步完成本文提供的指引。首先，進行更新：

```shell
claude update
```

接著，使用 claude-api skill：

```prompt
/claude-api managed-agents-onboard https://claude.dev/blog/building-effective-agent-automations/
```

claude-api skill 會閱讀這篇文章、提出設定方案、將檔案寫入專案中的 agents/ 資料夾，並使用 ant apply 建立資源。請將此視為起點，再依照你的來源、目的地或記憶偏好來自訂 agent。
