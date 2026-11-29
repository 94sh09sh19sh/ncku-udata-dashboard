# Tableau Public 儀表板製作步驟

## 摘要
- 用 Tableau Public 網頁版（免安裝、免費），預估 1.5–2 小時。
- 資料：上傳 `data/tableau/ncku_dashboard.xlsx`，用到「各校年度摘要」「成大系所學生數」兩張工作表。
- 做 5 張工作表：KPI、學制趨勢、學生與教師指數、研究型大學比較、學科領域分布；再組成 1 個儀表板。
- 目標樣子參考 `docs/preview.png`。
- 介面以英文版為準，括號內是中文版名稱。
- 發布後把網址貼回 README 開頭那一條。

## 0. 準備
1. 到 public.tableau.com 註冊或登入。
2. 上方導覽列 Create ▾（建立）→ Web Authoring（網頁編寫，有的版本叫 Create a Viz），進入網頁編寫畫面。右上頭像選單只有 My Profile／Settings／Sign Out，沒有這個入口。
3. Connect to Data → Upload from computer → 選 `ncku_dashboard.xlsx`。
4. 把「各校年度摘要」拖到畫布。
5. 欄位型別檢查（在資料來源頁的 Fields 表看 Type 欄圖示：`#`＝數字、`Abc`＝字串、`T|F`＝布林）：
   - 「學校代碼」「科系代碼」要是 `Abc`；若是 `#`，點圖示改成 String（數字會吃掉開頭的 0）。
   - 「學年度」維持 `#`。點下方 Sheet 1 進工作表後，若它出現在左欄分隔線下方（Measures 區），右鍵 → Convert to Dimension。
   - 連續／離散不用現在設，之後拖到 Columns 時再右鍵切：折線圖用 Continuous（綠色膠囊），篩選器用 Discrete（藍色膠囊）。
6. 左上 Data（資料）→ New Data Source（新資料來源），再上傳同一個 xlsx，這次拖「成大系所學生數」。

## 1. KPI 卡（工作表名「KPI」）
- 資料來源：各校年度摘要。
- Filters：是否成大＝True；學年度＝113（右鍵 Show Filter，改成 Single Value 下拉）。
- 把「學生數」「全國學生數排名」「研究生占比」「學生數每位專任教師」拖到 Text（文字）。
- Text 編輯成 4 行：Marks 的 Text → 點文字框右邊的「…」開 Edit Label，在每個 `<SUM(…)>` 前後加說明字，例如「學生數 <SUM(學生數)>」「全國排名 第 <SUM(全國學生數排名)> 名」。數字選起來設 20 粗體，說明字 11。
- 研究生占比：右鍵 Format → Number → Percentage，小數 1 位。

## 2. 學制趨勢（工作表名「學制趨勢」）
- 開新工作表：最下方分頁列，在現有分頁右邊的第一個小圖示（New Worksheet）；按兩下分頁改名。
- Filters：是否成大＝True（新工作表不會沿用前一張的篩選器，要重拖）。
- Columns：學年度，拖上去後右鍵膠囊 → Continuous（變綠色）。
- Rows：先拖「大學部及專科學生數」，再把「研究生數」拖到圖左邊的 Y 軸上（出現雙尺規圖示才放開），Tableau 會自動換成 Measure Values，只含這兩個欄位。
- Color：Measure Names。
- Marks 選 Line，開啟 Label → Line Ends，只標最後一點。

## 3. 學生與教師指數（工作表名「學生與教師指數」）
- 最快：右鍵「學制趨勢」分頁 → Duplicate，改名「學生與教師指數」，篩選、軸、顏色、線尾標籤都會一起複製。
- Filters 的 Measure Names → Edit Filter，改成只勾「學生數」「專任教師數」。不要用 Dual Axis（兩個 Y 軸容易誤導）。
- 在 Marks 下方「Measure Values」區的每個 SUM 膠囊上右鍵 → Quick Table Calculation → Percent Difference（差異百分比）；再右鍵 → Edit Table Calculation，Compute Using 選 Table (across)，Relative to 選 First。兩個膠囊都要做。
- 加 0 基準線：左上切到 Analytics 分頁（不是上方選單的 Analysis），把 Summarize 下的 Constant Line 拖到圖上、放進 Table，輸入 0；再點線 → Format 改虛線。
- 線尾標籤改百分比：右鍵 Measure Values 區的兩個 SUM 膠囊 → Format → Numbers → Percentage，小數 1 位。
- Y 軸顯示成 -0.02：網頁版軸的右鍵選單沒有 Format，要右鍵 Rows 上的 Measure Values 膠囊 → Format Number → Percentage，小數 0 位。再右鍵 Y 軸 → Edit Axis，Title 改成「相對 103 學年變化」。不建議隱藏 Y 軸（取消 Show Header），沒刻度很難讀；誤隱藏時右鍵 Rows 的 Measure Values 膠囊勾回 Show Header。
- 線條突然變淡：有東西被選取，點圖的空白處取消選取。
- 0 基準線旁出現「0.0000」：右鍵該線 → Edit Reference Line → Label 選 None。
- 標題：「學生變多、專任教師變少（相對 103 學年）」。

## 4. 研究型大學比較（工作表名「研究型大學比較」）
- Filters：比較組＝True；學年度＝113（和 KPI 共用同一個篩選器：右鍵 Apply to Worksheets → Selected，勾 KPI 和這張）。
- Rows：學校簡稱；Columns：AVG(學生數每位專任教師)。
- 排序：由大到小。
- Color：是否成大（True 藍、False 灰）。
- 開啟 Label，數值顯示到小數 1 位。
- Tooltip 加學生數、專任教師數。

## 5. 學科領域分布（工作表名「學科領域」）
- 資料來源：成大系所學生數。
- Filters：學年度（106–113，Single Value 下拉，預設 113）。之後若讓儀表板的學年度篩選器跨來源套用到這張，要把這張自己的學年度篩選器刪掉，否則兩個條件疊在一起，切到 113 以外就變空白。
- 這份資料只有 106–113 學年，標題註明「106 學年起」。
- Rows：領域；Columns：SUM(學生數)，由大到小排序。
- 建立階層：在「領域」上右鍵 → Hierarchy → Create Hierarchy，把「系所名稱」拖進去，就能點 ＋ 展開系所。
- 版面配合：Fit 要改成 Fit Width（不要用 Entire View），列高才會固定；展開系所時改成捲動顯示，不會把 80 幾個系所擠成一團。工作表上改的不會帶到儀表板，要在儀表板裡點選這張圖 → 右上角的下拉箭頭 → Fit → Fit Width。
- Tooltip 加 SUM(男)、SUM(女)。

## 6. 組儀表板
1. 下方 New Dashboard（新儀表板），Size 選 Fixed 1200 × 900。
2. 版面：
   - 最上面：標題文字「成大校務公開資料儀表板（103–113 學年）」。
   - 第二列：KPI。
   - 中間 2 欄：學制趨勢｜學生與教師指數。
   - 下方 2 欄：研究型大學比較｜學科領域。
   - 最下面：文字「資料來源：教育部統計處大專校院校別／科系別公開資料。陽明交大、清大以合併後學校計算。」
3. 學年度篩選器放右上角。
4. 排版修整：
   - KPI 的 Edit Label 改成一行，4 個數字用「｜」隔開，KPI 列高度壓到約 80；KPI 標題右鍵 Hide Title。
   - 每張圖點選後右上 ▾ → Fit → Entire View，避免出現捲軸、長條被切掉。
   - 右側欄只留學年度篩選器和學制趨勢圖例；「是否成大」圖例刪掉（成大已用藍色標出），再拖窄右側欄。
   - 兩個學年度篩選器：右鍵其中一個 → Apply to Worksheets → Selected，勾「學科領域」；能套用就刪掉另一個，並到「學科領域」工作表刪掉它自己原本的學年度膠囊（見第 5 節）；不能就把兩個都改標題註明作用範圍。
5. 互動：原規劃的 Highlight 動作不做。其他 3 張圖都只篩成大，滑過別校不會有東西亮起，做了沒有效果。

## 7. 發布
1. 發布前：儀表板分頁改名 `Dashboard`（分頁名稱會變成網址的一段，中文會變成 `sheet0`）；把它拖到分頁列最前面；右鍵儀表板分頁 → Hide All Sheets，只留儀表板；停在儀表板分頁再發布。
2. 右上 Publish（第一次用 Publish As），名稱用英文 `NCKUDashboard`（第一次發布的名稱會決定網址，之後改不了；中文會變成一串數字）。
3. 發布後在作品頁按 Edit Details，把 Title 改成「成大校務公開資料儀表板」；只改顯示名稱，不影響網址。
4. 確認公開：右上頭像 → My Profile，作品卡片有出現就代表公開（預設就是公開，新版介面不一定有 Show Viz on Profile 開關）。
5. 複製網址，貼到 README 和履歷。

## 常見卡點
- 中文欄位亂碼：xlsx 不會；若改上傳 CSV，本專案輸出的是 `utf-8-sig`，正常可讀。
- 篩選器無法同時作用在兩個資料來源：兩個來源都有「學年度」欄，在 Data → Edit Blend Relationships 確認用「學年度」對應；網頁版不行的話，兩張圖各放一個篩選器。
- 研究生占比顯示成 0.48：Format 改成 Percentage。
- 頁面重新整理後跳「Missing file … FAKEPATH-…」、資料來源出現紅色驚嘆號：未發布前，上傳的檔案不會留在伺服器。按 Yes，再選一次 `ncku_dashboard.xlsx`；兩個資料來源都有驚嘆號的話，各換一次。
- 防止白做：做完 1–2 張工作表就先 Publish As 一次，之後每做完一段就再發布一次。沒完成前可以到該 viz 頁面把 Show Viz on Profile 關掉。
