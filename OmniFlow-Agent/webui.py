import streamlit as st
import os
import glob
import time
import random

os.environ['http_proxy'] = ''
os.environ['https_proxy'] = ''
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''


def get_latest_image(comfy_path):
    output_dir = os.path.join(comfy_path, "output")
    if not os.path.exists(output_dir):
        return None

    # 扫描所有的 png 和 jpg 文件
    list_of_files = glob.glob(os.path.join(output_dir, "*.png")) + glob.glob(os.path.join(output_dir, "*.jpg"))
    if not list_of_files:
        return None

    # 按创建时间/修改时间排序，找出最新的一张
    latest_file = max(list_of_files, key=os.path.getctime)
    return latest_file


# 导入核心模块
from core import load_or_setup_config, ComfyClient, WorkflowMutator, auto_launch_comfyui
from agents import PlannerAgent


# ================= 页面配置 =================
st.set_page_config(page_title="OmniFlow Agent", page_icon="🚀", layout="wide")  # 改为宽屏模式

st.title("🚀 OmniFlow 自动驾驶舱")


# ================= 1. 初始化后台系统 =================
@st.cache_resource
def init_system():
    auto_launch_comfyui()
    config = load_or_setup_config()
    client = ComfyClient(server_address=config.get('server_address', '127.0.0.1:8188'))
    mutator = WorkflowMutator(ckpt_path=config['ckpt_path'], lora_path=config['lora_path'])
    planner = PlannerAgent()
    return config, client, mutator, planner

config, client, mutator, planner = init_system()

st.sidebar.header("📁 本地模型资产库")

# 1. 读取并扫描外部工作流库
workflow_dir = config.get("workflow_path", ".")
all_workflows = []
if os.path.exists(workflow_dir):
    all_workflows = [f for f in os.listdir(workflow_dir) if f.endswith(".json")]
else:
    st.sidebar.error(f"找不到工作流路径: {workflow_dir}")

workflow_options = ["🤖 自动(AI选择)"] + all_workflows
selected_workflow_name = st.sidebar.selectbox("选择基础工作流 (JSON)", workflow_options)

# 2. 扫描大模型和 LoRA
ckpts = ["🤖 自动(AI选择)"] + mutator.list_models("checkpoints")
loras = ["✨ 自动(AI选择)", "🚫 不使用LoRA"] + mutator.list_models("loras")

# 3. 渲染 UI 控件 (确保只出现一次！)
selected_ckpt = st.sidebar.selectbox("选择 Checkpoint (大模型)", ckpts)
selected_lora = st.sidebar.selectbox("选择 LoRA 插件", loras)
ai_prompt_enhance = st.sidebar.toggle("启用 AI 提示词扩写", value=True)

st.sidebar.divider()
st.sidebar.caption(f"当前路径: {config['comfy_path']}")
# ================= 2. 界面交互区 =================
user_intent = st.text_area("🎙️ 请输入您的生图需求：",
                           placeholder=" ",
                           height=100)

if st.button("开始炼丹 ⚡", type="primary", use_container_width=True):
    if not user_intent:
        st.warning("需求不能为空哦！")
    else:
        with st.status("正在全自动执行工作流...", expanded=True) as status:

            # --- 步骤 1: 资产情报获取 ---
            st.write("🧠 正在分析需求并匹配模型与工作流...")
            plan = planner.analyze_intent(user_intent, ckpts[1:], loras[2:], all_workflows)

            # --- 🛡️ 安全检查：只有大脑有回馈，才进行后续所有操作 ---
            if plan:
                st.write("🔧 正在重写底层计算图...")

                # --- 步骤 2: 决策逻辑合并---
                final_ckpt = selected_ckpt if selected_ckpt != "🤖 自动(AI选择)" else plan.get("target_checkpoint")

                if selected_lora == "🚫 不使用LoRA":
                    final_lora = None
                elif selected_lora != "✨ 自动(AI选择)":
                    final_lora = selected_lora
                else:
                    final_lora = plan.get("target_lora")

                # --- 步骤 3: 确定最终 JSON 文件并加载 ---
                if selected_workflow_name == "🤖 自动(AI选择)":
                    final_workflow_file = plan.get("target_workflow")
                else:
                    final_workflow_file = selected_workflow_name

                # 拼接完整的绝对路径
                if final_workflow_file:
                    full_workflow_path = os.path.join(workflow_dir, final_workflow_file)
                    workflow = mutator.load_workflow(full_workflow_path)
                else:
                    st.error("❌ 未指定工作流文件！")
                    st.stop()

                # 🎲 步骤 3.1: 暴力破解缓存，强制打乱随机种子
                import random
                for node_id, node_info in workflow.items():
                    if "inputs" in node_info and "seed" in node_info["inputs"]:
                        node_info["inputs"]["seed"] = random.randint(1, 999999999999999)

                # 🔧 步骤 3.2: 注入模型、LoRA 和 提示词
                if final_ckpt:
                    mutator.set_checkpoint(workflow, final_ckpt)
                if final_lora:
                    mutator.set_lora(workflow, final_lora)

                p_prompt = plan.get("positive_prompt") if ai_prompt_enhance else user_intent
                n_prompt = plan.get("negative_prompt", "")

                with st.expander("查看最终渲染参数"):
                    st.write(f"**使用工作流:** {final_workflow_file}")
                    st.write(f"**使用模型:** {final_ckpt}")
                    st.write(f"**使用LoRA:** {final_lora}")
                    st.write(f"**最终正向词:** {p_prompt}")

                mutator.set_prompt(workflow, p_prompt, n_prompt)

                # --- 步骤 4: 执行渲染 ---
                st.write("🔥 正在呼叫显卡渲染...")
                success = client.generate(workflow)

                if success:
                    status.update(label="🎉 渲染完成！", state="complete")
                    st.balloons()
                    latest_image_path = get_latest_image(config.get("comfy_path"))
                    if latest_image_path:
                        st.image(latest_image_path, caption="✨ AI 生成结果", use_container_width=True)
                    else:
                        st.warning("渲染成功，但在 output 文件夹中未找到最新图片。")
                else:
                    status.update(label="❌ 渲染失败，请检查 ComfyUI 终端", state="error")

            else:
                st.error("🚫 大脑连接失败：API 请求超时或网络异常。")
                st.info("💡 提示：这通常是因为本地代理软件劫持了请求，或大模型服务器当前太拥挤。程序已尝试强制直连。")
                status.update(label="❌ 任务终止：请求超时", state="error")