在 GitHub 上新建一个仓库，并把本地已准备好的文件树一次性推上去。适用于连接器缺少「创建仓库」权限、只能写文件的情形。

# 触发条件

- 要把一组本地文件变成一个公开仓库
- 或者调用创建仓库接口返回 `403 Resource not accessible by integration`
- 不适用于：从别处导入已有仓库（用 Import repository）、往已有仓库追加文件（直接推文件即可）

# 输入 / 前置条件

- 网页端已登录目标 GitHub 账号
- 本地文件树就绪，且已排除私密信息（`.env`、`*.key`、`credentials.*`、`_private/` 由 .gitignore 屏蔽）
- 已确定：仓库名、描述、可见性、默认分支名（main）
- 知道 `{{账号名}}/{{账号名}}` 是主页名片仓库：只有同名 + public + 根目录 README.md 才会渲染

# 步骤

1. [人工] 网页右上角 `+` → 新建存储库。填名称、描述，选 Public，**不勾选** Add a README / .gitignore / license。点创建。
2. [AI] 查询确认仓库存在、public、默认分支为 main。查不到就停下来问，不要继续推。
3. [AI] 用文件推送接口一次性提交全部文件，指定 main 分支，提交信息写清这批内容是什么（如 `Init prompts, sops, scripts, configs scaffolding`）。
4. [AI] 拉取远端根目录清单，逐项核对文件数量与名称，确认没有漏推、没有多出初始化文件。
5. [人工] 如果建的是 `{{账号名}}/{{账号名}}`，刷新个人主页确认 README 已渲染。
6. [AI] 本地副本若做过 `git init`，删掉 `.git` 元数据——接口生成的提交历史与本地是两套，留着会导致以后 `git push` 撞上 unrelated histories。

# 验收标准

- 远端默认分支 main 上，文件清单与本地一致，没有多余的初始化文件
- 仓库可见性符合预期（Profile README 必须 public）
- 主页名片（如适用）能正常渲染
- 仓库里没有任何密钥、token 或私密路径

# 例外与回滚

- **403 Resource not accessible by integration**：这是集成缺少「创建仓库」的 Administration 权限，**不是登录过期**。别反复重连授权，直接走第 1 步由网页建库；写文件的 Contents 权限通常是有的。
- **网页建库时误勾了 README / .gitignore / license**：远端会多一个初始提交。最省事的是删掉该空仓库重建，不要试图合并历史。
- **本地已 commit 过**：不要 `git push`。按第 6 步删掉 `.git`，以后以远端为准，改动走 clone 或网页编辑。
- **开过 2FA 后想用命令行推**：账号密码不再可用，需要 Personal Access Token（scope `repo`）。
- **回滚**：仓库刚建、内容刚推且无他人使用时，Settings 底部 Delete this repository 重建即可；一旦开始有真实提交历史，改用新提交修正，别删库。

# 备注

- 来源：2026-11-28 实测跑通，建了 `jwqm999/jwqm999` 与 `jwqm999/ai-workflow-notes`。
- 关键判断：先分清「创建仓库」和「写文件」是两种权限，能省掉一整轮授权折腾。
- 与 `prompts/github-new-account-planning.md` 配对使用：那条负责规划建什么，这条负责把内容推上去。
- 流程有变化直接改本文件，不另开新版本。
