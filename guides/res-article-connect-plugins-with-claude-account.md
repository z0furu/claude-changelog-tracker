# 讓使用者用 Claude 帳號註冊並連結你的外掛程式

開發者現在可以為自己的外掛程式加入以 Claude 登入的選項。即日起以 beta 形式提供。

- 類型：產品更新
- 發布日期：2026-12-16
- 原文網址：<https://claude.com/resources/articles/connect-plugins-with-claude-account>

---
即日起，使用者可以用自己的 Claude 帳號註冊或登入支援此功能的外掛程式。外掛程式能把 Claude 與各種應用程式和工具連結起來。當 Claude 在對話中推薦相關的外掛程式時，例如用來引用資料來源的研究資料庫，新使用者往往得先註冊帳號。現在，他們可以直接用 Claude 帳號建立帳號，加入外掛程式變得更容易，要管理的登入帳號也更少。

![外掛程式支援以 Claude 登入](https://assets.claude.com/351e749e390db86636d0175755defecfe2260e55.gif)

## 給外掛程式開發者：觸及更多 Claude 使用者

Claude 可以在使用者需要的當下推薦外掛程式給他們。但如果使用者是第一次接觸這項產品，註冊這一步往往就是潛在新使用者流失的地方。為了簡化這個步驟，開發者現在可以在外掛程式的 MCP server 中加入以 Claude 登入的選項。

這能幫助開發者：

- 爭取新使用者。讓 Claude 使用者更容易初次試用產品，減少在註冊階段流失的人數。
- 讓更多既有使用者完成連結。已經擁有外掛程式帳號的使用者，可以用 Claude 帳號連結該帳號。

除了外掛程式之外，開發者也可以在自家應用程式或網站的登入頁面加入以 Claude 登入的選項。如果他們的客戶有使用 Claude Platform，開發者還可以讓符合資格的組織[連結帳務](https://claude.com/resources/articles/linked-billing-on-claude-platform)。

以 Claude 登入可以搭配 [auto-connect](https://claude.com/docs/connectors/building/enterprise-managed-auth) 一起運作；auto-connect 讓 Team 與 Enterprise 的管理員能為組織內所有成員連結外掛程式。同時支援這兩種方式，個人和組織都能更容易完成連結，外掛程式也能觸及更多使用者。

## 給 Claude 使用者：要管理的登入帳號更少

無論是註冊新的應用程式，還是連結外掛程式，以 Claude 登入都能讓使用者少管理一組登入帳號。使用者現在可以用 Claude 登入以下廠商的外掛程式：Airtable、Apollo、Clerk、Consensus、Descript、Evernote、Harvest、HyperFrames、Lucid、monday.com、Netlify、Runway、Sentry、Supabase、Supermetrics、Vercel、vidIQ、Webflow、Wix、WordPress.com、Zapier 與 Zoho；HubSpot 和 Plaud 也即將支援。

![支援的外掛程式皆可使用以 Claude 登入](https://assets.claude.com/6ceee4355c1b4931cfa1f454cb6d7041ee9f2efc.png)

## 開始使用

此 beta 開放 Free、Pro、Max、Ultra 與 Team 方案使用。以 Claude 登入僅用於建立帳號和登入，不包含 Claude 點數，也不會使用 Claude 方案的用量。

開發者可以在 [Claude Console](https://platform.claude.com/customers/oauth-apps) 建立應用程式，並依照[說明文件](https://platform.claude.com/docs/en/manage-claude/oauth-apps/sign-in-with-claude)中的步驟，加入以 Claude 登入的支援。
