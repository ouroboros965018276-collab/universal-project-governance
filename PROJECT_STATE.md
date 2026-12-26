# 当前项目状态

当前候选为 **3.0.0-rc.21 — Review Across Stages**。日期和上次变更原因见[变更记录](CHANGELOG.md)。源码版本取自[规范模型](governance-src/model/governance-model.json)，编译产物由[生成清单](universal-project-governance/integrity/manifest.json)标识。维护入口、消费者和回归定位见[模块导航](MODULE_MAP.md)。

## 使用与交接

任务从[接单和阶段推进](docs/task-lifecycle.md)进入，修改后按[完成审查](docs/completion-review.md)核对所有已知触及路径。报告开启和关闭使用同一判断。若发布中断，先以原输入重试，对账后再继续。恢复时以实际工作树、绑定和当前证据为准。时间、来源和验证范围不能从版本号推断。

[当前审计](audits/completion-workflow.audit.json)记录工程适配和验证边界。[工单 #36](https://github.com/ouroboros965018276-collab/universal-project-governance/issues/36)记录交付与遗留条件，实际合入和 CI 以 GitHub 对应修订为准。本机安装、宿主发现和实际执行需要各自的收据。

## 仍需独立证据的事项

- 五个旧 C 盘 UPG 临时目录的访问仍受限，内容和大小未知。需经原生入口获得合法访问后再核对归属与可清理性。未更改权限。
- Yggdrasil 项目执行网关上次未完成派发，仍缺业务回执。官方连接恢复后先查原状态，不能重放不确定的写入。归档的全项目工作流与历史失败证据保留。
- 正式资格 **UNASSESSED**，locked **NOT_RUN**，跨 Agent 质量、token 与总耗时净收益 **NOT_ESTABLISHED**。工程回归和安装验证只覆盖已运行的路径。未新增付费实测、系统自启、宿主全局配置或会话外常驻。
