# 東門外的住所與園子

`site/a/` 裡的 `farm*`、`plant*`、`h_*`，還有網站的 `s/h/farm.webp`，是這裡的程式做的。需要 Blender 的 `bpy`，以及 Poly Haven 的模型與貼圖、MakeHuman 的身體（人手）。

照這個順序執行：

| 程式 | 做什麼 |
|---|---|
| `tex.py` | 石牆、灰泥、石板地、木頭、泥土五種可以一直接下去的貼圖。法線圖的藍色是粗糙度 |
| `props.py` | 工具、籃子、家具、雜物、井、石頭、木柴、種子袋，還有握住工具的手。掃描的東西先減面，再收進一張圖集。用到 `hands.py`、`grip.py`、`grip2.py`（手指彎到剛好握住柄）、`tiles.py`（從掃描切出一片片瓦） |
| `ears.py`、`leaftex.py`、`plants.py` | 六種作物各四個階段，和荒地的雜草 |
| `house.py`、`house2.py` | 屋子：牆、屋頂、地板、壁爐、門窗、雜物、家具，和擋光用的外殼 |
| `bake.py 220` | 每個頂點的天光（屋頂破著、修好）和爐火，約四分鐘。屋子的形狀有改才要重跑 |
| `yard.py` | 柵欄、井、寄賣箱、梯子 |
| `pack.py -t` | 收成 `farm.json` 和各張貼圖 |
| `bagpanel.py 1280 110` | 背包打開的那塊皮，二十四格（`a/bag.webp`）。格子的位置和 `src/world/page.html` 的 `.slot`、`92b-farm-hud.js` 的 `bagDraw` 對齊，改了要一起改 |
| `icons.py`、`cutout.py` | 背包裡的小圖示（背包本身也在裡面）、網站上的收成籃子，用同一批模型打光拍的 |

`sheet.py`、`psheet.py`、`hshow.py`、`pv.py` 是用來看成果的。

座標以屋子中心為原點，`x` 往東、`z` 往南、`y` 往上，單位公尺；屋子放在島上的哪裡，寫在 `src/world/18-home-plan.js`。
