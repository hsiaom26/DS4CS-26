# 建置：環境與編譯流程

遇到問題先看 [troubleshooting.md](troubleshooting.md)。

## 角色分工
- **Build machine**（固定一台）：執行 notebook、編譯 html / pdf、commit、push。
- **其他機器**：只編輯 ipynb、閱讀 html / pdf。

## 新機器設定
需要：git（含 push 權限）、conda 或 Python 3.13、Google Chrome。

```bash
git clone https://github.com/hsiaom26/DS4CS-26.git
cd DS4CS-26
conda create -p .venv python=3.13
.venv/bin/pip install -r requirements.txt -r tools/requirements.txt
```

- 用 `git clone`，不要複製資料夾（容易漏掉 `.git`、`.gitignore`、`.vscode`）。
- 不在 git 裡的資料（`docs/`）要手動複製。2024 教材需要時 clone `hsiaom26/DS4CS-24` 到 `_ref/DS4CS-24`（不上傳）。
- 套件版本是在 Apple silicon Mac 上固定的。
- VS Code：裝 Jupyter 與 Jupyter Renderers 擴充套件，kernel 選 `.venv`。

## 平常流程
改完某章、要發布時，在 build machine 上：

1. pull。
2. 重新執行 notebook（每次都重跑）。
3. 編譯 html / pdf。
4. `check_page.py` 要顯示 OK。
5. commit（含 html / pdf）、push。

任何一步有問題就停下來，不要 push。只想預覽時做到第 4 步即可。

### 一個指令
```bash
tools/sync_build.sh M02_GradientDescent_Training ["commit message"]
```
需在 `main` 且工作區乾淨。若遠端有 `wip/M02` 分支，會壓成一個 commit，推送成功後刪除該分支。

### 分步執行
```bash
.venv/bin/python tools/run_notebook.py notebooks/<章節>.ipynb   # 執行並存回輸出
.venv/bin/python tools/build.py notebooks/<章節>.ipynb          # 重畫概念圖、產生 html 與 pdf
.venv/bin/python tools/check_page.py <章節>                     # 或 --all
.venv/bin/python tools/check_site.py                            # 檢查網站所有連結
```

自學頁（只要網頁）：`build.py ... --no-pdf`。`build.py` 不執行 notebook。

## 工具
| 檔案 | 做什麼 |
|:--|:--|
| `run_notebook.py` | 從頭執行 notebook；有錯就不存檔 |
| `build.py` | ipynb → `html/`、`pdf/`（單一長頁） |
| `embed_figures.py` | 執行 `figures/` 的繪圖程式，把 SVG 嵌進 markdown cell（build 時自動呼叫） |
| `check_page.py` | 未執行的 cell、錯誤或警告輸出、本機路徑、數學式、注入的對話框、動畫、PDF 頁數 |
| `check_site.py` | 網站連結 |
| `sync_build.sh` | pull → 執行 → 編譯 → 檢查 → commit → push |

## 寫 notebook 的約定
- **授課筆記**：`<!-- note: 內容 -->`（冒號與結尾 `-->` 都不能少）。公開版移除，只出現在本機的 `docs/lecture_pdf/`。注意 ipynb 本身是公開的，打開原始碼仍看得到。
- **概念圖**：`figures/<章>/<名稱>.py` 存出 SVG，markdown cell 放 `<!-- figure: M01/data_table | width=700 | alt=... -->`。
- **不公開的圖**：`<!-- private-figure: 名稱 -->`，圖放 `docs/assets/`。
- **隱藏程式**：cell tag `hide-input`（網頁摺疊、PDF 移除）。
- **Plotly 圖**：同時輸出三種格式：`application/vnd.plotly.v1+json`（VS Code，用 setup cell 的 `plotly_native`）、`text/html`（網頁）、`image/png`（PDF）。整份只用一個 plotly.js 版本。
- **下載的資料**放 `data/`，大檔列入 `.gitignore`。

## 尚未完成
- 有些下載檔仍落在 `notebooks/`（已 gitignore）：F14S1940 zip（M08、M09、LM01、D01）、`mnist.npz`（N02、N03）、`pe_samples/`（D01）、ATT&CK xlsx（D05）。
- 有些章節的 Plotly 圖還沒有 VS Code 用的格式（例如 M08、N03）。
- Colab 尚未實測。
