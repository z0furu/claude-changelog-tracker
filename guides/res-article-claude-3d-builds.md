# 用 Claude 3D Builds 把點子變成實體物品

透過現已推出 Beta 版的 Claude 3D Builds，從點子直接做出 3D 模型。

- 類型：產品更新
- 發布日期：2026-12-21
- 原文網址：<https://claude.com/resources/articles/claude-3d-builds>

---
今天，我們推出 [Claude 3D Builds](https://claude.ai/new/3d-builds)。這是一種新的 artifact 類型，讓你和 Claude 一起設計 3D 物件。只要描述想做的東西，例如客製化收納盒或會自己動的玩具，Claude 就會建出 3D 模型。你可以和 Claude 一起修改模型，再匯出檔案拿去 3D 列印，或自己動手做。即使完全沒有電腦輔助設計（CAD）經驗，也能馬上上手。

這是 Claude 協助你設計實體物品的初期樣貌，也反映了 Claude Opus 5.6 與 Sonnet 5.6 在視覺推理與空間感知能力上的進步。

Claude 3D Builds 即日起以 Beta 版形式開放 Claude Pro、Max 與 Ultra 方案使用。

![Claude 3D Builds 中壁掛式 LED 顯示器外殼的三種視圖：顯示時間、天氣與下一班列車的完成品、拆解成各個零件的設計，以及中段結構的應力測試](https://assets.claude.com/5f8e43799282d455ccef48b076d757967e30734d.png)

*用 Claude 3D Builds 與 Opus 5.6 設計的壁掛式 LED 顯示器外殼。把設計拆開來看各個零件怎麼組合，再執行應力測試，估算哪裡可能會彎曲。*

## 設計、試用、動手做

每一次建模都從一段對話開始，最後產出可以用來製作真實物品的檔案，不論你用的是 3D 印表機，還是只有剪刀和紙板。運作方式如下：

**設計：** 描述你想做的東西，例如一個長得像你家的鳥屋，或是分享照片、草圖或 CAD 檔案。記得附上關鍵尺寸，以及你打算怎麼製作。Claude 會先做出第一版，接著你可以在聊天中要求修改、直接在設計上留言標註要改的地方，或調整尺寸與規格。設計很容易反覆修改，也隨時可以還原到先前的版本。

**試用：** 動手做之前，先看看設計實際運作的效果。在具備真實物理效果的模擬環境中，你可以拉一拉外套來測試兔子造型的衣架，或推一推有輪子的玩具看它怎麼移動。你也可以執行應力測試，初步估算零件可能在哪裡彎曲或斷裂。只要是需要承重或攸關安全的物品，也請務必在現實中實際測試零件。

**動手做：** Claude 會列出你需要的零件、每個零件的製作方式，以及它們如何組裝在一起。下載檔案後，可以在 3D 列印軟體中開啟，或在其他 CAD 程式中繼續編輯。不用 3D 列印？Claude 也能協助你用其他方式製作，例如提供可列印的版型。

*用 Claude 3D Builds 與 Fable 5.2 設計的飛天獨角獸玩具。推著它前進，齒輪就會帶動牠的腿小跑步、翅膀拍動。*

## 開始使用

開始時，只要開啟一段對話，請 Claude 使用 3D Builds，並描述你想做的東西。Claude 會直接在對話中開啟這個新的 artifact 並開始設計。你也可以從 artifacts 選單建立[新的 3D Build](https://claude.ai/new/3d-builds)。

以下兩個提示詞可以試試看：

```text
Use 3D Builds to design a low bookshelf with two shelves that fits under my window, 48 inches wide and 28 inches tall. I have a saw and a drill, and I want to use wood from the hardware store. Include a shopping list and assembly steps.
```

```text
Use 3D Builds to make a winged unicorn that walks and flaps its wings when I push it. Show off the gears, skip the motors, and make sure I can print it on a home 3D printer.
```

（中文參考：第一則為「用 3D Builds 設計一座可以放在窗戶下方的雙層矮書櫃，寬 48 英吋、高 28 英吋。我有一把鋸子和一支電鑽，想使用五金行買得到的木材。請附上購物清單與組裝步驟。」；第二則為「用 3D Builds 做一隻推動時會走路、會拍翅膀的飛天獨角獸。要展示齒輪結構、不用馬達，並確保能用家用 3D 印表機列印。」）

3D Builds 的設計會計入你方案的使用額度，而且每次設計消耗的額度比一般對話更多。我們的使用政策不允許製作武器或受著作權保護的角色，Claude 的設計也會拒絕這類請求。想進一步了解方案用量、檔案格式與目前支援的功能，請參閱我們的[說明中心文章](https://support.claude.com/en/articles/19151300)。
