# 讓 Agent 在等待工具時持續工作

Async tools 讓 Claude 能在工具執行期間繼續處理其他工作。此功能已在 Messages API 正式推出（GA），Claude Managed Agents 也能使用。

- 類型：產品更新
- 發布日期：2026-12-09
- 原文網址：<https://claude.com/resources/articles/async-tools>

---
今天我們推出 async tools，並在 Messages API 正式提供（GA）。目前處於公開測試版（public beta）的 Claude Managed Agents 也能使用 async tools。有了 async tools，等待某個工具時，任務的其他部分不必停下來。因此，在建置或測試執行完成之前，Claude 可以繼續處理其他工作。

## Async tools 的運作方式

沒有 async tools 時，Claude 每呼叫一次工具，都要等拿到結果才能往下做。有了 async tools，你的應用程式可以告訴 Claude 結果稍後才會送達，Claude 就能先去處理其他工作。舉例來說，假設你請 Claude 執行一套需要 20 分鐘的測試，同時撰寫一份與測試無關的版本說明（release notes）。Claude 不必等測試跑完，可以趁測試執行時撰寫版本說明。

你的應用程式告訴 Claude 測試還在執行中，Claude 就會先去寫版本說明。等測試完成，你的應用程式再把結果送給 Claude，Claude 就能接著調查失敗的項目。

執行測試、分析大型資料集、在大量文件中搜尋，都很適合使用 async tools，前提是 Claude 在工具呼叫執行期間有其他工作可做。你可以沿用現有的工具定義，並逐次呼叫決定哪些結果要稍後再送出。

在 Claude Managed Agents 中，建立 session 時開啟 async tools，Claude 及其 Subagent 就能在工具執行期間繼續工作。這段期間，Claude 也能回應你的訊息。

## 開始使用

Async tools 支援 Claude Opus 4.8 及更新的模型。在 Claude Platform、Claude Platform on AWS，以及 Claude Models on Google Cloud（Anthropic managed）上，Messages API 和 Claude Managed Agents 都能使用 async tools。在 Amazon Bedrock、Claude Models on Google Cloud（Google managed）及 Microsoft Foundry 上，async tools 只能在 Messages API 中使用。

若要為你的 Agent 加入 async tools，請[閱讀說明文件](https://platform.claude.com/docs/en/agents-and-tools/tool-use/async-tools)。
