# FH Skills

[**fh-note**](skills/fh-note/SKILL.md) 用一个具体问题，帮你把一条随手记、一段摘录或一次经历变成自己的知识卡。没有知识库也能用。

## 30 秒上手

**1. 安装**　把下面这段发给能安装技能的 AI 助手。只有聊天窗口的话，可以直接用[免安装提示词](skills/fh-note/templates/prompt-only.md)。

```text
请帮我安装完整的 fh-note。如果已有同名技能，请保留原版，不要覆盖。
https://github.com/itsrichardfu/fh-skills/tree/main/skills/fh-note
```

<details>
<summary>也可以用一行终端命令安装（需 Node.js）</summary>

```bash
npx skills add itsrichardfu/fh-skills --skill fh-note
```

只在当前项目使用就选 `Project`，想跨项目使用就选 `Global`。如有同名定制版，取消覆盖。若提示额外安装 `find-skills`，可以选 `No`。

</details>

**2. 试一句**　装好后，在新对话里发这句话，或者换成你自己的笔记。

```text
用 fh-note 帮我消化一下这条笔记。开会时大家都说没问题，到了周五我还是要一个个催进度。
```

**3. 回答一个问题，拿到第一张卡**　对话可能这样展开。

> **fh-note**　假如你明天就休假，今天散会前，你最想听见接手的人亲口说出哪句话？
>
> **你**　我想听他说“周四下班前我把首版发到群里”。下次散会前，我会请接手的人说一遍交什么、何时交。

你会拿到一张[可以直接复制的 Markdown 知识卡](skills/fh-note/examples/first-note.md)，里面保留你的判断、思考过程和原话。确认后才会保存。

## 已经有知识库，怎么接着聊？

发笔记时加一句“只参考我给你的《交接》这张卡，先别写入”。如果你上次已经想过怎么约定交付，这次的问题就可能变成这样。

> 你在《交接》里已经定了负责人和交付时间。回想最近一次仍要催的任务，它最早卡在哪一步？

这次你可能发现，设计周四才拿到文案，周五就要交成品，光排版却要两天。这个新发现可以[补进原来的卡片](skills/fh-note/examples/connected-note.md)，不用把同一句话再存一遍。

## 卡片存在哪里

- 默认只在对话里出草稿。有写入能力时，由你确认内容和目标位置，再新建卡片或局部更新旧卡。
- 有自己的知识库就沿用原来的格式、目录和链接。没有也能用，第一次想保存时再选一个私人文件夹。[查看读写规则](skills/fh-note/references/knowledge-base.md)
- 同一份素材能反复使用。只换了说法就不再存一张，也不刷新原卡日期。原始记录保留原话，AI 的补充会单独标明。
- 只识别[能核对出处的思维模型](skills/fh-note/references/model-matching.md)，包括已有的个人模型笔记。没有依据就写“暂无明确对应”。
- 运行时无需脚本，不用额外注册账号。能否读写文件、核实外部出处，取决于你使用的工具和授予的权限。请把私人材料留在自己的环境里。

## 更新与检查

当前版本为 **0.1.0**。更新时可把下面这段发给助手。

```text
请对照 https://github.com/itsrichardfu/fh-skills/tree/main/skills/fh-note 检查 fh-note 的版本。
同版不动。若本地有定制或来源不明，先给我看差异。仅对未改动的旧版，先备份到技能搜索目录之外，再更新完整目录并回读验证，失败则恢复备份。不要改我的笔记。
```

维护者可在仓库根目录运行 `python3 -B skills/fh-note/scripts/check_sample.py`，离线检查示例结构、问句和引文。脚本只读包内文件，不访问个人笔记。

[MIT License](LICENSE)
