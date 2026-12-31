# 用 WorkBuddy 安装和更新 FH Skills

直接把 [首页的指令](README.md#30-秒上手) 发给能访问网络和本地文件的 WorkBuddy 桌面版。每次使用新下载的 main 快照。不会常驻检查更新，也不需要上传笔记。

## 获取当前版本（给 WorkBuddy 执行）

从 [main 最新提交](https://api.github.com/repos/itsrichardfu/fh-skills/commits/main) 读取顶层 sha，或用 Git 查询远端 main。将完整提交号替换到 `https://codeload.github.com/itsrichardfu/fh-skills/zip/<SHA>`，下载并解压到新的临时目录。进入含有安装器和 skills 文件夹的仓库根目录。按提交号下载可避免刚发布时分支 ZIP 仍指向旧内容。无法确认最新提交时请说明，不要把旧包报告为最新版。

## 安装器怎么工作

在解压目录运行 Python 3.8 或更高版本的 `install-workbuddy.py`。Windows 可用 `py -3 install-workbuddy.py`，Mac 可用 `python3 install-workbuddy.py`。只使用标准库。先确认当前用户的 WorkBuddy 数据目录为 `~/.workbuddy`，如果版本或配置使用其他位置，核实实际路径后按下方备用步骤操作。

- 扫描 `skills/` 下的技能，完整复制到用户目录下的 `.workbuddy/skills/<技能名>/`。不改知识库，不执行技能自带脚本。
- 文件内容相同就登记并跳过。由本安装器登记且未改动的旧版，先备份再更新。仓库下架的技能不会被自动删除。
- 本地改过、来源不明或同名链接会保留。遇到这种情况，请 WorkBuddy 对比差异，确认后再决定是否替换。备份和核对记录在 `~/.workbuddy/fh-installer/`。需要恢复时请先备份当前版，将指定备份还原到原位置并核验。
- 下载失败可改用 `https://github.com/itsrichardfu/fh-skills/archive/<SHA>.zip`，同样替换完整提交号。权限不足时报告受阻位置。安装器报冲突时不要用备用步骤绕过保护。

## 备用步骤（给 WorkBuddy 执行）

无可用 Python 时，使用系统内置的文件操作能力。先核实实际的全局技能目录。逐个检查下载包里 `skills/<名称>/SKILL.md` 的 name 与目录是否匹配，完整复制每个新技能文件夹，避免套上仓库外层。每次都重新扫描，不限定技能数量。

首次安装前后逐文件比较相对路径和内容，在技能搜索目录之外保留本次原版快照。更新时内容相同就跳过；仅当本地目录与上次原版快照完全一致时才备份并更新，回读失败恢复备份。没有可核对的基线、遇到链接或发现本地改动时保留并报告。不要自动改用管理员权限。

## 怎样确认成功

分别报告新增、更新、相同、跳过、失败，以及能否在 WorkBuddy 的技能列表看到它们。文件复制成功只代表文件已就位。开新对话后可以试一句：

> 用 fh-reading-filter 判断这段材料值不值得读。只看我贴的内容，不查知识库。材料是「每周复盘先写一个没有达到预期的结果，再回查当时的判断」。

核对是否实际调用了指定技能。未能确认时说明“文件已就位，客户端识别待确认”。
