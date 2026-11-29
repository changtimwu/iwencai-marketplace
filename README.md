# iwencai-marketplace

這是一個 Claude Code plugin marketplace，把 [同花顺问财 SkillHub](https://www.iwencai.com/skillhub) 的 **hithink 系列 skill** 包成 plugin。加入以後，就能在 `/plugin` 裡瀏覽、安裝、移除和更新，不用再去網頁查名稱、再用 `iwencai-skillhub-cli install` 一個一個安裝。

skill 內容全部來自問財 SkillHub，採用 MIT 授權。這個 repo 只負責重新打包，每天自動同步一次。

## 使用前準備

所有 skill 都要用到問財的 API 金鑰，請設定環境變數 `IWENCAI_API_KEY`：

1. 打開 <https://www.iwencai.com/skillhub> 並登入。
2. 點任一個 skill，在「安装方式 → Agent用户」裡複製 `IWENCAI_API_KEY`。
3. 把 `export IWENCAI_API_KEY="..."` 加到 `~/.zshrc` 或 `~/.bashrc`。
   - Claude Code 的 Bash 工具不一定會載入 shell rc。如果出現「API 密钥未设置」，可以從已經設好環境變數的終端機啟動 `claude`。

skill 的 `scripts/cli.py` 只用 Python 標準庫，只要有 `python3` 就能執行。

## 安裝

```text
/plugin marketplace add changtimwu/iwencai-marketplace
/plugin                      # 打開介面瀏覽、安裝 iwencai marketplace 的 plugin
```

也可以直接用指令安裝：

```text
/plugin install hithink-market-query@iwencai
```

skill 會用 `<plugin>:<skill>` 的名稱出現，例如 `hithink-market-query:hithink-market-query`。平常直接用自然語言問就好，Claude 會依照 skill 的說明自動選用。

### 截圖

**1. 加入以後，`/plugin` → Marketplaces 會出現 `iwencai`，並顯示 22 個可安裝的 plugin**

![Marketplaces 分頁](docs/images/01-marketplaces.png)

**2. 在 Discover 分頁搜尋 `iwen`，就能列出所有 hithink plugin，按空白鍵勾選**

![Discover 搜尋 iwen](docs/images/02-discover.png)

**3. 勾選要的 plugin（`[✔]`）後安裝**

![Discover 勾選安裝](docs/images/03-discover-installed.png)

**4. 在 Installed 分頁確認，每個 plugin 都標示 `iwencai · 1 skill`**

![Installed 分頁](docs/images/04-installed.png)

**更新：** 非官方 marketplace 預設不會自動更新。可以在 `/plugin` → Marketplaces 裡開啟 auto-update，或手動執行 `/plugin marketplace update iwencai`。

## 一次裝進 WorkBuddy

WorkBuddy 桌面版沒有第三方 marketplace，「Upload Skill」一次只能上傳一個資料夾。Upload 實際做的事很單純：把資料夾複製到 `~/.workbuddy-ai/skills/<name>/`，再加一個 `_user_meta.json`。`scripts/install-workbuddy.py` 用同樣的方式一次裝好全部的 skill：

```bash
python3 scripts/install-workbuddy.py              # 從這個 repo 安裝 WorkBuddy 還沒有的 skill
python3 scripts/install-workbuddy.py --src ~/.claude/plugins/marketplaces/iwencai   # 改從 Claude Code 已加入的 marketplace 複製
python3 scripts/install-workbuddy.py --update     # 覆蓋已安裝的 skill（保留原本的 _user_meta.json）
python3 scripts/install-workbuddy.py --dry-run    # 只列出會做什麼
```

執行完以後，**完全結束 WorkBuddy（⌘Q）再重新打開**，就能在 Skills → Installed 看到這些 skill。macOS 上實測過：22 個全部出現。

複製過去的是一份副本，不會跟著這個 repo 更新。要更新時，先執行 `git pull`（或在 Claude Code 執行 `/plugin marketplace update iwencai`），再用 `--update` 跑一次，然後重開 WorkBuddy。

## Plugins

| Plugin | 中文名 | 類型 |
|---|---|---|
| `hithink-astock-selector` | 问财选A股 | selector |
| `hithink-basicinfo-query` | 基本资料查询 | query |
| `hithink-business-query` | 公司经营数据查询 | query |
| `hithink-cb-selector` | 问财选可转债 | selector |
| `hithink-etf-selector` | 问财选ETF | selector |
| `hithink-event-query` | 事件数据查询 | query |
| `hithink-finance-query` | 财务数据查询 | query |
| `hithink-fund-query` | 基金理财查询 | query |
| `hithink-fund-selector` | 问财选基金 | selector |
| `hithink-fundcompany-selector` | 问财选基金公司 | selector |
| `hithink-fundmanager-selector` | 问财选基金经理 | selector |
| `hithink-futures-query` | 期货期权数据查询 | query |
| `hithink-futures-selector` | 问财选期货期权 | selector |
| `hithink-hkstock-selector` | 问财选港股 | selector |
| `hithink-industry-query` | 行业数据查询 | query |
| `hithink-insresearch-query` | 机构研究与评级查询 | query |
| `hithink-macro-query` | 宏观数据查询 | query |
| `hithink-management-query` | 公司股东股本查询 | query |
| `hithink-market-query` | 行情数据查询 | query |
| `hithink-sector-selector` | 问财选板块 | selector |
| `hithink-usstock-selector` | 问财选美股 | selector |
| `hithink-zhishu-query` | 指数数据查询 | query |

完整清單以 `.claude-plugin/marketplace.json` 為準，同步時會跟著 SkillHub 新增或移除。

## 同步機制

`scripts/sync.py`（只用 Python 標準庫）負責同步：

1. 從 SkillHub 的公開列表 API 抓 skill 清單：`https://www.iwencai.com/gateway/market/api/v1/skills/square?current=N&size=50`。
2. 篩出名稱以 `hithink-` 開頭的 skill，從 `https://ms.10jqka.com.cn/gateway/market/api/v1/skills/square/download?name=<slug>` 下載 zip。
3. 解壓到 `plugins/<slug>/skills/<slug>/`，產生 `plugins/<slug>/.claude-plugin/plugin.json`，再重新產生 `.claude-plugin/marketplace.json`。
4. 只有內容真的改變才會覆寫。SkillHub 上已經下架的 skill 會被刪除。單一 skill 下載失敗時，保留原本的版本。

`.github/workflows/sync.yml` 每天 01:17 UTC 自動執行，有變更就 commit，也可以在 Actions 頁面手動觸發。

plugin **刻意不設 `version`**，所以 Claude Code 會用 git commit SHA 判斷有沒有更新，同步一有變更，使用者就能拿到新版。`claude plugin validate ./` 會出現「No version specified」的警告，這是預期中的。

手動同步：

```bash
python3 scripts/sync.py              # 同步 hithink 系列
python3 scripts/sync.py --dry-run    # 只列出會同步的 skill
python3 scripts/sync.py --prefix ""  # 同步 SkillHub 全部 skill（包含第三方）
claude plugin validate ./
```

## 注意事項

- 這不是問財官方的 repo。SkillHub 的 API 或下載網址如果改了，同步就會失敗，要修改 `scripts/sync.py`。
- 問財的列表 API 會擋 Python 預設的 User-Agent（回傳 403），所以腳本會自己帶一個 User-Agent。
- 如果你的專案裡已經用 `iwencai-skillhub-cli` 裝過同一個 skill（在 `.claude/skills/` 裡），裝了 plugin 以後會出現兩份，建議只留一份。
