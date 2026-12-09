# 全课程统一优化：实施任务与需求覆盖

日期：2026-12-08（北京时间）  
状态：全量内容实现与静态检查已完成；在线交互核验记录见本轮实施报告。
[需求Spec](../specs/2026-12-08-unified-course-reading-and-onboarding.md) · [Spec跟踪Issue #14](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/14)

## 执行原则

本轮把所有既有教学内容整合成一套课程，不设置“当前版／历史版”两条阅读路线，也不把早期课程润色留作下一批待办。内部课号仅用于维护；它们在本页出现是为了帮助实施者追溯来源。

每个内容任务同时处理讲义、必要课件、资料、示范、练习、参考成果说明和入口。统一目录任务先提供映射与兼容基础；各路径完成后，最后收敛重复正文和旧导航，并对全课程验收。

## 实施任务

| Issue | 可验证交付 | 真正前置任务 | 创建时状态 |
| --- | --- | --- | --- |
| [#15 建立全量整合清单，打通统一目录与旧入口兼容](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15) | 全量去向、中文目录、兼容入口和课件来源定位 | 无，可立即开始 | 材料与代码验收通过 |
| [#16 重写新手导学，提供概念速查与可跳过的操作帮助](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16) | 简短导读、概念速查及可跳过的操作帮助 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15) | 材料与代码验收通过 |
| [#17 整合海报入门与方法回看，讲清完整AI协作过程](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 海报任务、连续协作、方法回看和工作卡 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)、[#16](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16) | 材料与代码验收通过 |
| [#18 整合普通文档课程，交付从零散资料到一页说明的完整路径](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/18) | 原资料到可编辑与可分发一页说明 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 材料与代码验收通过 |
| [#19 优化教师组卷路径，统一来源、公式、题卷与答案](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/19) | 资料来源、公式、题卷、答案与换题练习 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 材料与代码验收通过 |
| [#20 整合图片课程，讲清素材、版式、局部修改与尺寸选择](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/20) | 素材、版式、局部修改、尺寸与实际图片 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 材料与代码验收通过 |
| [#21 优化数据分析路径，让处理口径、计算与结论可回查](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/21) | 原数据、处理口径、公式图表与可信结论 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 材料与代码验收通过 |
| [#22 优化汇报PPT路径，统一听众、内容取舍与可播放成果](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/22) | 听众、资料取舍、页面表达与可编辑汇报 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 材料与代码验收通过 |
| [#23 整合视频课程与早期分镜资料，统一脚本到成片的教学](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/23) | 早期分镜资料并入脚本、工程和有声成片教学 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 材料与代码验收通过 |
| [#24 整合智能体课程，讲清多步整理、确认点与失败恢复](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/24) | 多份资料整理、确认点、漏读恢复及实际交付 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 材料与代码验收通过 |
| [#25 整合API与费用课程，保持GPT模拟且说明真实接入区别](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/25) | 订阅与用量说明、GPT模拟及错误停止演练 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 材料与代码验收通过 |
| [#26 整合独立练习与工作卡，验证换资料后的判断和交付](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/26) | 统一工作卡、职业新资料和完成后核验 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 材料与代码验收通过 |
| [#27 优化公开体验课，衔接职业案例、完整海报体验与正式学习](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/27) | 三个职业展示、海报体验与正式学习衔接 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) | 材料与代码验收通过 |
| [#28 收敛全部入口与课件，完成统一候选版本的全量验收](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) | 全课程入口、课件、生成来源与候选版本验收 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)、[#16](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16)、[#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17)、[#18](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/18)、[#19](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/19)、[#20](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/20)、[#21](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/21)、[#22](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/22)、[#23](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/23)、[#24](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/24)、[#25](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/25)、[#26](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/26)、[#27](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/27) | 在线核验中 |

所有实施任务已设置ready-for-agent；该标签表示可以由助手实施，不表示阻塞任务已经可开始。先读取Blocked by并只执行前置已完成的任务。

## 依赖与建议顺序

1. [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)建立全量映射和统一目录。
2. [#16](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16)完成导学、概念和操作帮助。
3. [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17)完成共同基础与统一方法。
4. 依据需要依次完成文档、教师、图片、数据、PPT、视频、智能体、API模拟、独立练习和公开体验；这些路径之间没有人为添加先后依赖，均由共同基础提供方法与名称。
5. [#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)在所有路径完成后收敛入口、课件和生成来源，逐项验收统一候选版本。

沿用顺序实施、阶段结束后统一复核的安排；上表只列实质阻塞边，不用“先写完上一条”代替依赖。独立练习可先准备资料和核验框架，各专项的一致性在最终整合中逐条复查。

## 整合去向与任务归属

以下为计划归属，逐项实际盘点、知识点保留与资源核验由首项任务建立清单；本表不声称内容已迁移。

| 既有内容族 | 统一后的去向 | 负责Issue |
| --- | --- | --- |
| 各版总纲、课程地图、文稿入口与内部课号 | 一份中文目录与全量映射，最后收敛入口 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)、[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |
| G00、早期M01认识工具、内部术语规范及散落概念 | 简短导读、操作帮助、概念速查和随文解释 | [#16](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16)；各路径补随文引用 |
| B01、B02、早期M02完整任务、通用方法与基础工作卡 | 海报完整协作和方法回看 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17) |
| W01、早期M03文档、T1事实卡与错误样例 | 普通文档路径 | [#18](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/18) |
| W02、教师资料、公式题卷和答案 | 教师组卷分支 | [#19](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/19) |
| I01、早期M04图片、T2图例与错误样例 | 图片路径，与基础海报明确新增能力 | [#20](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/20) |
| D01及数据原表、公式和图表 | 数据分析路径 | [#21](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/21) |
| P01及汇报来源、PPT和预览 | 汇报PPT路径 | [#22](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/22) |
| V01、早期M05视频、T4分镜及字幕、视频工作卡 | 视频路径，区分预览、小样和成片用途 | [#23](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/23) |
| A01、早期M06智能体、T3多份资料 | 多步整理、确认点与恢复 | [#24](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/24) |
| A02、早期M07订阅与API及其示例包 | GPT模拟进阶，统一费用与接入口径 | [#25](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/25) |
| X01、早期M08独立迁移、各版工作卡与评价 | 一套独立练习与完成后核验 | [#26](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/26)；[#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17)提供基础用语 |
| P00设计、讲稿、职业展示和体验资料 | 一套公开体验并接入统一正式课程 | [#27](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/27) |
| 概览HTML、实际存在或需补齐的课件、生成器、生产说明与检查脚本 | 与统一目录对应，重建保持新口径 | 各路径处理相关课件，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)全量收敛 |
| 工具与费用、主流产品、参考资料及其他读者可见材料 | 归入导学或对应路径、事实核验与统一术语 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)分配全部来源；[#16](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16)及对应路径落实；[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)核查闭环 |

## 需求覆盖

| Spec要求 | 主责任务 |
| --- | --- |
| U1 全量整合与唯一口径 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)，所有内容路径，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |
| U2 中文任务名、阶段与旧链接兼容 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)，所有内容路径，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |
| U3 personal writer结构与文风 | [#16](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16)及所有内容路径，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)复核 |
| U4 简短导读及可选操作帮助 | [#16](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16)，[#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17)接入，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)走查 |
| U5 概念速查及随文解释 | [#16](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16)，所有内容路径，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |
| U6 讲义、课件、练习和实际成果一致 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17)至[#27](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/27)各路径，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |
| U7 课件、生成来源和入口收敛 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)定位，各路径迁移，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |
| U8 既有任务、反馈与模拟边界 | [#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17)、[#22](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/22)、[#23](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/23)、[#24](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/24)、[#25](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/25)、[#27](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/27)、[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |

| Spec验收项 | 验收归属 |
| --- | --- |
| AC1 全量清单与内容去向全部闭环 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)建立，全部路径落实，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)确认 |
| AC2 一套入口、全部路线可达和旧入口兼容 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)、[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |
| AC3 可见文本与可访问名称无内部课号困扰 | 全部路径，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)全量检查 |
| AC4 导读、操作和概念帮助能按需查用 | [#16](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16)、[#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17)、[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |
| AC5 全文结构与文风优化有处理依据 | 全部内容路径，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)人工复核 |
| AC6 各专项、教师与进阶材料一致 | 全部内容路径，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)逐条走查 |
| AC7 名称、阶段、术语、事实、方法和预算统一 | [#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)、[#16](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/16)、[#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17)、[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |
| AC8 链接、锚点、课件、生成产物及实质材料核验 | 各路径检查受影响部分，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)整合回归 |
| AC9 反馈、模拟和待验证项准确，API无真实消费要求 | [#25](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/25)及相关路径，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)复核 |
| AC10 全课程候选包与需求覆盖报告 | [#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28) |

## 与既有任务的关系

- [#13 内容优化总任务](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/13)保留原状态。本轮任务是其新增确认范围的细化执行清单，协作示范由[#17](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/17)承接，专项判断与练习由各路径承接，公开课资产由[#27](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/27)承接，课件映射与一致性由[#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)、[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)承接；同一改动不重复计作两份完成。
- [#12 真人试学](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/12)继续后移。整合候选版本完成后，再按用户决定安排真实学员验证；不因创建或完成材料任务自动要求用户组织试学、试讲和录制。
- 本次未关闭或修改既有总任务与真人试学任务，也未重开已经验收的旧材料任务。

## 资源定位与验证说明

当前默认分支未检出既往记录提及的完整“71节HTML课件”。[#15](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/15)负责定位与分配补齐归属，各路径处理所需课件，[#28](https://github.com/Murphy456/How-to-Use-LLM-Better/issues/28)负责全量收敛。缺失资料不是跳过课件优化的理由，也不能写成已确认存在或已迁移。

所有复核基于课程内容、实际文件和明确的证据范围。API保持GPT模拟，单次操作不补计时；真人学习效果尚未验证。本任务索引仅记录计划与真实Issue，不把规划交付表述成改稿完成。

## 本轮交付与复核

[实施与复核记录](../../../04-开发与验证/2026-12-09_统一课程实施与复核.md)记录实际改动、两轴审查修复和验证边界。360余项基线资源已逐项映射；旧课号只保留在维护数据、路径和锚点。真人试学继续后移。
