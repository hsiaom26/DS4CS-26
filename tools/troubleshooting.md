# 疑難排解

建置流程見 [build.md](build.md)。

## 顯示問題

### VS Code 打開 ipynb，Plotly 圖是空白
- 原因：VS Code 的 Jupyter Renderers 會先載入 RequireJS，HTML 輸出裡的 plotly.js 被註冊成 AMD 模組，畫不出來。
- 解法：輸出加上 `application/vnd.plotly.v1+json`（setup cell 的 `plotly_native`），並補 `frames: []`（擴充套件內建的 Plotly 遇到 `frames={}` 會出錯）。
- `.vscode/settings.json` 的 `notebook.displayOrder` 讓這個格式優先。改完要重跑該 cell。
- 靠「等 `window.Plotly` 出現」的寫法無效。

### 網頁上 Plotly 圖空白
`plotly.js` 必須在 `require.js` 之前載入。`build.py` 會自動搬移。

### 網頁上出現紅色的 `\textcolor`
nbconvert 用 MathJax 2，沒有 `\textcolor`（VS Code 有）。`build.py` 會換成 `\color`；MathJax 2 不認得的指令只會印成紅字、不報錯，`check_page.py` 會抓。

### 表格裡的公式被斷行
nbconvert 預設開 MathJax 自動換行；`build.py` 會關掉。看到 `MathJax line-break setting not found` 警告時要自己檢查表格。

### 輸出的圖表貼在最左邊、沒有和程式框對齊
`build.py` 的 CSS 讓輸出從程式框左緣開始。nbconvert 的版面用 `display: table`，設 `flex-basis` 沒有效果，要設 `width` / `min-width`。

### PDF 的寬表格右邊被切掉
`build.py` 的 CSS 允許結果表格換行。長的程式行也會自動換行。

### PDF 多出第二頁
列印版面比量到的高度略高。`build.py` 會逐步加高直到只有一頁，做不到就中止。

### 網頁一打開就跳出對話框（XSS）
展示攻擊字串時，pandas Styler 預設不跳脫。用 `.style.format(escape='html')`。`check_page.py` 會偵測對話框。

### 按動畫的 Pause，console 出現 undefined 錯誤
Plotly 的行為，畫面不受影響。

## 建置與環境

### 授課筆記沒有出現在上課版 PDF，卻也沒有報錯
寫成 `<!-- note` 少了冒號，會被當一般 HTML 註解。要寫 `<!-- note: ... -->`。

### build 時找不到 `ipython3` 的語法上色
缺 `ipython`。安裝 `tools/requirements.txt`。

### 執行 notebook 用到錯的環境
`run_notebook.py` 用名為 `python3` 的 kernel。用 `.venv/bin/python` 執行即可；若使用者層級另有同名 kernelspec 會蓋過去（`jupyter kernelspec list` 查看）。

### PyTorch 非常慢
遇過 conda 裝的 PyTorch 矩陣乘法比 NumPy 慢約 13 倍。改用 pip 的 `torch==2.6.0`（`requirements.txt`）。

### `check_page.py` 卡住
每章開新分頁，超過 300 秒會印出卡住的位置後結束。

### `check_page.py` 回報 P03 有 cell 沒有執行
已知的既有狀況（cell 35）。

### UNSW-NB15 下載失敗
來源是 UNSW 的 SharePoint 分享連結，直接用檔案網址會得到 403。連結失效時從官方頁面手動下載，放到 `data/`：
https://research.unsw.edu.au/projects/unsw-nb15-dataset

### 換電腦後 git 不能用
複製資料夾可能漏掉隱藏檔。重新 `git clone`。

## 重跑後數字不一樣
- 耗時欄位每次都不同，屬正常。
- 其他數字有變動時，檢查內文是否引用了它；套件版本或硬體不同都可能造成小差異。
