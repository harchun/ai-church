# 做素材的程式

`site/a/` 和 `site/s/` 裡的模型、貼圖、彩繪玻璃、動物、配樂，是用這些 Python 和 C 程式做出來的。留著是為了以後想重做或看當初怎麼做。

**這些不能直接執行**：程式裡的路徑是當時的工作環境（`/home/claude/…`），需要的原始掃描和取樣有好幾 GB，沒有放進來。要重做某一項，先照下表準備原始素材、改好路徑。只是要改網站或島，用不到這個資料夾。

| 資料夾 | 做出什麼 | 需要的原始素材 |
|---|---|---|
| `animals/` | 動物的模型、骨架、毛皮貼圖（`a/z_*`） | 無，全部用程式雕塑 |
| `people/` | 島上的人和衣服（`a/people.json`、`a/pilgrim*`）、主教（`a/bishop*`）、六位有自己長相的村民（`a/village.json`、`a/vil_*`）、「晉升」頁上的人像（`a/face.webp`）。`asm2.py` 組裝、`pack1.py` 和 `packv.py` 打包、`portraits.py` 拍人像 | MakeHuman 的身體與膚色 |
| `statues/` | 大理石雕像（`a/stat.json`、`a/statn.json`） | MakeHuman 的身體 |
| `stained-glass/` | 十二扇窗（`a/g*.webp`、`a/n*.webp`）；`lunette/` 是玫瑰窗與半圓窗（`a/rose.webp`、`a/lun.webp`） | `statues/`、`people/` 的人物 |
| `reliefs-mosaics/` | 青銅門浮雕、聖壇上方的馬賽克、石材（`a/rel*`、`a/apse.webp`） | 無 |
| `covenant-ark/` | 約櫃與基路伯（`a/ark.json`、`a/ark_n.webp`） | Poly Haven 的大理石像（臉） |
| `trees/` | 樹、枝葉貼圖（`a/trees.json`、`a/i_*`、樹皮） | Poly Haven 的樹 |
| `rocks/`、`scans/` | 岩石、石材、地面、草、花、燭台、門（`a/rocks.json`、`a/models.json`） | Poly Haven 的模型與貼圖 |
| `sky-water/` | 雲、水面波紋（`a/cloud_*`、`a/water_n.webp`） | 無 |
| `nave-floor/`、`ishtar-tiles/` | 大教堂地板、伊施他爾門的釉磚（`a/mfl.webp`、`a/ish*`） | 無 |
| `music-sound/` | 配樂、環境聲、腳步（`a/m_*.mp3`、`a/s_*.mp3`） | VSCO 2 CE、game-sound-effects |
| `bibles/` | 各語言的整本聖經（`a/bible.json`、`a/b_*.json`） | 各譯本的原始文字檔 |
| `website-images/`、`map-paper/` | 網站的橫幅、徽章、物件、地圖（`s/`、`a/map.webp`、`a/map_city.webp`）。`city4.py` 把拍好的畫面做成現在網站上的圖，`pins.py` 算旗子的位置 | 從島上拍的畫面 |
| `three/` | 改過的 three.js（`a/three.js`） | three.js r128 |
| `home/` | 東門外的住所、園子、作物、工具與手、背包圖示（`a/farm*`、`a/plant*`、`a/h_*`、`s/h/farm.webp`）。做法和順序寫在裡面的 README | Poly Haven 的模型與貼圖、MakeHuman 的身體 |
| `pack/` | 把模型壓成 `.json`、把畫面轉成 `.webp` | |

用到的套件主要是 numpy、scipy、OpenCV、Pillow、cairocffi、meshoptimizer、scikit-image，有幾個需要 Blender 的 `bpy`；C 程式用 gcc 編成 `.so` 給 Python 呼叫；聲音和影片用 ffmpeg。

素材的授權在 [CREDITS.md](../CREDITS.md)。
