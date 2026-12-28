# AI教堂

走得進去的線上教堂。一個網站，加上一座第一人稱的 3D 島。島中央是照啟示錄蓋的聖城：碧玉的城牆、十二座珍珠門、精金的街和生命河，圍著大教堂；城外的園子裡有十戒山、諾亞方舟、分開的紅海、會幕與約櫃、巴別塔和空中花園。還有一面大家一起寫的代禱牆，每寫一則，城裡就亮起一扇窗。

**打開網站：<https://harchun.github.io/ai-church/>**

![聖城圍著大教堂](site/s/b/main_noon.webp)

| 聖城南門 | 生命河大道 | 市集 |
|:---:|:---:|:---:|
| ![聖城南門](site/s/p/gate.webp) | ![生命河大道](site/s/p/ave.webp) | ![市集](site/s/p/mkt.webp) |
| **大教堂** | **紅海分開** | **諾亞方舟** |
| ![大教堂](site/s/p/chapel.webp) | ![紅海分開](site/s/p/sea.webp) | ![諾亞方舟](site/s/p/ark.webp) |
| **會幕與約櫃** | **聖經圖書館** | **巴別塔** |
| ![會幕與約櫃](site/s/p/tent.webp) | ![聖經圖書館](site/s/p/verse.webp) | ![巴別塔](site/s/p/babel.webp) |

- **14 種語言**，跟著瀏覽器自動切換，也能手動選。每種語言都有自己的整本聖經。
- **清晨、白天、黃昏、夜晚**，跟著客人當地的日出日落走。
- **代禱牆**：在網站上寫一則，島上的湖就多一盞燈，城裡也亮起一扇窗。沒有人審核，送出前會自動擋下電話、電子郵件、身分證字號和連結。

## 在自己的電腦上打開

需要 [Node.js](https://nodejs.org/) 20 以上。不用先安裝別的東西：

```
npm start
```

再用 Chrome 打開它印出來的網址。直接雙擊 `index.html` 不行，瀏覽器不讓網頁從硬碟讀模型和聖經。

## 改東西

```
npm install        第一次才需要
npm run build      把 src/ 組成 site/
npm test           檢查有沒有忘記建置、有沒有漏翻
```

改的是 `src/`，不要直接改 `site/` 裡的 `index.html`、`site.js`、`world.html`、`i18n.js` 和 `l/`，那些會被 `npm run build` 蓋掉。

| 資料夾 | 內容 |
|---|---|
| `src/web/` | 網站：網頁分段（`.html`）和程式（`.js`） |
| `src/world/` | 3D 島：程式照編號接成一支，`page.html` 是介面 |
| `src/i18n/` | 介面文字、12 種語言的譯文、經文、語言與時區的判斷 |
| `site/` | 成品，就是線上版的全部檔案。`a/` 是島的模型、貼圖、聲音和聖經，`s/` 是網站的圖和影片 |
| `scripts/` | 建置、檢查、本機伺服器 |
| `server/` | GitHub Pages 版代禱牆的伺服器（Cloudflare Workers ＋ D1） |
| `tools/` | 開瀏覽器檢查整個網站和島、拍照 |
| `art/` | 當初做模型、貼圖、彩繪玻璃、動物、配樂的程式，留著參考 |
| `docs/` | [怎麼改文字、語言和島](docs/editing.md)、[代禱牆的資料](docs/prayer-wall.md) |

### 開瀏覽器檢查

用的是電腦上裝好的 Chrome，代禱用的是假資料，不會寫到真的牆上。

| 指令 | 做什麼 |
|---|---|
| `npm run check:site` | 照客人的走法走一遍網站，再把 14 種語言的每一頁打開，看有沒有漏翻、破版、壞掉的檔案 |
| `npm run check:island` | 走遍島上每個地方、換視角、寫代禱，並量鏡頭會不會抖 |
| `npm run check:prayers` | 在本機測代禱牆的伺服器和兩個訪客互動（需要 Node 22 以上） |
| `node tools/shot.js chapel dusk` | 拍島上的一個地方。後面依序是地方、時辰、語言、檔名 |

## 線上的兩個版本

| | 網址 | 怎麼更新 | 代禱牆 |
|---|---|---|---|
| GitHub Pages | <https://harchun.github.io/ai-church/> | 推上 `main` 就自動更新 | 存在 Cloudflare，不用帳號就能寫 |
| claude.ai | <https://claude.ai/artifact/VgdHEgbWgWaqFedXL78VoL> | 要請 Claude 用 `site/` 更新 | 存在 claude.ai，要登入 Claude，外人只能讀 |

兩邊的代禱是分開的，都沒有放進這裡。資料怎麼存、伺服器怎麼改，寫在[代禱牆的資料](docs/prayer-wall.md)。

## 素材與授權

模型、聲音、字型和各語言聖經的來源與授權在 [CREDITS.md](CREDITS.md)。

程式本身還沒有選授權條款。沒有選之前，別人可以看，但不能拿去用。
