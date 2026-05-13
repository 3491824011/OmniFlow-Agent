# OmniFlow-Agent
OmniFlow-Agent: 基于 DeepSeek 与 ComfyUI 的 AI 绘画全自动驾驶舱。支持自然语言理解、本地模型自动匹配、JSON 工作流动态注入与渲染。
OmniFlow-Agent 是一款面向 AI 研究者与创作者设计的自动化工作流管理系统。它将 LLM（大语言模型） 的语义理解能力与 ComfyUI 的底层渲染能力深度结合，旨在消除传统 AI 绘画中复杂的手动参数配置与模型匹配过程。

为什么选择 OmniFlow-Agent？
语义化交互：用户只需输入简单的中文需求，系统将利用 DeepSeek 进行意图分析，自动生成高质量的正负向英文提示词。

自动化资产匹配：系统会实时扫描您的本地路径（Checkpoints, LoRAs），根据 AI 的规划自动筛选最契合当前艺术风格的模型文件。

动态 JSON 注入技术：无需手动修改 ComfyUI 图纸。系统在内存中对 API 格式的 JSON 进行重构，实现种子打乱、模型替换与提示词注入的无损操作。

端到端闭环：集成了 ComfyUI 引擎自启动检测、WebSocket 实时进度监听以及结果图自动抓取展示。

技术栈
大脑 (Brain): DeepSeek-V3 / OpenAI API

界面 (UI): Streamlit

后端 (Engine): ComfyUI (API Mode)

语言 (Language): Python 3.10+
