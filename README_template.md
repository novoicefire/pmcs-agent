# PMCS Agent —（第 X 組｜Team X）

> 本檔是 README 範本。完成專案後改名為 `README.md`，並把（ ）內的文字換成你們的內容。**只寫組別代號，不寫姓名**（PRD D32）。
> This is a README template. Rename it to `README.md` when done and replace the text in ( ). **Team number only, never names** (PRD D32).

**台灣上市櫃公司分析與 PM／PjM 職缺探索｜Taiwan-Listed Company Analysis & PM/PjM Job Explorer**

- 焦點公司 Focal company：（公司名稱與代號）
- 競爭對手 Competitors：（1–3 家）
- 分析主題 Theme：（例如 AI 相關產品）
- 網站 Website：（GitHub Pages 網址）
- 主力 AI 工具 Lead AI tool：（例如 Claude Code／Codex／Google Antigravity）

> 本網站僅供學習用途，不構成投資或求職建議。| For learning purposes only; not investment or career advice.

---

## 1. 安裝（全程不需終端機）｜Installation (no terminal needed)

請只從**官方網站**下載。| Download only from **official websites**.

| 軟體 Software | Windows | Mac |
|---|---|---|
| Python 3.12 以上 | 從 python.org 下載安裝程式；安裝時勾選「Add python.exe to PATH」 | 從 python.org 下載 macOS 安裝程式，依畫面完成 |
| GitHub Desktop | 從 desktop.github.com 下載安裝 | 同左 |
| 主力 AI 工具 Lead AI tool | 依所選工具官方說明安裝桌面應用程式 | 同左 |

**資安設定（M0 必做）｜Security settings (required in M0)**

1. 先到 GitHub 網站的帳號設定 → Emails，勾選「Keep my email addresses private」，取得 noreply email；再到 GitHub Desktop 的 Git 設定（Windows：File → Options；Mac：GitHub Desktop → Settings）改用這個 email。
   On the GitHub website, open account settings → Emails and tick "Keep my email addresses private" to get a noreply email; then use it in GitHub Desktop's Git settings (Windows: File → Options; Mac: GitHub Desktop → Settings).
2. 確認 `.gitignore` 已在專案資料夾內，**再**做第一次 Commit。
   Make sure `.gitignore` is in the project folder **before** the first Commit.
3. 在 AI 工具中確認**沒有**開啟「全部自動核准」或「完全存取」模式。
   Make sure "approve everything" / "full access" is **off** in your AI tool.
4. 查看 AI 工具的資料使用設定（是否用於模型訓練），依學校規範設定。
   Check your AI tool's data-use settings and follow school rules.

## 2. 申請 FinMind token｜Get a FinMind token

1. 到 FinMind 官方網站註冊並驗證信箱，取得**你自己的** token。
   Register on the official FinMind website, verify your email, and get **your own** token.
2. 把專案中的 `.env.example` 複製一份並改名為 `.env`，在 `FINMIND_TOKEN=` 後面貼上 token。
   Copy `.env.example`, rename it `.env`, and paste the token after `FINMIND_TOKEN=`.
3. **不要把 token 貼進任何 AI 對話、截圖或群組訊息。** 若不小心外洩，立即到 FinMind 重新產生 token。
   **Never paste the token into an AI chat, screenshot or group message.** If it leaks, regenerate it on FinMind immediately.

## 3. 用 AI 代理開啟專案｜Open the project with your AI agent

1. 在你選的主力 AI 工具中，開啟本專案資料夾（`pmcs-agent`）。
   Open this project folder (`pmcs-agent`) in your lead AI tool.
2. 第一句話可以這樣說：
   A good first message:

   > 我是程式初學者，不會用終端機。請先讀 AGENTS.md 與 PRD.md，再從 M0 開始。需要執行的指令請你執行，執行前先用白話告訴我要做什麼。
   > I'm a programming beginner and can't use the terminal. Please read AGENTS.md and PRD_EN.md first, then start from M0. Run any commands yourself, but explain in plain language what you're about to do first.

3. 之後依 PRD 第 10 節的里程碑，一次做一個。
   Then follow the milestones in PRD Section 10, one at a time.

## 4. 換成你的公司｜Switch to your company

1. 把 `config.example.json` 複製一份，改名為 `config.json`。
   Copy `config.example.json` and rename it `config.json`.
2. 修改組別代號、分析主題、焦點公司與 1–3 家競爭對手（代號、中英文名稱、上市 TWSE／上櫃 TPEx）。
   Edit the team number, theme, focal company and 1–3 competitors (code, names, TWSE/TPEx).
3. 請 AI 代理依 PRD 7.1.1 建議每家公司用合併或個體報表，確認後寫入 `config.json`。
   Ask the agent to recommend consolidated or standalone statements (PRD 7.1.1); write them to `config.json` after confirming.
4. 若分析主題不是 AI 相關產品，依 PRD 7.2.1 的格式寫出你們自己的產品判斷原則，並更新 `AGENTS.md` 第 4 節第 5 點。
   If your theme is not AI-related products, write your own judgement rules in the format of PRD 7.2.1 and update item 5 of Section 4 in `AGENTS.md`.
5. 下載年報與法說會 PDF 到 `data/docs/{公司代號}/`；手動蒐集職缺到 `data/jobs/jobs.csv`。
   Download annual reports and investor decks into `data/docs/{code}/`; collect jobs by hand into `data/jobs/jobs.csv`.
6. 依序請 AI 代理執行：抓財報 → 算指標 → 文件摘錄 → 分析與職缺整理 → 網頁 → 部署前資安檢查 → 部署。
   Ask the agent to run, in order: fetch statements → compute metrics → extract documents → analysis and jobs → website → pre-deployment security check → deploy.

## 5. 每天協作｜Daily teamwork

- 開工前：GitHub Desktop 按「Pull」。| Before work: click "Pull" in GitHub Desktop.
- 收工前：「Commit」並「Push」。| After work: "Commit" and "Push".
- 只改自己角色的資料夾（見 `AGENTS.md` 第 6 節）；改 `config.json`、`AGENTS.md` 前先告知全組。
  Edit only your role's folders (see `AGENTS.md` Section 6); tell the team before editing `config.json` or `AGENTS.md`.

## 6. 資料來源｜Data sources

| 資料 Data | 來源 Source |
|---|---|
| 財務資料 Financials | FinMind；TWSE／TPEx OpenAPI |
| 文件 Documents | 公開資訊觀測站（MOPS）年報與法說會資料；公司官網 |
| 總體資料 Macro | （依實際使用填寫，例如行政院主計總處、中央銀行） |
| 職缺 Jobs | 公司徵才頁、104 人力銀行、LinkedIn（手動蒐集公開資訊，以原始網站為準） |

（部署前請確認各資料來源的使用條款。| Check each source's terms of use before deploying.）

## 7. 常見問題｜Troubleshooting

| 狀況 Problem | 處理 What to do |
|---|---|
| 抓資料出現 401／403 | token 錯誤或額度用完；確認 `.env`，稍後再試，不要一直重試 |
| Excel 開 CSV 是亂碼 | 請 AI 代理把 CSV 存成 UTF-8 with BOM |
| 第 4 季營收特別高 | 可能是全年累計數字，請 AI 代理換算成單季（PRD F1-8） |
| 公司是銀行或保險業 | 財報格式不同，不適用本範本，請換一家公司 |
| GitHub Desktop 出現衝突 | 先不要按任何合併按鈕，請負責該資料夾的組員處理，或請 AI 代理用白話說明 |
