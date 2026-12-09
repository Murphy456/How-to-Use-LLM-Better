# 大模型概念速查：遇到时查到够用

阶段：开始前 · 按需查阅

专业名词可以帮助我们区分问题，不需要一开始全部背下。每项先解释意思，再放到一个小任务里，看它会影响什么选择。[回到学习目录](../courses/ai-collaboration-basics/planning/design/学习目录.md)。

## 大语言模型（LLM，课程中简称“大模型”）

经过大量数据训练、具有大量参数的语言模型，能够根据输入处理和生成语言内容。
依据活动便签拟两个海报标题，或把几条消息整理成通知草稿。
它能帮助生成和分析内容，但回答流畅不能代替事实依据。图像、音频等能力还要看具体模型支持什么。
大模型不是互联网、权威数据库或某个聊天应用的同义词；不能把“大”解释为任何任务都更好，也不宜用固定参数门槛作为新手记忆题。

参考：[Google for Developers，Machine Learning Glossary: Generative AI](https://developers.google.com/machine-learning/glossary/generative) · [OpenAI API，Key concepts](https://developers.openai.com/api/docs/concepts)

## 应用或产品入口

你实际打开并操作的产品。它把模型和对话、资料处理、工具调用等功能组织在一起。
GPT 指模型系列，ChatGPT 是使用模型的产品入口；接入同一模型的其他产品，提供的功能可能不同。
选工具时，既要看生成效果，也要试上传、修改、保存和导出是否满足任务要求。
模型支持某种能力，不代表任何接入它的产品都提供对应操作。“能写出文稿”“能生成并交出可编辑文件”是不同的完成条件。

参考：[OpenAI Help Center，What is ChatGPT?](https://help.openai.com/en/articles/6783457-what-is-chatgpt) · [OpenAI API，Images and vision](https://developers.openai.com/api/docs/guides/images-vision) · [OpenAI API，Reasoning models](https://developers.openai.com/api/docs/guides/reasoning)

## 提示词（Prompt）

提供给模型的任务说明及相关输入，常包含要求、资料、示例或需要回答的问题。
“根据下面的已知信息，给社区居民拟两个旧书交换活动标题；不要增加联系人和报名方式。”
补齐用途、资料和要求，通常比堆叠形容词更有助于得到可判断的结果。
提示词不是固定咒语；同一段输入在不同模型或版本上可能产生不同结果。写清楚要求仍需要检查输出。

参考：[OpenAI API，Key concepts](https://developers.openai.com/api/docs/concepts) · [OpenAI API，Prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering)

## 上下文（Context）

模型生成这一次结果时能够参考的信息，例如当前要求、带入的对话内容、资料片段和工具返回结果。
活动由14:00改到15:00，把更正消息与最后采用的时间一起交给模型，是在更新本次任务的上下文。
长对话出现混乱时，重新整理已确认事实、当前目标和待办，比只说“按前面那个来”更容易核对。
对话界面保存过一条消息，不等于每次生成都会原样带入全部历史；产品可能对历史进行选择、摘要或压缩。上下文也不同于模型训练时见过的数据。

参考：[OpenAI API，Prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering) · [Claude Platform Docs，Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)

## 上下文窗口（Context window）

一次生成能够容纳的上下文与生成内容的容量上限，通常用 Token 计量；具体计算规则随模型和接口而变。
上传一大包文件，再要求长篇输出，需要为输入、工具结果和输出共同留出空间。
把真正相关的资料组织好；资料太多时分段处理、检索相关部分或整理摘要，并保留来源以便核对。
窗口更大，不等于每一处细节都能准确使用。文件大小限制、上下文上限和单次输出上限也不是同一项限制。

参考：[Claude Platform Docs，Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows) · [OpenAI Help Center，Understanding and counting tokens](https://help.openai.com/en/articles/4936856-understanding-and-counting-tokens)

## Token

模型处理内容时使用的计量单位。对文字来说，一个 Token 可能对应一个字、词的一部分、完整词或标点等。
同一份中文活动说明，其 Token 数不能直接用“汉字数”替代；加进历史对话和附件内容后，输入用量也会增加。
它与内容长度限制和部分 API 费用有关。需要精确预算时，使用对应模型的计数方式或实际用量记录。
Token 不等于字数、单词数或聊天条数。英语的粗略换算不能直接套到中文；图片、音频等还有各自的计量方式。

参考：[OpenAI Help Center，Understanding and counting tokens](https://help.openai.com/en/articles/4936856-understanding-and-counting-tokens) · [OpenAI API，Images and vision](https://developers.openai.com/api/docs/guides/images-vision)

## 多模态（Multimodal）

模型的输入、输出或两者涉及多种数据类型，例如文字、图片、音频和视频。
把海报图片和“请检查时间地点是否容易找到”的文字要求一起输入，属于图文输入。
选工具时明确需要的是看图、生成图片、识别声音还是生成视频，再检查具体支持项。
能分析图片不等于能生成或编辑图片；多模态也不表示所有数据类型都能双向处理。小字、图表或画面细节仍可能识别错误。

参考：[Google for Developers，Machine Learning Glossary](https://developers.google.com/machine-learning/glossary#multimodal-model) · [OpenAI API，Images and vision](https://developers.openai.com/api/docs/guides/images-vision)

## 幻觉（Hallucination）

模型生成了看似合理、实际上不真实的内容，例如不存在的出处、错误的日期或虚构的事实。
原资料没有联系电话，通知草稿却出现一个看起来真实的号码。
关键事实对照原资料；需要外部事实时打开可靠来源核实，不用“它说得很肯定”作为依据。
“幻觉”不是对模型主观意图的判断；不要写成模型“故意骗人”。联网和推理能力可以帮助处理问题，但不保证结果没有错误。

参考：[OpenAI，Why language models hallucinate](https://openai.com/index/why-language-models-hallucinate/) · [OpenAI Help Center，What is ChatGPT?](https://help.openai.com/en/articles/6783457-what-is-chatgpt)

## 推理：先区分两个常被译成同一中文词的概念

| 英文词 | 适合课程的解释 | 例子 | 使用边界 |
| --- | --- | --- | --- |
| Inference（模型运行时的“推理”） | 使用训练好的模型，根据输入产生输出。 | 把活动便签交给模型，得到一版通知。 | 不等于重新训练模型，也不特指复杂逻辑题。 |
| Reasoning（任务中的推导、分析） | 对问题进行多步分析、推导或规划；有些模型为此采用额外的生成与计算过程。 | 对照三条时间更新消息，确定哪条有效，并说明依据。 | “开启推理”不等于事实已经查证，也不保证结论正确；等待时间、用量与效果都要结合任务看。 |

参考：[Google for Developers，Machine Learning Glossary: Generative AI](https://developers.google.com/machine-learning/glossary/generative) · [OpenAI API，Reasoning models](https://developers.openai.com/api/docs/guides/reasoning)

## 联网搜索（Web search）

通过搜索工具获取互联网上的信息，再结合所得内容回答问题。
活动需要核对最新交通安排，先找到官方发布的信息，再标出发布日期和链接。
涉及新近、变化中或自己不熟悉的事实时，确认本次是否实际搜索，并打开来源核对支持的具体内容。
生成一段回答不等于已经搜索。搜索结果可能过时、无关或无法完整访问；有引用也仍需检查引用是否支持结论。

参考：[OpenAI API，Web search](https://developers.openai.com/api/docs/guides/tools-web-search) · [OpenAI Help Center，What is ChatGPT?](https://help.openai.com/en/articles/6783457-what-is-chatgpt)

## 资料读取与文件检索

资料读取是通过相应处理方式取得文件内容；文件检索是从资料集合中找出与当前问题相关的内容。两者是不同动作。
一份短便签可以直接读；查几十份活动文件中的某个场地安排，可以先检索相关段落，再核对原文。
确认用到哪份文件、哪一页或哪段内容；重要结论回到对应原文查看。复杂表格应核对处理范围和计算方式。
上传成功不证明所有内容已经被正确读取。直接文件输入、检索片段、图像识别与代码处理是不同路径；不能把某个 API 的解析限制泛化为所有产品的规则。

参考：[OpenAI API，File search](https://developers.openai.com/api/docs/guides/tools-file-search) · [OpenAI API，File inputs](https://developers.openai.com/api/docs/guides/file-inputs)

## 智能体（Agent）

围绕任务安排并执行动作的系统，通常结合模型、可用工具和反馈来决定下一步。
读取多份活动资料，列出缺失项，补读后整理并保存文件。
除了看最终答案，还要看它获得了哪些工具和权限、过程是否遗漏，以及哪些动作需要人工确认。
名称为“智能体”的产品不一定具有相同能力；固定脚本串联步骤与模型动态选择动作也有区别。不能把智能体理解为无需资料、无需权限或永不出错的自动员工。

参考：[Anthropic，Building effective agents](https://www.anthropic.com/research/building-effective-agents) · [Google for Developers，Machine Learning Glossary: Generative AI](https://developers.google.com/machine-learning/glossary/generative)

## API 与 API Key

API 是软件之间按约定请求功能和传递数据的接口。在模型服务场景中，程序或客户端可通过它发送输入、取得服务结果。API Key 是某些服务用来识别调用身份的密钥。
一个资料整理客户端把读书会信息发送给模型服务，再取得说明文字。
先看任务是否需要接入服务，再核对权限、用量和费用。本课的接入练习继续使用 GPT 模拟，不要求真实密钥或付费调用。
API 不是另一种更聪明的模型，也不是“只有写代码的人才能使用”的入口；一些可视化客户端同样通过 API 工作。不要把密钥放进公开截图、文章或普通任务资料。

参考：[MDN Web Docs，API 术语条目。](https://developer.mozilla.org/en-US/docs/Glossary/API) · [OpenAI API，Developer quickstart](https://developers.openai.com/api/docs/quickstart)

## 订阅、API 额度与实际用量

订阅是按相应套餐购买的产品权益；额度是在指定账户和规则下可使用的量；用量是已发生的使用记录。
购买聊天产品订阅后，另一个使用 API 的客户端是否可用、从哪里扣费，仍要查看该客户端和 API 账户的具体规则。
分别核对产品名称、账户、权益、计量单位、有效期和费用入口。消息次数、Token、积分和金额不能直接混为一个数。
不能因为“已经付过订阅费”便推断任意 API 调用免费；也不能绝对写成“任何订阅永远都不附带 API 额度”。当前官方文档明确存在部分合资格订阅附促销 API 额度的情况，但 ChatGPT 和 API 平台的账单仍分别管理。

参考：[OpenAI Help Center，Managing billing for ChatGPT and the API platform](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform) · [OpenAI Help Center，Understanding and counting tokens](https://help.openai.com/en/articles/4936856-understanding-and-counting-tokens)

## 检索增强生成（RAG）｜进阶选读

把检索到的外部资料作为模型生成回答的依据。资料可以来自内部文件库，也可以来自其他可检索来源。
先从社区活动档案中找到本次场地规定，再据此起草到场说明。
资料库是否完整、资料是否更新、检索是否命中正确片段，会影响最后的回答；需要保留可核对来源。
RAG 不等于联网，也不等于“上传资料就重新训练模型”。检索到相关资料仍可能漏项或被错误解释；采用 RAG 不能承诺消除幻觉。

参考：[Lewis 等，Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401) · [OpenAI API，File search](https://developers.openai.com/api/docs/guides/tools-file-search)

## 嵌入（Embedding）｜进阶选读

把文本等内容表示为一串数字，使系统能够按一定方式比较内容之间的相关性。
把活动档案中的文字变成向量，用来寻找与“场地能否带餐食”相关的规定，即使原文没有一模一样的提问。
它常用于检索匹配，通常是资料查找背后的技术环节；普通学员知道其用途即可，不必先学向量计算。
相关性不等于事实正确或规则有效。嵌入本身不是完整答案，也不保证最相关的资料一定被找出。

参考：[OpenAI API，Vector embeddings](https://developers.openai.com/api/docs/guides/embeddings)

## 微调（Fine-tuning）｜进阶选读

在预训练模型的基础上，用特定任务的数据继续训练，调整全部或部分参数，使其更适应该任务。
某机构有经过核准的大量问答样例，希望模型更稳定地遵循其分类方式或输出格式，可以评估微调；这是技术场景示例，不是本课操作要求。
需要合适的数据、评价办法和训练条件。普通使用者先通过清楚输入、补齐资料和检查结果完成任务，不必把训练模型当成入门前提。
在聊天里提修改意见、上传附件或新增检索资料库，不能直接称为微调。微调不等于自动掌握所有新事实，也不能代替效果评价。

参考：[Google for Developers，Machine Learning Glossary: Generative AI](https://developers.google.com/machine-learning/glossary/generative) · [OpenAI API，Supervised fine-tuning](https://developers.openai.com/api/docs/guides/supervised-fine-tuning)

概念核查日期：2026年12月8日。英文文档用于查定义，不是学员的前置阅读要求；业务例子均为课程自拟，不能据此推定某个账号已经支持对应功能。
