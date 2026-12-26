# 上游概念的选择性映射

[上游来源表](../third_party/upstream-sources.json) 是已审阅 commit、文件、许可身份、选用概念、排除行为、UPG 目标、触发和 UPM 验收契约的唯一登记入口。[公开致谢](../THIRD_PARTY_NOTICES.md) 与[既有许可和历史记录](../third_party/notices/README.md)继续保留。

映射记录独立的概念适配，不是运行时规则源。治理语义仍以 `governance-src/model/governance-model.json` 为准；运行时由它编译，不拼接外部 Skill。阅读外部 Skill 不会激活其角色，也不授权工具、网络、凭据访问或安装。

每个 `sources[].selected_files` 条目保留固定 commit 链接和 Git blob 身份；`mappings[]` 将已审阅的文件/章节关联到既有 policy、可选 execution-guidance ID、具体触发和一个验收用例。排除项说明其与完整责任层修改、事实精度、有界证据或用户指令冲突的部分。当前许可与历史/传递性声明分别保留；致谢不代表背书或许可使用无关资产。

## 当前语义承接

既有四条 execution guidance 的完整表达只在 Skill 中渲染一次；计划保留原基础 policy closure，按需附加模型中的工作流块。计划必须配合已加载 Skill 使用；无 helper 时使用 Skill 与手工 index 路由。工作流迁移不删除 start facts、因果顺序、latest/previous、真实字节回执、未知、验证、清理或交接义务，见[源码职责](../governance-src/README.md#任务投影)。

UPM 用例定义正例与失败条件。`test_references` 是验证入口，不表示新运行已通过；发布审计必须绑定实际执行结果和被测源码。空引用需要补充 fixture 覆盖或明确评审。来源哈希、公开致谢和静态验收都不证明模型质量、token/时间节省、因果收益或正式资格。

## 比较与证据边界

来源消融只移除预注册的新增 execution guidance；核心 policy、既有工作流、真实证据、安全、必要验证和交接义务仍必须保留。前瞻协议须严格绑定当前编译产物；调用失败、费用未知和执行身份缺失都必须保留，不能重放未知调用或将未知费用算零。

提供方报告的模型名和 usage 不证明内部模型身份或全部重试覆盖。不同 tokenizer 的绝对 token 数、API 与 CLI 延时不能直接合并成因果效果；字节计量也不是 token 测量。已暴露的开发目标不能重新称为独立留出任务，失败或无收益结果不授权晋升。

## pstack 工作流适配

来源表固定 [pstack 0.15.51](https://github.com/cursor/plugins/tree/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack)。目录覆盖 60 个顶层 Skill、22 个 playbook、2 个 agent 和 3 个 Benny 自动化内部 Skill。逐项核对了文件身份和用途，实际适配的章节见 `selected_files`。插件描述、许可及委派说明另有文件身份。目录核对、章节审阅和运行结论分别取证。

下表按执行顺序给出适配依据。UPM 编号对应[来源表](../third_party/upstream-sources.json)的 `mappings`。运行时行为由[治理模型](../governance-src/model/governance-model.json)及其工具实现。

| 环节 | 采用的做法及原因 | 可检查的边界 |
|---|---|---|
| 接单与推进 · UPM-014 | `reframe` 让不同解释对应到能区分它们的项目事实。借用其他领域的概念时核对出处、适用条件和失效边界。用 `figure-it-out`、`swarm` 和委派说明组织可验证单元，保留原验收、依赖、写入归属和下一步。 | [生命周期](task-lifecycle.md)和[测试](../tests/test_task_lifecycle.py)覆盖任务记录。缺席、迟到或过期的结果需按实际修订对账。初始意图和历史失败保留。 |
| 设计与修复 · UPM-011 | `architect`、`correct` 和 `no-prose` 将重复出错的约束放在能够执行检查的责任层。先用反例和合法输入检验约束，再清理重复说明，保留必要的原因、权限和无工具条件下的指引。 | [路由测试](../tests/test_pstack_workflow.py)检查局部任务的范围。修复复测原失败场景，重构验证既有行为。 |
| 验证与比较 · UPM-013 | `eval` 和验证类 Skill 强调先定判据、用真实入口观察结果。可能误触发其他任务时增加不应受影响的对照。区分产品问题、测试工具缺口和说明或模型过时。 | [证据连续性测试](../tests/test_validation_continuity.py)核对修订和待重测状态。保留失败、漏测、测量误差和模型假设。 |
| 正常收尾 · UPM-012 | `interrogate`、`blast-radius` 和 `shipping` 关注改动本身、真实消费者和关键失效条件。复核独立发现时比对预期与实际结果，合并同因问题。核对已触及路径、最终文件、验证范围、重复实现、过时说明与残留。 | [完成契约](completion-review.md)和[回归](../tests/test_completion_review.py)区分声明范围与可观察范围。修复后重新验证受影响部分。局部、无报告工作仍需审查与审计。缺少独立复核或运行证据时明确范围。 |

工作流沿用原报告选择、权限和存储。进度说明取自真实产物，默认不制作或留存录屏。评审不自动启动付费试验或跨模型调用，不新增宿主配置、后台观察器或第二份账本。外部插件无法授权推送、合并、发送消息或清除用户数据。

[来源契约测试](../tests/test_upstream_sources.py)将已选文件与目录的身份、已审章节与适配引用分别对账。它能发现过期引用或漏项。行为正确性、独立审阅、安装生效与实证收益各需相应的实际证据。

## 交叉验证依据

- [Bacchelli 与 Bird 的代码评审实证研究](https://www.microsoft.com/en-us/research/publication/expectations-outcomes-and-challenges-of-modern-code-review/)指出评审也承担知识传递。结合 [Google 评审指南](https://google.github.io/eng-practices/review/reviewer/looking-for.html)，审查保留关键决策原因、消费者和异常路径，审计再核对范围与证据。两个结论有不同职责。
- [PatchDiff 的补丁对比研究](https://arxiv.org/abs/2503.15223)说明现有测试可能漏掉行为差异。[TestPrune 的回归研究](https://arxiv.org/abs/2510.18270)讨论复用既有测试来复现缺陷并检查原功能。本项目用同一任务验证漏报被拒、完整提交被接受、重复输入不新增记录，并以无关场景作为对照。这些研究提供验证思路，UPG 效果仍须独立测量。
