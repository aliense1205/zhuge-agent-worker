# 🚀 诸葛空间·智慧视窗 (Zhuge Space Dashboard) - MVP 开发手册

## 1. 项目定位
本项目 (`zhuge-agent-worker`) 是诸葛空间 v3.7 架构的 **MVP (最小可行性产品) 实现基地**。
* **核心目标**：在 3-5 天内，快速构建一个可视化的“驾驶舱”，演示 AI 智能体能力。
* **技术栈**：Python (后端逻辑) + Streamlit (前端界面) + Google Gemini (AI 大脑) + Plotly (数据图表)。
* **当前状态**：MVP 开发阶段 (单体架构)。

## 2. 架构设计 (1个总控 + 3个垂类)



* **总控 Agent (Router)**: 负责识别用户意图 (问政策/问招商/看大屏)。
* **垂类 Agent 1 (政策)**: RAG 模式，基于本地 PDF 回答科技补贴问题。
* **垂类 Agent 2 (招商)**: 数据查寻模式，调用 Mock 数据展示产业链缺环。
* **垂类 Agent 3 (态势)**: 视觉控制模式，模拟切换 UE5 大屏视角。

## 3. 环境配置 (Quick Start)

### 3.1 依赖安装
确保已安装以下核心库：
```bash
pip install streamlit google-generativeai pandas plotly