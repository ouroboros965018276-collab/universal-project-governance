# 当前项目状态

当前工程发布版为 **3.0.0**。日期和上次变更原因见[变更记录](CHANGELOG.md)。源码版本取自[规范模型](governance-src/model/governance-model.json)，编译产物由[生成清单](universal-project-governance/integrity/manifest.json)标识。维护入口、消费者和回归定位见[模块导航](MODULE_MAP.md)。

## 使用与交接

任务从[接单和阶段推进](docs/task-lifecycle.md)进入，修改后按[完成审查](docs/completion-review.md)核对所有已知触及路径。报告开启和关闭使用同一判断。若发布中断，先以原输入重试，对账后再继续。恢复时以实际工作树、绑定和当前证据为准。时间、来源和验证范围不能从版本号推断。

[当前审计](audits/completion-workflow.audit.json)记录工程适配和验证边界。[工单 #36](https://github.com/ouroboros965018276-collab/universal-project-governance/issues/36)记录上一版遗留问题的处置，实际合入和 CI 以 GitHub 对应修订为准。本机安装、宿主发现和实际执行需要各自的收据。

## 当前验收边界

发布身份由 `v3.0.0` 的提交、对应 CI 和生成清单共同界定。宿主可发现、会话选择、工作流完成和独立收益分开验证。跟踪任务的结束检查在工具内执行，未调用工具的宿主结束事件不受其拦截。

2026-12-27（Asia/Shanghai）已复核并移除五个旧测试目录。目录由旧沙箱账号创建，当前普通用户无法列举。管理员逐层确认只有空目录，按从内到外的顺序非递归删除，未更改权限。两个工作入口的处置结果与安装核验见[工单 #36](https://github.com/ouroboros965018276-collab/universal-project-governance/issues/36)。

工程矩阵按测试标识核对通过记录。平台专用测试在适用平台执行，版本受限模块在支持的解释器上展开。跳过记录仍按原环境列示。开发任务的离线重放、退役资料的一致性检查和真实模型试验分别记录，原始失败与证据不足的结论保持原样。

[Windows 开发验收入口](qualification/adapters/README.md)按实际 CLI 版本登记。诊断、版本核验和任务执行受同一总时限约束。若宿主诊断失败或版本漂移，须先解决原因再派发。验收工具变更后应使用[当前冻结指纹](qualification/FREEZE.json)，旧指纹对应的结果保留原有边界。

正式资格 **UNASSESSED**，locked **NOT_RUN**，跨 Agent 质量、token 与总耗时净收益 **NOT_ESTABLISHED**。未新增付费实测、系统自启、宿主常驻或权限模式变更。
