# Workload Authorization Grant：讓代理安全存取系統的開放標準

WAG 是建立在 OAuth 之上的開放標準，為每個代理提供可追溯的專屬身分，並讓它只取得限定範圍內的工具與系統存取權限。

- 類型：產品更新
- 發布日期：2026-12-08
- 原文網址：<https://claude.com/resources/articles/workload-authorization-grant>

---
今天我們宣布支援 Workload Authorization Grant（WAG）。這是一項建立在 OAuth 之上的開放標準，讓代理（agent）能以可追溯的身分和限定範圍的權限存取工具與系統。企業因此能更有效地掌控與監看自己的代理，也更容易安全地擴大部署規模。

WAG 由 Anthropic 共同撰寫，目前 Claude Tag 和 Claude Managed Agents 已以 beta 形式支援。

## **代理需要專屬憑證，才能可擴展且安全地存取系統**

現今的授權機制通常預設每個請求背後都有一個人。如果代理只代表一個人行事，可以直接沿用那個人的登入身分，這套做法還行得通。但當代理代表團隊或整個組織工作時就會出問題，因為這時代理多半得依賴共用的 API key 或服務帳號。如果憑證沒有綁定到單一代理：

- 系統無法分辨是哪個代理在呼叫
- 代理拿到的權限往往超過實際需要
- 要停用其中一個代理，就得替所有代理更換 key

有了 WAG，每個代理都會從所屬平台（例如 Claude Tag 或 Claude Managed Agents）取得一張專屬的短期憑證。代理把這張憑證交給系統的授權伺服器，伺服器確認它來自受信任的平台後，就會發回一個存取權杖（access token）。整個過程不需要共用 key，存取範圍也只限於該代理被授予的權限。

![](https://assets.claude.com/ad97449b42696d0167a462f2a3a7d2a9e41f7530.png)

這種做法讓企業擁有更好的可見度與控制力。每個代理在各個系統中都能被追溯，而且只會拿到必要的權限。由於沒有共用 key，要撤銷某個代理的存取權限也很容易，不會影響其他部署。

## **代理平台、MCP 伺服器與身分提供者陸續加入支援**

WAG 是開放標準，因此任何代理平台、MCP 伺服器或身分提供者都可以採用：

- **代理平台**負責核發 WAG，讓代理能在組織內跨系統運作，而它們的存取權限都在資安團隊的監看與控制之下。Claude Managed Agents 從憑證保管庫（credential vault）核發 WAG，因此長時間執行的代理不需要儲存 API key 就能連上 MCP 伺服器。在 Claude Tag 中，管理員可以透過 federated agent access 決定哪些 Slack 頻道能連到某個系統。
- **MCP 伺服器**接受 WAG，讓代理能在其中執行操作，而且每個請求都對應到特定的代理。Datadog 和 PostHog 的 MCP 伺服器已經支援 WAG。Datadog 以 Claude Managed Agents 打造的代理會使用 WAG 登入它的 MCP 伺服器，替使用者完成任務。
- **身分提供者**位於代理與 MCP 伺服器之間。這樣一來，伺服器只要信任公司的身分提供者就好，不必一一信任每個代理平台。代理型 IdP Defakto 現已支援 WAG，Okta 也正在開發支援。

CVS Health 使用 WAG，把以 Claude Managed Agents 打造的代理連接到內部的 MCP 伺服器。他們把這套設定納入公司支援的參考架構後，組織內各團隊都能自行建立代理，不必再由管理員逐一手動設定。

## **以開放標準的形式打造**

WAG 已提交為 [IETF 草案](https://datatracker.ietf.org/doc/html/draft-carleton-workload-authz-grant)，由來自 Anthropic、Defakto、Okta、OpenAI 和 Ping Identity 的工程師共同撰寫。它建立在 OAuth 之上，而 OAuth 正是大多數應用程式授予存取權限時已在使用的標準。我們鼓勵代理平台與 MCP 伺服器的開發者深入了解如何支援 WAG。

## **開始使用**

WAG 現已在 Claude Tag 推出公開 beta，在 Claude Managed Agents 則以非公開 beta 形式提供，[託管](https://platform.claude.com/docs/en/managed-agents/overview)與[自行託管](https://platform.claude.com/docs/en/managed-agents/self-hosted)部署都適用。想開始使用 Claude Tag 的話，請[參閱文件](https://claude.com/docs/claude-tag/admins/federated-access/authorization-server)；想使用 Claude Managed Agents 的話，請[申請存取權限](https://claude.com/form/workload-authorization-grants)。

如果你正在開發 MCP 伺服器，可以了解如何[接受來自 Claude Managed Agents 的 WAG](https://platform.claude.com/docs/en/managed-agents/accept-workload-authorization-grants)，或透過這份[協定擴充](https://github.com/modelcontextprotocol/ext-auth/blob/main/specification/experimental/workload-identity-federation.mdx)支援任何代理平台。

若要在代理平台或其他工具中採用 WAG，請閱讀[規格文件](https://datatracker.ietf.org/doc/draft-carleton-workload-authz-grant/)，並到 [GitHub](https://github.com/pcarleton/draft-carleton-workload-authz-grant) 追蹤它的開發進度。
