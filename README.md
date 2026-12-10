# ROU Roasters 官網（靜態網站）

純 HTML／CSS，沒有框架、沒有 JavaScript。`site/` 資料夾就是整個網站，丟到 Cloudflare Pages 或 GitHub Pages 都能直接跑。

## 檔案結構

```
rou-roasters-site/
├── README.md
├── site/                      ← 要發布的就是這個資料夾
│   ├── index.html             首頁（最新文章由腳本自動填入）
│   ├── 404.html               找不到頁面（noindex）
│   ├── robots.txt
│   ├── sitemap.xml            由腳本自動產生
│   ├── about/index.html       關於＋我們怎麼查資料
│   ├── blog/
│   │   ├── index.html         文章列表（由腳本自動填入）
│   │   └── taipei-liuzhangli-xinyi-anhe-cafe-map/
│   │       ├── index.html     示範文章
│   │       ├── map-cover.webp / .jpg
│   │       └── summary.webp / .jpg
│   └── assets/
│       ├── css/style.css      全站樣式（顏色、字體都在最上面）
│       └── img/favicon.svg
├── templates/article/index.html   新文章範本
├── tools/build_index.py           更新文章列表與 sitemap
└── .github/workflows/pages.yml    只有用 GitHub Pages 才需要
```

網址都是「資料夾＋index.html」，所以文章網址長這樣：`https://rouroasters.com/blog/文章-slug/`。

## 新增文章

1. 複製 `templates/article/` 整個資料夾到 `site/blog/`，改名成文章的 slug（英文小寫、用 `-` 連接，例如 `why-is-coffee-sour`）。
2. 把圖片放進同一個資料夾，命名成 `cover.jpg`（社群分享用）和 `cover.webp`（網頁顯示用）。建議寬 1080px。
3. 打開 `index.html`，把所有【】的地方換掉，`SLUG` 全部換成資料夾名稱。要改的地方有：`<title>`、description、canonical、Open Graph、Twitter、兩段 JSON-LD、麵包屑、內文。
4. 寫完檢查過，**刪掉 `<meta name="robots" content="noindex">` 那一行**。沒刪就會被當成草稿，不會出現在列表和 sitemap。
5. 在專案根目錄執行：
   ```
   python3 tools/build_index.py
   ```
   它會更新首頁的「最新文章」（3 篇）、`/blog/` 列表和 `sitemap.xml`。電腦有 Python 3 就能跑，不用安裝套件。

更新舊文章時：改內文後，把 `article:modified_time`、JSON-LD 的 `dateModified`、頁面上的「最後更新」三個日期一起改，再跑一次腳本。

不想跑腳本也可以手動：照現有卡片的格式，在 `site/index.html` 和 `site/blog/index.html` 的 `POSTS` 標記之間加一張卡片，再在 `sitemap.xml` 加一個網址。但下次跑腳本時，標記之間的內容會被覆蓋。

## 部署到 Cloudflare Pages

### 方法一：連 GitHub（之後推上去就自動更新）

1. 把整個專案推到一個 GitHub repository。
2. Cloudflare 後台 → **Workers & Pages** → **Create application** → 選 Pages、**Connect to Git**，選這個 repo。
3. 建置設定：
   - Framework preset：**None**
   - Build command：`python3 tools/build_index.py`
   - Build output directory：`site`
4. 部署完成後，到專案的 **Custom domains** 加上 `rouroasters.com`。

如果建置時找不到 python3，把 Build command 留空，改成每次在自己電腦跑完腳本再推上去。

### 方法二：直接上傳（不用 GitHub）

先在自己電腦跑 `python3 tools/build_index.py`，然後：

- 後台：**Workers & Pages** → **Create application** → **Get started** → **Drag and drop your files**，取名後把 `site` 資料夾拖進去，按 Deploy。
- 或用指令：`npx wrangler pages deploy site`

注意：直接上傳建立的專案，之後不能改成連 Git。

以上步驟依 Cloudflare 文件（2026-12-09 查看）整理，後台按鈕名稱可能會改。Cloudflare 現在對新的靜態網站也推薦 Workers Static Assets，用 Pages 一樣可以跑。

Cloudflare Pages 的行為：根目錄有 `404.html`，找不到的網址就會顯示它；`/about/index.html` 會自動轉到 `/about/`。

## 目前的網址：先用 rouroasters.github.io

`rouroasters.com` 還沒買，所以網站目前放在 GitHub Pages 的 **https://rouroasters.github.io/**（repo：`rouroasters/rouroasters.github.io`）。
全站的 canonical、og:url、og:image、JSON-LD、`sitemap.xml`、`robots.txt` 的 Sitemap 都指向這個網址。

網站網址只在一個地方設定：`tools/build_index.py` 最上面的 `SITE_URL`。推上 `main` 後，GitHub Actions 會自動跑這支腳本。

### 買好 rouroasters.com 之後怎麼換回來

1. 把 `tools/build_index.py` 的 `SITE_URL` 改成 `"https://rouroasters.com"`，在專案根目錄跑 `python3 tools/build_index.py`。
2. 到 repo 的 **Settings → Pages → Custom domain** 填 `rouroasters.com`，按 Save。（我們用 GitHub Actions 發布，這種方式 GitHub 不會產生 `CNAME` 檔，repo 裡的 `CNAME` 檔也會被忽略，所以不用放。）
3. 到網域商設定 DNS：
   - `rouroasters.com`（根網域）：加 4 筆 A 紀錄，指向 `185.199.108.153`、`185.199.109.153`、`185.199.110.153`、`185.199.111.153`（GitHub Pages 官方 IP）。
   - `www.rouroasters.com`：加 CNAME 紀錄，指向 `rouroasters.github.io`。
4. 推上 `main`，等 DNS 生效後，到 Settings → Pages 勾選 **Enforce HTTPS**。
5. 之後 `https://rouroasters.github.io/` 會自動轉到 `https://rouroasters.com/`。再到 Google Search Console 驗證新網域，提交 `https://rouroasters.com/sitemap.xml`。

DNS 設定依 GitHub 文件「Managing a custom domain for your GitHub Pages site」整理，設定前再對一次官方文件。

## 部署到 GitHub Pages（備用）

1. 推上 GitHub，到 repo 的 **Settings → Pages**，Source 選 **GitHub Actions**。
2. `.github/workflows/pages.yml` 會在每次推上 `main` 時跑腳本並發布 `site/`。
3. 網站裡的連結都是從根目錄算（`/assets/...`），所以一定要用自訂網域，或 `帳號.github.io` 這種根網址。放在 `帳號.github.io/repo名稱/` 底下，CSS 和連結會壞掉。

## 上線前要做的事

- [ ] 買好 `rouroasters.com`。如果最後用別的網域，全站搜尋 `https://rouroasters.com` 一次換掉，並改 `tools/build_index.py` 的 `SITE_URL`。
- [ ] 到 Google Search Console 驗證網站，提交 `https://rouroasters.com/sitemap.xml`。
- [ ] 準備一張方形或橫式 logo（PNG），放進 `site/assets/img/`，再加到首頁 Organization JSON-LD 的 `"logo"` 欄位。目前沒有放，因為手上沒有 logo 檔。
- [ ] 示範文章的一芯廚房：IG 帳號已停更，但品牌先前已決定保留，網站上維持 7 間。
- [ ] 關於頁要不要寫 AI 工具在流程中的角色：目前是不提 AI 的中性版本，等品牌決定（geo-seo-spec 3.3 建議寫明 AI 使用方式；另外有研究指出揭露 AI 可能降低信任，見 research/claude-ai-trust.md）。
- [ ] 公休日是 2026-12-09 查的，之後重查時更新日期。

## 字體

中文用 jf open 粉圓 2.1（justfont，SIL OFL 1.1 授權，授權全文放在 `site/assets/fonts/OFL.txt`）。設定在 `style.css` 最上面。

- 原本從 jsDelivr 載入完整字體檔（約 4.9 MB，jsDelivr 用 br 壓縮後傳輸約 2.5 MB）。
- 現在改成自己放的子集字體 `site/assets/fonts/jf-openhuninn-2.1-subset.woff2`（約 100 KB），只保留本站目前用到的字和基本英數字，並在每頁 `<head>` 預先載入。
- 子集裡沒有的字會改用系統字（蘋方、Noto Sans TC、微軟正黑體）顯示。**新增或修改文章後，請重跑 `tools/subset_font.py`** 重新產生子集（需要 fonttools、brotli，用法寫在腳本開頭）。
- `font-display: swap`：字體還沒到之前先用系統字。

## 刻意沒做的

- 沒有 FAQ schema、沒有 llms.txt（依 geo-seo-spec：Google 不用 llms.txt；FAQ 版位目前只給政府與健康網站）。
- 作者一律是「ROU Roasters」，沒有個人姓名。
- 沒有 JavaScript。之後接商店（例如 `shop.rouroasters.com`）時，只要在頁首選單加一個連結。

## 文章頁小功能（2026-12-10 新增）

- **還想知道什麼？問答**：文章裡 `<!-- FAQ:START -->…<!-- FAQ:END -->` 是互動問答，`<head>` 裡 `<!-- FAQ-JSONLD:START -->…` 是同內容的 FAQPage 結構化資料。範本裡有空白版本。這篇的問答內容寫在 `tools/faq_block.py`（HTML 和 JSON-LD 從同一份資料產生）。答案只能寫本文已有、查證過的事實。
- **延伸閱讀**：`<!-- RELATED:START -->…<!-- RELATED:END -->` 由 `tools/build_index.py` 產生（其他文章最多 2 篇＋「所有文章與咖啡指南」「關於 ROU Roasters」兩張固定卡片）。新文章從範本複製，標記已經在裡面。
- **回到頂端按鈕與問答的開合**：`site/assets/js/site.js`；文章頁底部要有 `<button class="back-to-top" …>` 和 `<script src="/assets/js/site.js" defer>`（範本已有）。
- **Instagram 官方嵌入**：樣式在 `style.css` 的 `.ig-embed-wrap`，用法範例在範本裡（註解）。
