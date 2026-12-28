# 代禱牆的資料

網站的代禱牆和島上湖邊用的是同一份資料。程式在 `src/web/3-walk-prayers-bible.js`（網站）和 `src/world/05-prayers.js`、`src/world/97-connect.js`（島）。

## 存了什麼

| 集合 | 欄位 | 說明 |
|---|---|---|
| `prayers` | `text` 內容、`name` 名字（可以空白）、`cat` 分類、`at` 時間（毫秒）、`done` 是否已蒙應允 | 一則代禱。畫面最多讀最近 300 則 |
| `replies` | `pid` 哪一則代禱、`text` 內容、`at` 時間 | 回應 |
| `amens` | `pid` 哪一則代禱 | 「我為你禱告」，一次一筆 |
| `posts` | `title` 標題、`text` 內容、`at` 時間 | 營火旁的見證。畫面最多讀最近 100 篇 |
| `data/users/<使用者>/<編號>` | `own` 是我寫的、`amen` 我按的那一筆 | 每個人自己的記號，別人看不到。用來決定要不要顯示「刪除」和「標為已蒙應允」 |

代禱裡沒有存是誰寫的，只有寫的人自己的記號裡知道，所以只有本人看得到「刪除」。

## 送出前擋下什麼

因為沒有人管理，兩邊的程式都會先檢查，有這些就不送出：連結、電子郵件、電話號碼、台灣身分證字號。規則在 `safe()`，電話號碼的判斷在 `src/i18n/i18n.js` 的 `phone`。

這是寫在網頁裡的檢查，擋的是不小心，擋不了存心繞過的人。

## 放在 claude.ai 上的時候

用的是 claude.ai artifact 內建的資料庫，存取規則是預設值：

- 登入 Claude 的人可以讀。
- 用公開連結進來的外人**只能讀，不能寫**，網站會先說明。能寫的是擁有者，以及被設為可以參與的人。
- 能寫的人，技術上也能改動或刪掉別人寫的。畫面上只讓人刪自己的，但資料庫本身沒有擋。

如果希望每個打開網站的人都能寫，就要換成自己的資料庫。

## GitHub Pages 版

- `server/worker.js` 是伺服器，在 Cloudflare 上叫 `ai-church-prayers`；資料庫是同名的 D1，表格在 `server/schema.sql`。
- `src/pages/backend.js` 是網頁端，`npm run pages` 把它和 `site/` 合成 `dist/`。
- 不用登入。每個瀏覽器有一把自己產生的鑰匙，有它才能刪自己寫的；清掉瀏覽器資料或換裝置就不能刪了。伺服器只存鑰匙的雜湊，不會告訴別人是誰寫的。
- 個資與連結、字數、只能刪自己的，都在伺服器檢查。代禱的主人刪除時，底下的回應會一起刪。
- 同一個網路位址十分鐘最多寫 12 則、一天 60 則。只留位址的雜湊，滿一天之後，下一次有人寫入時清掉。
- 新的代禱最慢 20 秒會出現在別人的畫面上。還沒有做「看見島上其他人」。
- 改了 `server/worker.js` 不會自動上線，要另外部署到 Cloudflare；`SALT` 是伺服器的密語，不在這裡。

## 接自己的資料庫

程式只透過 `window.claude.use(名稱)` 拿東西，拿不到就當作沒有連線：牆上會顯示「要登入 Claude 才看得到」，其他部分照常運作。所以只要在載入 `site.js` 之前，自己放一個 `window.claude` 就行。介面跟 Firebase 的 Firestore 很像：

```js
window.claude = {
  use: async name =>
    name == 'db' ? {
      collection: path => ({
        orderBy, limit,            // 回傳同一種東西，可以一直接下去
        doc: id => …,              // 沒給 id 就自己產生一個
        onSnapshot: (next, error) => …,   // next({ docs: [{ id, data: () => ({…}) }], metadata: { fromCache: false } })，回傳「取消訂閱」的函式
      }),
      doc: path => ({ id, set, update, delete }),
    } : name == 'user' ? {
      id: async () => '這個人的編號',
      can: async () => true,       // 回傳 false 就變成只能讀
    } : null,                      // 'room' 是看見島上的其他人，沒有也沒關係
};
```

可以直接照著改的例子在 `tools/lib.js` 的 `FAKE`，那是檢查時用的假資料庫，全部放在記憶體裡。

`room` 需要兩個方法：`presence({ x, y, z, r })` 送出自己的位置，`onPeers(next)` 收到 `{ peers: [{ peer: '編號', kind: 'viewer', presence: { x, y, z, r } }] }`。

換成自己的資料庫時，請在資料庫那一邊也設好規則：只能新增、只能改和刪自己的、字數上限（畫面上是代禱 600 字、名字 20 字、回應 300 字、見證標題 40 字和內文 4000 字）、同一個人多久能寫一次。只靠網頁擋是不夠的。
