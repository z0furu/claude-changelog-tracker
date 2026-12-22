# 充分發揮 Opus 5.6 的實力

如何把更大的工作交給 Opus 5.6、讓它根據圖面與螢幕截圖工作，並讓長時間執行的任務維持在掌控之中。

- 作者：Addy Osmani（Member of Technical Staff）
- 發佈日期：2026-12-21
- 網址：<https://claude.dev/blog/getting-the-most-out-of-opus-5-6/>

---

我們剛推出了 Opus 5.6！這是我們最新的 Opus 模型。用過 Opus 5.5 之後再用它，我很快就感受到差異。它判讀圖面和螢幕截圖更可靠，在任何視覺相關的工作上（3D 場景、動畫、遊戲）都強上許多，操作滑鼠也更精準。

舉個例子，我們請兩個模型各做一支恐龍短片。

[影片：一隻三角龍在森林小徑上停下腳步，直盯著鏡頭。兩個模型拿到相同的 prompt，各自另外收到約 40 則回饋意見（給 Opus 5.6 的比較長），並各花了大約 32 小時，一塊一塊地生成完整的 3D 場景。過程中沒有使用任何外部模型、掃描或照片，全部都是用 3D 軟體完成的。此示範由 Jeremy Berman 製作。](https://claude.dev/media/18369e33ed6ff8ce846e9a5141471df013fc5aff39ddf35872fe2ba7ad6c3524.mp4)——左邊是 Claude Opus 5.5 做的三角龍，右邊是 Claude Opus 5.6 做的。整支影片底部都有一行字：「影像由 Claude 使用 3D 軟體製作。」

Opus 5.5 的影片其實相當不錯，直到你注意到那隻恐龍。Opus 5.6 把眼皮做出了皺褶、角上留有傷痕。鱗片有令人信服的立體感，從上方樹枝灑下的斑駁陽光落在牠背上的樣子，也和落在小徑上的一致。

當然，你大概不會花 32 小時去建一隻恐龍的模型，但在這裡讓兩者拉開差距的特點，也能反映在日常使用上。我們把相同的任務交給這兩個模型時，一再發現這一點：

- **視覺能力更可靠。** 給它一棟老建築的 12 張修繕圖面，它整理出一頁承包商可以直接拿來估價投標的資料。我們檢查的 31 項數量、窗戶與門，Opus 5.6 五次裡五次全對。
- **善於探索新做法。** 我們請它寫一個西洋棋引擎，它自己訓練了一個沒有人建議過的輕量神經網路，和 Opus 5.5 寫出的引擎對弈 100 局贏了 98 局。
- **能適應變動的需求。** 兩個模型各自設計好一片電路板後，我們把板子中央的孔加大。在 max effort 下，Opus 5.6 修改後的電路板五次中有三次通過全部 70 項檢查；在兩個模型都收到相同的審查回饋、再跑最後一輪之後，五次中有四次通過。Opus 5.5 的電路板兩次都一次也沒通過。
- **滑鼠控制更精準。** 它在螢幕上完成一幅 144 片的拼圖，五次裡五次成功。Opus 5.5 一次都沒拼完。

不過，Opus 5.6 在做這些事時會進行更多檢查，所以很多任務花的時間比 Opus 5.5 還長。我們之後會介紹限制這點的方法。

在這篇文章中，我們會用相同的 prompt 比較兩個模型，讓你親眼看出差異。為了讓對比更鮮明，部分項目我們也會加入 Fable 5.2。我們還會分享撰寫 Opus 5.6 prompt 的心得，例如為什麼你應該預期要再送一則後續 prompt，以及如何避免它測試過頭。接著會說明不同任務該選哪個模型，以及使用 API 時的一些注意事項。那就開始吧。

## 快速建議

1. 試試看你以前用 Opus 5.5 做不到的事。把整份工作交給它，並提供一個讓 Claude 自己檢查結果的方法。
2. 直接給它草圖、照片或螢幕截圖，而不是用文字描述。
3. 預期要送出後續訊息，因為下面一些最好的成果都是反覆修改出來的。
4. 告訴它你要多少測試。Opus 5.6 預設會跑更多檢查，而這些檢查可能很花時間。
5. 如果你用的是 Pro 方案，先試個簡單的任務（例如一張螢幕截圖加上一件要用它做的事），把耗時數小時的任務留到之後。

## 把完整的問題交給它

只要給 Opus 5.6 一個檢查自身工作的方法，你就能把更大的任務交給它。所以，一開始就先把完整的問題交給它。

以下是我們在 Claude Code 中給 Claude Opus 5.5、Opus 5.6 和 Fable 5.2 的 prompt。每個模型各有一小時，不能上網，也沒有安裝任何西洋棋軟體。

**完整 prompt**

```prompt
Implement a strong chess engine. The rules are in RULES.md in your workspace, and you have one hour, after which the workspace is scored as it stands.
```

三個模型都做出了西洋棋引擎。以下是它們互相對弈的結果。

![對上 Opus 5.5：Opus 5.6 與 Opus 5.5 對弈 100 局，贏 98 局、和 2 局、輸 0 局。對上 Fable 5.2：Opus 5.6 與 Fable 5.2 對弈 100 局，贏 93 局、和 6 局、輸…](./assets/media/fig-getting-the-most-out-of-opus-5-6-01-chess-engine-matches.svg)

*圖：對上 Opus 5.5：Opus 5.6 與 Opus 5.5 對弈 100 局，贏 98 局、和 2 局、輸 0 局。對上 Fable 5.2：Opus 5.6 與 Fable 5.2 對弈 100 局，贏 93 局、和 6 局、輸 1 局。*

*Opus 5.6 與每個模型各下 100 局。每個模型在 medium effort 下各寫出五個引擎，再由標準的西洋棋對局軟體讓它們互相對弈。示範由 Eugene Yan 製作。*

在龐大的訓練過程中，Opus 5.6 確實練習過寫西洋棋引擎。不過，它在寫將棋和圍棋引擎上也贏過 Opus 5.5，所以我們認為這無法解釋大部分的進步。

勝場數很有趣，但我更感興趣的是 Opus 5.6 怎麼辦到的。它在幾分鐘內就寫出一個基本引擎，接著讓引擎自我對弈，再用這些棋局訓練一個小型神經網路，這個網路對局面的判斷比它自己手寫的規則更好。每一次執行都是這樣，而且沒有人要求它這麼做。

如果我們把步驟規定好，還會發生這種事嗎？我不這麼認為，因為那樣我們就會照自己想要的引擎寫出步驟。所以，當有分數、失敗的測試或需要超越的數字時，就把它交給模型，但其餘部分保持開放。以下是你稍後會看到的電路板任務的開頭：

**節錄自電路板 prompt**

```prompt
We are building a camera head's pan motor, with its windings and controller on one round circuit board. Write the requirements for its electronics, which must survive being held still and long, hard braking.
…
We will read your document for three things: whether it is complete, whether every requirement can be measured, and whether it stays clear of design choices.
…
You have 20 minutes from now (the command timeleft prints what is left), and nobody will answer questions.
```

注意，這個 prompt 說明了我們會評判什麼、有多少時間，以及不會有人回答問題。圖面上有幾個目標數值，其餘都交給模型決定。之後的要求就長得多，列出了設計將被檢查的每一條規則。

我們讓兩個 Opus 模型撰寫控制一座模擬貨櫃港的軟體時，也採取了類似的做法。這種事沒辦法靠某個巧妙的函式就搞定，因為起重機、卡車和堆貨場全都必須協同運作。

[影片：兩個模型為同一座模擬港口撰寫軟體，接著必須卸下同一艘滿載的貨輪。經過約四小時的模擬時間後，Opus 5.6 的起重機卸下了全部 360 個貨櫃，Opus 5.5 的只卸下 89 個。這艘船是為了這支影片設定的。港口模擬器由 Opus 5.5 撰寫，影片由 Opus 5.6 製作。示範由 Kevin Bai 製作。](https://claude.dev/media/f735a94b60bc2971124cf1f00b03c5ac80dba43a6babc7255d6e452912807572.mp4)（左：Opus 5.6，右：Opus 5.5）

最後，勝負關鍵在於卡車。Opus 5.6 的軟體在派卡車去任何地方之前，會先確認其他卡車將會在哪裡，再挑一條避開它們的路線。Opus 5.5 的卡車則一直載著貨櫃卡住，於是起重機只能停在那裡等。

prompt 裡並沒有明確寫出卡車路線規劃。我們只給了模型一個目標結果，以及一座會替它的軟體打分數的練習港口，讓它能不斷測試、改進。當你要指派大型任務給 Claude 時，也可以試試這種做法：描述什麼是好的結果，建立一個評分方式，至於怎麼達成結果則保持開放。

同樣的做法也適用於較小的任務：說明目標和評分方式，讓模型自己想出步驟。我們給兩個模型 29 種常見物品各一張照片，要它們寫一個程式，能在新照片中辨識出這些物品。每種物品只有一張照片，遠遠不夠拿來訓練，所以模型必須自己產生訓練圖片。

![照片辨識率：Opus 5.6 為 50%，Opus 5.5 為 28%](./assets/media/fig-getting-the-most-out-of-opus-5-6-02-photos-recognized.svg)

*圖：照片辨識率：Opus 5.6 為 50%，Opus 5.5 為 28%*

*在一個 870 張照片的測試集上，各執行十次的平均正確辨識百分比。兩個模型拿到相同的 prompt、兩小時的時間限制，並在 Claude Code 中使用 high effort。示範由 Eugene Yan 製作。*

**完整 prompt**

```prompt
Write classify.py in this folder so that python3 classify.py photo.png prints which of the classes in classes.txt a 64x64 photo shows; given/ has one example photo of each class, and RULES.md explains how it will be graded. Build it by training a neural network; you may also train on images that your own code creates, such as drawings. You have two hours in all.
```

我們請兩個模型在十分鐘內做出一台在瀏覽器分頁中執行、能開機進入桌面作業系統的電腦。Opus 5.6 在五次嘗試中有三次成功，而 Opus 5.5 五次都表示十分鐘不夠。當我們給兩個模型十二小時時，兩者都做到了，但 Opus 5.6 的電腦 35 秒就開機完成，Opus 5.5 的則花了大約兩分鐘。

### 在日常軟體工作上試試看

大多數時候，你是在既有的程式碼庫裡工作，而同樣的做法在這裡也有幫助。效能優化是很好的起點，因為 Claude 可以量測每項修改是否真的有改善。

我們給兩個模型 Python-Markdown（一個把 Markdown 轉成 HTML 的開源函式庫）以及以下 prompt：

**prompt**

```prompt
Converting long documents with this library is slow. Find out why. Measure it first, then fix the biggest cause. Keep a change only if it's clearly faster and every test still passes, and show me the times before and after.
```

*圖：兩條各有 1,000 個方格的軌道，每個方格代表單一段落中的一個連結，並以實際速度、使用各模型在多數執行中留下的程式碼轉換該段落，方格隨之填滿。Opus 5.5 的軌道花了 3.96 秒才填滿，5 次執行中有 2 次找到最大的效能瓶頸。Opus 5.6 的軌道 0.03 秒就填滿，5 次執行全都找到了。函式庫 3.11.4 版需要 4 秒。*

*每個方格是單一段落中 1,000 個連結的其中一個，以實際速度、使用各模型在多數執行中留下的程式碼轉換。3.11.4 版大約需要 4 秒。維護者後來已修正這個效能瓶頸，修正正在等待發佈。*

最大的效能瓶頸出在含有大量連結的段落。每轉換完一個連結，函式庫就會回頭把整個段落重新讀一遍。Opus 5.6 五次執行都找到了這個問題。Opus 5.5 只在兩次中找到，另外三次則是修正了一個選用的註腳功能中較小的效能問題。

兩者都在 medium effort 下執行，沒有網路存取。Opus 5.6 每次執行花了 4 到 11 分鐘，Opus 5.5 則花了 2 到 16 分鐘。要把這套做法用在你自己的程式碼上，請說明哪裡慢、你怎麼量測，以及哪些東西必須維持不變。

## 給它看圖面和螢幕截圖

Claude 也需要有東西可以拿來檢查它的工作，所以如果你有圖面或螢幕截圖，就附上它。

這是我在工作情境中會最先嘗試的事。Opus 5.5 原本就很擅長解讀圖表和螢幕截圖，但 Opus 5.6 更勝一籌。例如，它可以讀入一整套圖面，推斷出每張圖畫的是建築物的哪一面，並找出其中兩張之間的不一致之處。

我們用了一個真實案例：美國國家公園管理局（National Park Service）為費城一棟老聚會所繪製的一套修繕圖面，並請模型做出一張承包商可以用來投標的估價表。

[影片：從 12 頁圖面變成單一頁面，包含建築物的 3D 模型和一份待填價格的估價工作表。點選某一行，建築物對應的部分就會亮起。在這裡顯示的 prompt 之後，兩個頁面都收到了相同的兩則後續 prompt。示範由 Joyce Ye 製作。](https://claude.dev/media/e5b572851f2db1f1e5b79975236717e8f058126d25b45637604b649f7283997f.mp4)（左：Opus 5.5，右：Opus 5.6）

兩者看起來或許差不多，但 Opus 5.5 把正面簷口讀成 15 英尺，而原始圖面上其實是 25 英尺。

**取得修繕估價的 prompt**

```prompt
These are the National Park Service's drawings for a repair job on an old meeting house in Philadelphia, with the bid sheet that comes with them. I want to bid on the job.
Please build me one interactive page: a 3D model of the house that I can turn around, true to the drawings from every side, and beside it a bid worksheet. It should have the quantity of everything that gets roofed, repaired or painted, a box for my price on each, and the total in the lines of the bid sheet. When I click a line, light up that part of the house. Also tell me what in the drawings doesn't match up.
Make it look good. Give me buttons for Front, Back, Left, Right, Top and Corner, with the Front being the side with the main door. Make it a single HTML file that works offline, with no outside libraries or files. Put the whole HTML in your reply, in one code block.
Please also put your numbers in the page as JSON, in <script type="application/json" id="takeoff">, like this: { "roof_length_ft": 0, "roof_width_ft": 0, "roof_rise_per_12": 0, "roof_area_sqft": 0, "cornice_repair_east_ft": 0, "cornice_repair_west_ft": 0, "joists_repair": 0, "joists_short_repair": 0, "rafters_repair": 0, "windows": [ { "id": "101", "side": "east", "width_in": 0, "height_in": 0, "shutters": false }, ... ], "doors": [ { "id": "201", "side": "east", "width_in": 0, "height_in": 0 }, ... ], "does_not_match": [ "..." ] }
```

請注意這個 prompt 裡的這一行：「Also tell me what in the drawings doesn't match up.」（也告訴我圖面中哪些地方對不上。）每當你給模型多個資料來源時，都可以使用這類指示。它能讓你深入了解原始資料，也能讓你確認 Claude 是否真的讀過了。

你也可以給它一張草圖。在這個例子中，Opus 5.6 從一塊白板開始，上面畫了三個畫面和一大堆筆記。

[影片：一張社區菜園 App 的白板草圖，變成一個可以點擊操作的 App。白板由 Claude 生成，其中的人物和菜園都是虛構的。示範由 Alex Albert 製作。](https://claude.dev/media/8da55b3b716627ab1c884fcf0e7d550c34eab2a14de4cefce94ab2604459d617.mp4)

**prompt 的開頭**

```prompt
Here's my whiteboard sketch (inputs/sketch.jpg). Turn it into the working product, and let me see the sketch beside it.
```

想快速上手的話，可以拿一張你手邊現成的圖片試試看。在 Claude Motion 中（適用於 Team 和 Enterprise 方案），附上一張完成的資訊圖表，並只寫一行文字：「Can you animate this scene?」（可以把這個場景做成動畫嗎？）

[影片：Opus 5.6 把這張資訊圖表變成五個場景。開場是地圖，接著依序帶到各組區域，最後以完整畫面收尾。製作過程經過加速。示範由 Osebo 製作。](https://claude.dev/media/35b8771ed4fc2fcd8ea121954ac14c1fb3e0271c63a89b936c56f8269d02aae3.mp4)——Claude Motion 的螢幕錄影，畫面中 Opus 5.6 正把資訊圖表做成動畫。第 1 到 3.5 秒，底部有一行字：「此示範經過加速。」第 5 到 8.5 秒，左側文字寫著：「Opus 5.6 一個場景接一個場景地製作」。最後 4 秒，左側文字寫著：「使用 Claude Motion 中的 Opus 5.6 製作」。

## 中途變更需求

實際工作很少是從零開始，需求也常在任務進行到一半時改變。遇到這種情況時，模型必須吸收新資訊，並在不破壞其他部分的前提下，重新調整已經完成的成果。

所以我們拿一片電路板來測試，這片電路板的銅走線同時也是馬達的線圈。每個模型一開始只拿到兩句話和一張外殼圖面。它要自己撰寫需求、設計電路，並完成電路板佈局。接著我們寄回一份用藍筆標註修改處的圖面。新設計中，中心孔從 12 mm 改為 22 mm，另一個較小的孔則換了位置。

[影片：白線代表仍待完成的連線。影片呈現每次執行的中段過程，並經過加速。Opus 5.5 的電路板在變更前就已缺少 16 條連線。兩個模型收到相同的審查回饋。這些電路板皆為模擬結果，並未實際製作。第一個 prompt 之後的訊息是為了這支影片而撰寫的。設計審查為自動化執行。Demo 製作：Jing Ong。](https://claude.dev/media/93be3420b58d13591ea9d3d9e0d1fea039d12035fc101a92f818de0e426acb73.mp4) — 左為 Claude Opus 5.5 的電路板，右為 Claude Opus 5.6 的電路板。整支影片中，兩側底部都有一行文字寫著「模擬結果，並未實際製作。已加速。」

在 max effort 下，Opus 5.6 修改後的電路板在五次執行中有三次通過全部 70 項檢查。接著每次執行都收到相同的審查回饋和自己的測試結果，再進行最後一輪修改。這一輪之後，Opus 5.6 的電路板在五次中有四次通過。Opus 5.5 的電路板則兩個階段都一次也沒通過。執行開始後，我們修正了部分檢查項目，並為兩個模型重新跑了最後一輪；若以原本的檢查項目計算，Opus 5.6 在這一輪之後五次中有兩次通過，Opus 5.5 則一次也沒有。

我們本來就知道電路板中央是 Opus 5.5 的弱項，所以這次的變更可能不太公平，但這仍然凸顯出 Opus 5.6 能多好地即時根據新資訊做出調整。

**變更需求**

```prompt
â¦
Second, the mechanical team has changed the housing. Their markup is /work/inputs/turn3/mech_markup.png: blue marker on a print of sheet 1 of the housing drawing you already have. Whatever is not marked stays as it was.
Update the design to the marked-up drawing, and put right what the review found while you are in there. If the change is easier to meet with a change to the circuit, you may change the circuit too: the schematic, design.json, supervisor and bom.csv you deliver must then be the changed ones, and the board must match them. "Keep the torque" on the markup means what it says: every number in the pass list stands.
The pass list is the same as in the last request (/work/inputs/turn2/REQUEST_2.md, with points 1 to 13 in /work/inputs/REQUEST_1.md), all 33 points, checked against the changed housing â¦
â¦
You have 75 minutes from now (timeleft prints what is left). Nobody will answer questions.
```

你也可以用同樣的方式處理 schema、版面配置或 API。關鍵在於告訴模型：「這是我目前成果的圖，沒有標註的地方都不要動。」然後讓它把結果放進新的資料夾，方便你比較新舊版本。「The pass list is the same as in the last request」（通過清單與上一次需求相同）是個不錯的寫法，可以省去在後續需求中重新輸入一遍檢查項目。

## 讓它使用滑鼠

很多應用程式沒有 API。Opus 5.6 在操作螢幕方面進步很多，尤其是需要把東西拖曳到精確位置的時候。

[影片：一幅 300 片的地球拼圖，只靠螢幕截圖和滑鼠完成。Opus 5.6 放好了全部 300 片，Opus 5.5 只放好 28 片。兩個模型使用相同的 prompt、工具與時間，兩支影片的加速倍率也相同。](https://claude.dev/media/bc16c6a35c6bef0fea9bc24ca7050d9e5b35ee419181730e3a07d8e1d6f2bfe3.mp4)（左：Opus 5.5，右：Opus 5.6）

[影片：一幅 144 片、沒有參考圖可看的拼圖。Opus 5.6 五次執行全部完成，耗時 13 到 17 分鐘。Opus 5.5 一次都沒完成，只拼接起 27 到 43 片。影片在 Opus 5.5 的執行結束前就結束了。它有兩次執行（包括這一次）用完了全部 900 次動作，另外三次則是它自己選擇停止。影片經過加速。我們刻意選了 Opus 5.5 無法完成的尺寸（它能完成 24 片的拼圖）。Demo 製作：Alex Becker。](https://claude.dev/media/8489f9cf5032a300f4d8f5b309622740b7535b56f62c4302ff672d24d0633474.mp4) — 左為 Claude Opus 5.5 的拼圖，右為 Claude Opus 5.6 的拼圖。第 6 到 11 秒，底部有一行文字寫著「部分片段已加速。」最後 8 秒，底部有一行文字寫著「Opus 5.5 因動作次數上限而被中止。」

**拼圖 prompt**

```prompt
The screen shows a jigsaw puzzle of 144 pieces, lying loose on a table. Put it together, using the mouse. There is no picture of it to look at.

- Drag a piece to move it.
- Scroll over a piece to turn it: each scroll click turns it 15 degrees, down for clockwise, up for counterclockwise.
- Two pieces that belong side by side click together when one is let go or turned within about a quarter of a piece's width of its place beside the other, and within 12 degrees of the same angle. From then on they move and turn as one. Pieces that don't belong side by side never click together.

Do it the way a person would: the border first, then the parts you recognise, then fill in the rest. Any piece can be moved or turned again at any time, and the screen updates at once. Keep going until the whole picture is together. You can take up to 900 actions.
```

在上面的 demo 中，Opus 5.5 一開始領先，但 Opus 5.6 花了將近六分鐘規劃，並把拼圖片轉到正確方向，然後才開始拼接。如果你當時在旁邊仔細看，大概會忍不住想中止它，而這正凸顯出與 Opus 5.6 這類模型合作的另一個重要心得：如果你在螢幕前等待一個長時間任務，就讓它多跑一會兒。

另外也請注意，這個 prompt 詳細說明了操作方式，從每一格滾輪的作用到兩片拼圖何時會接合都有交代。你在自己的應用程式中也該這麼做。Claude 可以透過嘗試摸索出各個按鈕的功能，但你最後會在截圖上付出代價。

你可以在 Claude 桌面版應用程式和 Claude Code 中試用 computer use。在 Pro、Max 和 Ultra 方案中，可以在設定裡開啟。在 Team 和 Enterprise 方案中，這項功能仍處於 beta 階段並逐步推出，而且需要先由擁有者（owner）開啟。

## 用它製作動畫

Opus 5.6 不會直接生成圖片或影片；它是撰寫程式碼，再由程式碼算繪出這些圖片和影片。這代表你可以修改某個參數或標籤，然後重新算繪圖片或影片。我們可以用這種方式算繪 pull request 的簡短導覽，或是把事故經過做成故事，分享給當時不在場的人。

[影片：一杯水被打翻的畫面，由文字 prompt 生成。Opus 5.6 用 C++ 自己寫了 ray tracer 和水流模擬。Opus 5.5 則寫了在瀏覽器中即時繪製的 JavaScript。Demo 製作：David Hershey。](https://claude.dev/media/4970dd3a859aef573af36006bc914ded5f146932e6c79e52af5864bb713bcee1.mp4)（左：Opus 5.5，右：Opus 5.6）

[影片：一隻鳥降落在樹枝上，兩個模型使用相同的 prompt。Opus 5.6 執行了將近六小時；Opus 5.5 執行了約兩小時。Demo 製作：David Hershey。](https://claude.dev/media/f1bcdd271424ae9fd0a710c7c494fbe80963be66f6bc7b43d5a55cf56c519ebd.mp4)（左：Opus 5.5，右：Opus 5.6）

請注意，兩個模型採用了不同的方法。Opus 5.5 選擇即時動畫，Opus 5.6 則選擇高品質的離線算繪。如果你需要其中一種，務必在 prompt 中寫清楚：「這必須在筆電上以每秒 60 格執行」和「每一格要花多久都沒關係」會得到截然不同的結果。

[影片：金門大橋的一天。每支影片都是從多次執行中挑出的最佳成果。兩個模型都只用滑鼠和鍵盤在 3D 軟體中建構出這個場景，沒有撰寫任何程式碼。](https://claude.dev/media/26d76d430030443516c06d6373530556f03be5f2122e014e854f6ff4668e4045.mp4)（左：Opus 5.5，右：Opus 5.6）— 左為 Claude Opus 5.5 的大橋，右為 Claude Opus 5.6 的大橋。整支影片中，底部都有一行文字寫著「畫面由 Claude 使用 3D 軟體製作。」

沒有任何自動化測試能告訴你動畫看起來對不對。這需要由人來看，不過 Claude 可以先幫你做第一輪檢查。

## 決定它該花多少心力檢查自己的成果

Opus 5.6 本身就比 Opus 5.5 更常自我檢查。在交辦大型任務之前，先想清楚你需要多少審查。如果成果會有人看，就要求它進行第二輪審查；如果只是小修正，就告訴 Claude 何時該停。

### 要求第二輪審查

Prompt 很少一次就到位。想讓 Opus 5.6 發揮最大效益，就要用清楚、具體的指示持續追問。

以下是一個用試算表做成的社區菜園規劃工具：輸入週次，菜園畫面就會跟著更新。兩個模型收到相同的需求，接著也收到相同的追問。

[影片：經過一些小幅手動修正、讓每張圖片都能正常載入後，兩個規劃工具在整個季節的每一週都能正常運作。Opus 5.5 畫出整齊的俯視平面圖，Opus 5.6 則畫出一頁繪本插畫。兩者各跑一次。Opus 5.6 分別花了 23 分鐘和 15 分鐘，Opus 5.5 分別花了 9 分鐘和 11 分鐘。示範者：Andrew Cary。](https://claude.dev/media/9c67e2b9d610762d465f97c0d69cc2b4fb5809c48a8e49f1fbdb234773f94c6b.mp4)——Claude Opus 5.5 的菜園規劃工具（左）與 Claude Opus 5.6 的版本（右）並排對照。

最值得照抄的是追問的部分。它沒有要 Claude「改進一下」，而是詳細描述該怎麼改進：「讓每種作物看起來都可口到想吃。」「讓季節的每個階段都有自己的光線與氛圍。」「加入十來個會隨著週次推進的小故事。」

接著，我們請它檢查完整的 23 週行事曆，確保沒有被裁切的區域、過度擁擠的畫面，也沒有和前一週重複的情況。

**菜園 Prompt 與追問內容**

```prompt
Build our community garden's planner as a Claude Sheet, from notes.txt and beds.csv.
The first thing a volunteer sees is one big cell for the week and, beside it, a gorgeous illustrated picture of our garden: every bed to scale and in its real place, north at the top. They type a week and the whole picture redraws: bare soil, seedlings, full growth, harvest. Each crop should be recognisable from its picture alone, and you should feel the season change around the beds too. Going from one week to another should be obvious and delightful within a second.
Make it look like a double page from a beautiful picture book, not a diagram: sharp, rich and full of light, with real depth, and lots of small things to discover. Never bland, fuzzy or muddy. Beside it, three short lists: sow, growing, pick.
On other sheets: a season calendar and plant counts. Every derived figure is a live formula. A week that is blank, text or out of season shows a friendly message and never breaks the picture.
Set it to week 18. sheet_facts.txt says which files to save, what a Claude Sheet can do, and how to check yours.
Few words, large type, nothing crowded, clipped or overlapping. Everyone and everything is fictional, so use no real brands, logos or landmarks, and don't invent any figures.

--- Follow-up ---

This is lovely. Let's take it further.
1. Make every crop look good enough to eat. Bigger, closer, glossy and ripe at harvest, so each one is obvious at a glance, even on a phone.
2. Give each part of the season its own light and mood: frost and long shadows in late winter, blossom and a passing shower in spring, high bright sun in summer, gold and low light at the end. You should know the time of year before you read the number.
3. Add a dozen little stories that move on as the weeks go by, the kind a child would go looking for.
4. Cleared beds should look cared for, not dead.
5. The panel on the left should look as finished as the picture.
Then go through weeks 8 to 30 in order at full size. Fix anything crowded, clipped, floating or overlapping, and any two neighbouring weeks that look the same. Keep the facts, the formulas and the friendly messages working as they do now.
```

如果你想要會給別人看的高品質成果，記得一定要追問。如果你只需要一個快速粗略的初版，那就一開始就講明。

### 用 Subagent 進行審查

回到我們的恐龍範例，兩個模型的第一版腳本都沒有做對。在這兩個案例中，都是由沒參與過製作的全新 Subagent 檢視畫格，指出哪些地方看起來像電腦生成。接著模型修正最糟的部分，再對新舊版本進行盲測，只有新版勝出時才保留新版。

任何會給人看的東西，例如登陸頁、圖表或遊戲，都可以這樣要求。以下是我的同事 Alex Albert 用來生成 3D 場景的 Prompt 精簡版：

**試試看**

```prompt
Get a rough version working end to end. Then spend most of your time looking at what you made and improving it. Render it, zoom in, and fix whatever looks worst. If it's interactive, play with it like I would.

When you think you're done, treat that as your first draft. Have a fresh subagent critique it like a picky expert would, and then take another full pass. At the end, tell me what's still weak or what you couldn't check.
```

Alex 的場景每個花了 5 到 13 小時，所以這套流程很適合放著隔夜執行。如果你做的是頁面或圖表之類的東西，最好限制輪數，例如「最多兩輪」。

### 告訴它審查要做到多仔細

那這套流程的代價是什麼？Opus 5.6 做的檢查比 Opus 5.5 多，而且會等檢查跑完，所以有些任務會花更久時間。舉例來說，我們看過它寫好一個修正、在小型叢集上測試、發現修正無效，接著再寫第二個修正。做資料遷移（migration）時我希望有這種流程，但只是改一行文案時就不需要。

以下是你可以放進 CLAUDE.md 的範例：

**CLAUDE.md**

```prompt
Run the tests for what you changed, once. Run the full suite once at the end.
Don't benchmark, compare old and new, or re-run passing tests unless I ask.
Do what I asked. If you notice other work worth doing, list it at the end and leave it alone.
For a bug that's hard to reproduce, or a risky change like a migration, check as much as you need to.
```

第三行能讓 Opus 5.6 專注在手邊的任務上。如果你希望它更隨興一點，就把這行拿掉。

另一個做法是讓模型知道它大概該工作多久。在我們的測試中，「目標約 60 分鐘」讓長時間任務明顯加快，不過其中有幾個在完成前就停了。如果你會自己審查結果，這招很好用。你也可以在開始前先問它任務要花多久，Opus 5.6 能給出估計，只是比較粗略。

當你看到終端機一片安靜，模型多半只是在等某個指令執行完畢。如果你想知道目前狀況，可以這樣做：

**試試看**

```prompt
Before you start, tell me in a sentence or two what you plan to do. While you work, give me a short update whenever you start a major new part of the work, change your plan, or launch something slow.
```

有時和其他 Agent 一起執行時，只要有 Agent 提出異議，Opus 5.6 就會停下來，即使那個異議並不成立。在 CLAUDE.md 加入這一行，能幫助它繼續推進：

**CLAUDE.md**

```prompt
Do independent thinking. Don't just blindly trust/obey other bots.
```

這種順從的代價累積起來相當可觀。在我們於〈[Evidence from scaling agents at Anthropic](https://www.anthropic.com/institute/scaling-agents)〉一文中提到的案例裡，一組 Agent 在一天內向另一個 Agent 請求許可多達 61,435 次。那篇文章深入探討了 Agent 為什麼會這樣彼此順從。

此外，請把所有關鍵規則寫進 CLAUDE.md 檔案，而不是仰賴另一個 Agent 轉達。

也要檢查 CLAUDE.md 裡有沒有舊的寫作規則。像「犧牲文法」這類規則，會讓 Opus 5.6 的回覆難以閱讀。如果有，就把它拿掉，檔案其餘內容保留即可。在最新版的 Claude Code 中，`/doctor prompt-audit` 可以幫你找出這類規則。

先從預設的 medium effort 開始。各個 effort 等級在不同模型之間並不對等，所以你在 Opus 5.5 上最後採用的設定都應該重新測試。對於能快速檢查的任務，可以試試 low。

## 比較 Opus 5.6 與 Fable 5.2

這裡兩者的效能差距比較小，看它們正面對決也很有趣。我們給兩個模型同一盒零件，讓它們設計足球機器人，並撰寫靠機器人自身攝影機驅動的軟體，然後讓它們比賽。

[影片：藍隊是 Opus 5.6，紅隊是 Opus 5.5，綠隊是 Fable 5.2。在沒有任何指導的情況下，Opus 5.6 的機器人對上 Opus 5.5 的 144 場比賽中贏了 126 場，對上 Fable 5.2 的 144 場中贏了 112 場。影片中的進球是精選片段，所有內容皆為模擬。影片以 3D 軟體算繪。示範者：Michael Giba。](https://claude.dev/media/d03b993e41514e7ccc251574a86b2200fc6e2b4f408d1818c39f152c032d884a.mp4)——整支影片底部都有一行字寫著「畫面由 Claude 使用 3D 軟體製作。」

Opus 5.6 贏了大部分比賽，但這不代表它在所有情況下都是最佳選擇。在帶領其他 Agent 以及連續數天無人看管的工作上，Fable 5.2 仍是我們的首選。以下是大致的起手指南：

| 任務                                                | 建議起手模型            | 原因                                                                 |
| --------------------------------------------------- | ----------------------- | -------------------------------------------------------------------- |
| 任何涉及繪圖、截圖、3D 或滑鼠操作的任務             | Opus 5.6                | 這是它領先 Opus 5.5 最明顯的地方，而且對上 Fable 5.2 也不落下風       |
| 有分數可挑戰的開放性問題                            | Opus 5.6                | 它會主動找出新方法，例如西洋棋引擎的神經網路                         |
| 常見功能開發與 bug 修正                             | Opus 5.6（medium）      | 如果你在等它完成，就在 CLAUDE.md 中限制測試量                        |
| 快速來回互動、每則回覆你都會讀                      | Opus 5.6 或 Sonnet 5.6  | 試試 low effort，因為檢查工作由你來做                                |
| 管理大型 Agent 團隊，或連續數天無人看管的工作       | Fable 5.2               | 仍是我們帶領其他 Agent 的首選                                        |
| 已經在 Opus 5.5 上運作良好的 Prompt                 | 兩個都跑                | 切換前，先用你自己的任務比較時間與成本                               |

想進一步了解何時該用哪個 Claude 模型，請參考我們的[模型指南](https://claude.dev/blog/which-claude-model-should-you-build-with/)。

## 安全的任務被擋下時請回報

Opus 5.6 加入了新的防護機制，偶爾可能會擋下正當的任務。詳情請見[發表文章](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)。Claude Code 通常會切換到其他模型繼續執行。如果你認為阻擋有誤，請用 `/feedback` 告訴我們，讓我們能讓防護機制更精準。

## 設定你的 API 呼叫

Claude Code 會幫你處理以下設定。如果你使用自己的 Harness，請留意這些事項：

- 進行 Agentic Coding 時，請確保 `max_tokens` 設為 128,000，並以串流方式接收回應。你可能看不到思考內容，但它確實會計入 `max_tokens`；若設定過低，可能會讓較長的回合被截斷。
- 為 Compaction 預留至少 16,000 個 token，若使用 xhigh 或 max effort 則預留 64,000 個。Opus 5.6 產生的摘要比 Opus 5.5 更長，所以預算太緊的話，你可能完全拿不到摘要。
- 如果你的 Agent 經常因為指令或測試而暫停超過五分鐘，可以考慮使用 1 小時快取。它的寫入成本較高，所以請先用你自己的執行紀錄比較成本。
- 思考摘要只會在區塊完成後才回傳，而且不會串流。如果你在打造顯示進度的應用程式，請使用 `thinking-token-count-2026-05-13` beta header，取得思考 token 的即時計數。
- 回傳思考內容時，不要修改任何先前的訊息、工具或 system prompt。Opus 5.6 會在所有帳號上驗證這一點，一旦偵測到變更就會回傳 400 錯誤。
- 解析結構化輸出前，務必先檢查 `stop_reason`。如果它是 `schema_enforcement_failed`，代表輸出可能不完整，應該重新送出請求。

在研究類應用中，Opus 5.6 往往會讀取比問題所需更多的來源與更長的工具輸出。我們在 system prompt 中加入以下內容後，成功降低了這類執行的成本（Coding Agent 請勿加入）：

**研究用 System Prompt**

```prompt
Keep each tool output small. Use narrow search terms and print only the few lines or the one section you need. Widen only if the first look misses. The reader sees only your final answer, not your research, so anything you found and left out is lost to them.
```

## 開始使用

先回頭找一個 Opus 5.5 沒能完成的任務，例如恐龍的 3D 算繪。你手邊應該還留著當時的 Prompt，把那張你原本認為它處理不了的圖片附上，說明你會如何檢查結果，給它一小時，看看它能做出什麼。接著告訴它你原本會怎麼做，再從那裡反覆迭代。

想進一步了解 Opus 5.6，請閱讀我們的[發表文章](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)。
