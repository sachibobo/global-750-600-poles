# 推送到 GitHub（本地已完全就绪）

仓库内容已在本目录搭好并通过本地验证（19 个页面、链接零断链、CSV 23 列全对齐）。
本机没有任何 GitHub 凭据，所以最后一步由你执行。全程约 5 分钟。

---

## 第 1 步：确认 GitHub 账户名

你的邮箱 `jktsjisgeo@hotmail.com` 对应的 GitHub 用户名需要确认。
打开 https://github.com/settings/emails —— "Main email" 那一栏旁边显示的就是用户名（profile 页面 URL `github.com/<用户名>` 也是）。
下面用 `<你的用户名>` 代替它。

## 第 2 步：安装并登录 GitHub CLI

```bash
# macOS
brew install gh

# 登录（浏览器授权，勾选 repo + workflow 权限）
gh auth login
```

登录时选：`GitHub.com` → `HTTPS` → `Login with a web browser`。
如果 brew 不可用，也可到 https://cli.github.com 下载安装包。

验证：`gh auth status` 应显示 `jktsjisgeo@hotmail.com` 或你的主邮箱。

## 第 3 步：建公开仓库并推送

```bash
cd /Users/sachi/WorkBuddy/2026-12-04-12-51-01/global_750_600_poles

# 用你的用户名替换 <你的用户名>；仓库名可按喜好改
gh repo create <你的用户名>/global-750-600-poles \
  --public \
  --description "Global 750–600 Ma paleomagnetic pole compilation" \
  --source=. \
  --remote=origin \
  --push
```

`--source=.` 会把当前目录全部内容作为首次提交推上去；`--public` 建公开仓库。

## 第 4 步：开启 GitHub Pages

```bash
gh api -X PATCH repos/<你的用户名>/global-750-600-poles \
  -f 'homepage_url=https://<你的用户名>.github.io/global-750-600-poles/' \
  -f 'has_pages=true'
```

然后到仓库网页 → Settings → Pages → Build and deployment：
- Source 选 **Deploy from a branch**
- Branch 选 **main**，目录选 **/(root)**
- Save

约 1–2 分钟后站点上线：
**https://<你的用户名>.github.io/global-750-600-poles/**

## 第 5 步：验证自动重建

推一个空改动触发 Actions：

```bash
cd /Users/sachi/WorkBuddy/2026-12-04-12-51-01/global_750_600_poles
git commit --allow-empty -m "Test rebuild workflow" && git push
```

到仓库 Actions 标签页确认 "Rebuild pole pages" 跑绿。以后只要改 `data/` 或 `scripts/` 并推送，页面会自动重建提交。

---

## 仓库里已有什么

| 路径 | 内容 |
|---|---|
| `data/global_poles_750_600.csv` | 12 极、23 列、6 板块，UTF-8 源数据（**唯一需要编辑的数据文件**） |
| `scripts/seed_data.py` | 从已审核记录确定性重建 CSV |
| `scripts/rebuild.py` | 从 CSV 重建全部页面 |
| `index.html` | 首页：概览、覆盖统计、来源、质量分级 |
| `pages/pole_compilation.html` | 可搜索极点表 |
| `pages/interactive_pole_map.html` | D3 正交投影交互极位图（拖拽旋转、悬停详情） |
| `pages/paleolatitude.html` | 极纬度 vs 年龄散点图 |
| `pages/revisions_and_additions.html` | 变更记录 |
| `pages/resources.html` | 源数据库与质量框架链接 |
| `pole_assessments/*.html` | 每极一页评估记录（12 页） |
| `.github/workflows/rebuild.yml` | 数据变动时自动重建 |
| `README.md` | 项目说明、结构、使用约定 |

## 数据诚实性约定（已内建）

- 每条极保留 `Source_database` + `Source_record`，可回溯到原始表行/CSV 行号。
- 源库没给 Q/R 子项的（Baltica B9/B10），标 `—`，不臆造。
- 763 Ma 的 Liantuo 极超出名义 750 Ma 上界，保留并在首页/README 显式标注为 Tonian–Cryogenian 锚点。
- Egersund 修正极替代 Walderhaug 2007 旧极（约 42° 位移），旧值记录在 assessment note 里。
- 首页警告：Baltica 在 848–680 Ma 无可靠极，不插值；极纬度 ≠ 站点古纬度；跨板块 TPW 检验须先转共同参考系。

## 如果需要我继续

装好 `gh` 并登录后把你的 GitHub 用户名告诉我，我可以直接把仓库建好、推送、开 Pages，并把上线地址发你。
