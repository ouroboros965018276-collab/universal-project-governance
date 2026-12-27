# 通用项目治理 UPG

工程发布版 **3.0.0**。版本以[生成清单](universal-project-governance/VERSION.md)为准，发布、安装和验证状态见[项目状态](PROJECT_STATE.md)。

UPG 帮助不同 Agent 和工程师持续维护同一个项目：依据当前事实定位任务，在正确层次完成关联改动，处理受影响的重复实现、过时内容和技术债，留下可验证、可继续接手的状态。软件、数据、研究、内容、设计和混合项目使用同一治理内核；具体工具能力须由宿主实际验收。

## 组成与职责

| 部分 | 负责什么 | 为什么需要 |
| --- | --- | --- |
| `governance-src/` | 模型、输入与状态契约、指令模板和确定性助手 | 将每条治理语义维护在一个规范来源 |
| `compiler/` → `universal-project-governance/` | 将规范编译成可安装 Skill、计划索引和完整性清单 | 让安装内容可复现、可检查，避免手改分发副本 |
| `upg.py` 与项目生命周期助手 | 安装、绑定、阶段记录、恢复、导出、Git 检查点和移除 | 在保留既有项目的同时建立可接手的当前状态 |
| `evolution/` | 在仓库内生成、评估和筛选治理候选 | 将搜索成本和实验行为与日常 Skill 执行隔离 |
| `qualification/` 与 `tools/` | 验证身份、测试门槛、回归、打包和发布 | 区分工程通过、独立收益证据和正式资格 |
| 来源与许可登记 | 固定所参考概念、文件身份和许可范围 | 说明适配依据，避免把外部文本当作另一套运行规则 |

## 开始使用

Codex 发现 Skill 后仍需按任务选择。对需要确定加载的交接，直接在任务中写 `$universal-project-governance`，或在已有项目约定中指明修改任务使用本技能。安装器不写全局配置。[宿主说明](https://developers.openai.com/codex/skills/)解释了初始列表和显式调用。加载后先核对活动任务，跟踪任务通过 `finish` 校验并结束。无助手或局部非跟踪任务由执行者记录审查依据。

从仓库安装并检查项目绑定：

```bash
python upg.py install --project /path/to/project --agent codex
python upg.py status --project /path/to/project
```

使用已验证的 Python 入口；Windows 不应假定 `python3` 可执行。辅助脚本支持 Python 3.8+，仓库内离线学习与评估使用 Python 3.10+。无 Python 或文件系统的宿主可遵循 Skill 核心规则，并明确无法验证的部分。

给 Agent 一个具体任务即可，例如“重命名这个接口，更新受影响调用方与测试，并安全清理旧路径”。普通小改动保留轻量路径；跨模块或高风险工作按影响范围补足验证与交接。新项目绑定默认不收集临时实测报告；需要时显式使用 `--field-test-reporting`。

开展任务时先明确结果、范围、可观察验收与关键未知；复杂任务按有依赖的可验证单元推进。新跟踪任务以 task_contract 开始，阶段结果通过 task_progress 校验前置、当前证据与下一行动；发现新事实时有依据地重规划，原始目标与验收保留。输入、旧工作流兼容与无 helper 边界见[任务生命周期](docs/task-lifecycle.md)。小改动可以只有一个单元，不新增计划审批或任务账本。

每次修改正常结束前都会审查受影响部分，并审计验证、重复实现、过时文档与残留。pstack 中适用的调查、设计、行为验证、评审和清理能力已归入现有规范与任务路由；跟踪工作流可用 `scripts/completion_review.py <root> --workflow <id>` 汇总跨阶段路径和当前文件身份。完成入口拒绝遗漏、过期证据和相互矛盾的结论。输入与证据边界见[完成审查](docs/completion-review.md)，完整选择依据见[来源映射](third_party/upstream-sources.json)。

需要自动保存 Git 阶段时，显式配置允许提交的范围。启用后，已有工作流的 `begin` 记录基线，`finish` 自动识别有效改动、按阶段提交并去重；普通未完成阶段默认间隔 300 秒，完成或显式交接/风险边界时收束待提交改动。无变化、声明的状态文件和开始前已有改动不会触发自动提交。配置、失败恢复与能力边界见 [Git 检查点](docs/git-checkpoints.md)。

## 按任务定位

| 要做什么 | 从哪里进入 |
| --- | --- |
| 修改某个功能、契约或工具 | [模块索引与边界](MODULE_MAP.md) |
| 维护治理规则或编译后的 Skill | [规范源](governance-src/model/governance-model.json)、[维护约定](AGENTS.md) |
| 恢复中断任务或核对过期交接 | [项目事实恢复](docs/project-fact-recovery.md) |
| 开展任务、推进阶段或重规划 | [任务生命周期与当前状态](docs/task-lifecycle.md) |
| 审查本次修改、准备正常完成证据 | [完成审查与审计](docs/completion-review.md) |
| 配置按阶段自动提交、去重或恢复 | [Git 检查点](docs/git-checkpoints.md) |
| 了解当前变更、验证和未完成事项 | [项目状态](PROJECT_STATE.md) |
| 离线学习与有界优化 | [离线演化](docs/offline-evolution.md) |
| 评估有效性、发布或审计 | [资格协议入口](qualification/README.md)、[发布门槛](PUBLISHING.md) |
| 查来源、许可和选择性适配 | [鸣谢](THIRD_PARTY_NOTICES.md)、[规则来源映射](docs/upstream-rule-map.md) |
| 查最近两次变更及当前设计原因 | [变更记录](CHANGELOG.md)、[设计决策](DECISIONS.md) |

索引用来定位相关实现、契约、消费者和测试。遇到路径失效、动态依赖、状态冲突或覆盖不足，再扩大检查范围；索引和读取预算都不能代替完成证据。

## 安装后保持什么

治理语义只在 `governance-src/` 维护，`universal-project-governance/` 由编译器生成。普通项目任务不修改治理核心。当前文档只描述有效行为；变更记录保留最新与上一次修改及原因，更早内容由 Git 版本历史提供。

项目绑定只管理 UPG 自有状态，不重排既有项目。卸载先移除项目绑定，再移除 Skill：

```bash
python upg.py remove --project /path/to/project --agent codex --yes
```

## 有效性边界

工程发布号以 Git 标签锁定。跨模型 Stable 资格独立评估，当前未评定。[当前审计](audits/completion-workflow.audit.json)记录本次适配与工程验证；它不能代替独立模型比较。此前 OCR 报告处置保留在[原审计](audits/rc20-ocr-report.audit.json)，不改写成新版本成功。

正式资格与锁定试验状态统一见[项目状态](PROJECT_STATE.md)。实际模型、工具、任务质量、清理、安全和交接收益必须在相同条件下比较，并计入 token、耗时、工具输出、重试及后续维护成本；严重失败不能用其他高分抵消。本次升级不增加付费实测。
