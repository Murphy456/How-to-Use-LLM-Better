# 内容维护与构建

学员从[课程入口](https://murphy456.github.io/How-to-Use-LLM-Better/)阅读。维护者以catalog.json维护中文名称、阶段、正文、任务包和预算，以inventory.json追踪每项基线资源的整合去向。

运行环境：Python 3与pandoc。运行`python scripts/build_course.py`，从同一份Markdown生成阅读页、课件和课程地图；运行`python scripts/check_course.py`检查路线、链接、旧入口和全量映射。标准库测试使用`python -m unittest discover -s tests`。

先改正文与资料，再重建页面。不要手改生成后的阅读页或课件。生成器只制作确定性的教学素材，不调用模型或付费服务。独立练习题面与完成后核验分开；模拟资料和示范必须保留准确身份。

制作验证原记录保存在开发验证目录，具体日期与状态不替代本轮整合报告。
