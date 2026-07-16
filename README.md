# literature-review-workflow skill for codex

## 目录结构
```text
literature-review-workflow/
├── SKILL.md
├── scripts/
│   └── open_lit_pipeline.py
├── references/
│   ├── search-strategy.md
│   ├── evidence-table.md
│   └── review-drafting.md
└── agents/
    └── openai.yaml
```

## 用skill-creator自建一个 Skill
```text
你现在要使用 $skill-creator 帮我创建一个新的 Codex Skill。

技能名称：literature-review-workflow

目标：
创建一个可复用的文献综述工作流 Skill，用于完成：
1. DOI / PMID / 关键词检索；
2. 开放获取 PDF 合法下载；
3. PDF 文本抽取；
4. 文献筛选；
5. 逐篇精读；
6. 证据表生成；
7. 按主题或技术路线生成文献综述草稿；
8. 导出参考文献和过程文件。

要求：
- 先读取 skill-creator 的 SKILL.md；
- 按 skill-creator 的规范初始化 Skill；
- Skill 名称使用 literature-review-workflow；
- 在 Skill 中创建：
  - SKILL.md
  - scripts/open_lit_pipeline.py
  - references/search-strategy.md
  - references/evidence-table.md
  - references/review-drafting.md
  - agents/openai.yaml
- Skill 必须强调合法获取 PDF，不允许绕过付费墙；
- Skill 必须要求保留筛选过程和证据表；
- Skill 必须禁止编造参考文献；
- Skill 默认中文输出；
- 最后运行验证，并告诉我安装路径。
```
