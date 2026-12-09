# 《AI协同》系列课程：仓库整理与站点改版任务索引

日期：2026-12-09（北京时间）  
状态：仓库重组与站点改版已合入main并上线；8项任务完成，3项保留浏览器验收待项。

[实施、验证与真实部署记录](../../verification/ai-collaboration-basics/2026-12-09-series-deployment.md)  
依据：[已确认Spec](../specs/2026-12-09-ai-collaboration-series-repository-and-site.md)

## 任务清单

每项Issue包含交付行为、独立验收标准、验证方式、范围约定、Spec覆盖和真实前置Issue。依赖以Issue正文的“Blocked by”记录为准。

| Issue | 交付任务 | 直接前置 | 状态 |
| --- | --- | --- | --- |
| [#29](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/29) | 建立课程资产、旧入口与发布配置的迁移基线 | 无，可首先开始 | 已完成 |
| [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30) | 打通系列首页到课程、章节和资料的最小学习路径 | [#29](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/29) | 已完成 |
| [#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31) | 完整迁移导学、体验课与共同基础的学习路径 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30) | 已完成 |
| [#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32) | 完整迁移文档、教师组卷与数据分析路径 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30) | 已完成 |
| [#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33) | 完整迁移图片、PPT与视频制作路径 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30) | 已完成 |
| [#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34) | 完整迁移智能体、API模拟与独立练习路径 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30) | 已完成 |
| [#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35) | 完成系列选课首页、标签筛选与课程介绍 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30) | 已完成 |
| [#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36) | 完成章节导航、配套资料与手机阅读体验 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30) | 已完成 |
| [#37](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/37) | 保留旧收藏、章节锚点与资料直链 | [#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32)、[#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33)、[#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34)、[#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36) | 已完成 |
| [#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) | 收敛仓库来源并构建完整、可重复发布的站点 | [#37](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/37) | 已完成 |
| [#39](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/39) | 完成全站回归、发布与线上验收 | [#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) | 已上线，待三类视口验收 |

全部任务使用已有的`ready-for-agent`标签；它表示任务适合由Agent接手，不表示阻塞项已完成。盘点任务另标记`documentation`，其余标记`enhancement`。各Issue按真实证据回填验收项；#35、#36和#39的未验证项保留未勾选。

## 执行顺序与依赖

1. 首先完成[#29](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/29)：核对现存文件、旧资源映射、资产依赖、网站入口与实际发布配置。
2. 然后完成[#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30)：扩大现有单课模型，先打通系列到课程、章节和资料的最小路径；通过过渡读取兼容已迁和未迁来源。
3. [#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32)、[#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33)、[#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34)、[#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35)、[#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36)均在最小路径完成后就绪，彼此没有人为添加的直接阻塞；可以按就绪顺序逐项推进，不要求并行。
4. [#37](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/37)必须等待四批迁移和阅读体验完成，核验最终目标后处理旧地址、锚点、下载与工程依赖。
5. [#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38)在兼容完成后收敛旧来源与临时读取，生成完整候选站点并完善维护说明。
6. [#39](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/39)同时等待选课页面和完整构建，完成全量复核后再发布，并记录线上验收与回退依据。

当前代码与站点已经完成交付。剩余验收集中在#35、#36、#39：补齐360px、768px、1280px及禁用JavaScript的浏览器走查；不要求重复已通过的人工操作。

## 拆分依据

先建立可核验基线和最小贯通路径，再按学习任务分四批迁移。每批同时交付课程归属、正文与课件可达、配套资料、依赖修正、迁移记录及受影响功能检查，避免把“改数据、改页面、做验证”拆成无法独立验收的层次任务。

迁移采用先兼容、分批移动、最后收敛的次序。过渡读取只服务候选构建，不复制教学正文，也不向学员同时发布新旧两个版本；完整候选版本通过复核前维持当前线上可用版本。

选课页面和阅读体验分别形成可浏览的交付。最终验收不替代各实施任务自身的验证，也不以文件数或测试项数量冒充学习效果。

## 需求覆盖

| Spec需求 | 要求 | 主要实施Issue |
| --- | --- | --- |
| R1 | 同主题的AI协同系列，支持深入或不同方向的独立课程 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30)、[#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) |
| R2 | 按课程归档资产，公共资源单一来源，来源与发布分开 | [#29](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/29)、[#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30)、[#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32)、[#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33)、[#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34)、[#37](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/37)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) |
| R3 | 系列首页、课程介绍及阅读页整体参考指定站点 | [#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35)、[#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36) |
| R4 | 保留现有正文与教学顺序，完整迁移内容和资产 | [#29](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/29)、[#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32)、[#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33)、[#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34)、[#37](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/37)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) |
| R5 | 系列名为AI协同，当前课程名为AI 协同快速入门实战课 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30)、[#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35)、[#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36) |
| R6 | 仅发布准备好的课程，不展示规划卡片或草稿内容 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30)、[#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) |
| R7 | 标签筛选、手机适配、两类目录、章节翻页及资料入口 | [#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35)、[#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36)、[#37](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/37) |

## 验收覆盖

下表指向实际负责实现或核验该项要求的任务。[#39](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/39)对AC1—AC16全部做最终覆盖复核，不意味着其他任务可以省略自身验收。

| Spec验收 | 核验内容 | 实现及专项核验Issue |
| --- | --- | --- |
| AC1 | 系列与课程准确命名 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30)、[#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35)、[#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36) |
| AC2 | 全部教学部分、现存文件与旧整合关系有去向 | [#29](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/29)、[#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32)、[#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33)、[#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) |
| AC3 | 按课程分类并收敛旧教学树 | [#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32)、[#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33)、[#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) |
| AC4 | 新增课程只需准备来源与注册，验证隔离 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) |
| AC5 | 仅展示已发布课程，单课程布局自然 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30)、[#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35) |
| AC6 | 卡片信息、章节计数、更新时间准确 | [#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35) |
| AC7 | 课程介绍完整，保留选学关系及证据边界 | [#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35) |
| AC8 | 筛选、恢复、键盘与无JavaScript浏览 | [#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35) |
| AC9 | 课程及本章定位、翻页、课件和资料路径 | [#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36)、[#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32)、[#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33)、[#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34) |
| AC10 | 读者中文名称、阶段与可访问名称 | [#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32)、[#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33)、[#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34)、[#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35)、[#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36) |
| AC11 | 360px、768px、1280px阅读及菜单体验 | [#35](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/35)、[#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36) |
| AC12 | 内容、工程和媒体依赖及项目基础路径 | [#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32)、[#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33)、[#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34)、[#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36)、[#37](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/37)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) |
| AC13 | 旧页面、359个旧锚点、直链及源码迁移表 | [#29](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/29)、[#37](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/37) |
| AC14 | 干净且可重复构建，来源与产物分开 | [#30](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/30)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38) |
| AC15 | 受影响课件、工程、文档、媒体等实质回归 | [#31](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/31)、[#32](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/32)、[#33](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/33)、[#34](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/34)、[#36](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/36) |
| AC16 | 迁移、覆盖、发布和回退文档及真实证据 | [#29](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/29)、[#38](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/38)、[#39](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/39) |

## 与既有任务的关系

- [内容深化#13](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/13)继续独立保留，本轮不全面改写正文，不因结构整理将其关闭。
- [真人试学#12](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/12)继续后移，本轮不新增必须由用户组织的试学、试讲、录制或计时要求。
- 当前13个教学部分完整保留在入门课内，文字、图片、数据、PPT、视频、智能体和API模拟不被包装成多门课程；未来专项课另行定义。
- API继续采用GPT模拟，不新增密钥、真实调用或充值要求；已有真实反馈、制作示意和待验证事项保持原有证据含义。
- 不新增全文搜索、学习记录、账号、付费系统、新托管平台或公开的“规划中”课程。

## 维护规则

实施时在对应Issue记录具体交付、运行检查及证据，并更新文件迁移表、需求覆盖和必要维护说明。只有直接前置全部完成才能开始被阻塞任务；阻塞不是靠打标签或提前勾选验收项解除。

目录细节如因既有构建约束调整，说明其等价性，不更改用户确认的职责边界。网站旧URL由发布产物兼容，GitHub源码旧路径提供迁移对照；两者分别验收。

本索引回填本轮实施状态，不改动或关闭已有父任务。上线完成以实际部署和线上走查为证据，候选构建通过不能单独写成已上线。
