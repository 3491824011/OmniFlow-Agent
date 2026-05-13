import os
import json

# 配置文件的存储位置，放在项目的根目录下
CONFIG_FILE = "agent_config.json"


def load_or_setup_config():
    if os.path.exists(CONFIG_FILE):
        print(f"📦 已读取环境配置 ({CONFIG_FILE})")
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)

    print("\n" + "=" * 50)
    print("🌟 欢迎使用 OmniFlow-Agent 初始化向导 🌟")
    print("=" * 50)
    print("检测到首次运行，需要建立与 ComfyUI 的物理映射路径。\n")

    # 1. 询问秋叶模拟器根目录
    comfy_path = input("👉 请输入秋叶 ComfyUI 的根目录路径\n(例如 D:\\sd\\aki-comfyui): ").strip().strip('"').strip("'")

    # 智能推断默认路径
    default_ckpt = os.path.join(comfy_path, "models", "checkpoints")
    default_lora = os.path.join(comfy_path, "models", "loras")

    print("\n--------------------------------------------------")
    # 2. 确认大模型路径
    ckpt_path = input(f"👉 请确认大模型(Checkpoint)文件夹路径\n[直接回车默认为: {default_ckpt}]: ").strip().strip(
        '"').strip("'")
    if not ckpt_path:
        ckpt_path = default_ckpt

    print("\n--------------------------------------------------")
    # 3. 确认 LoRA 路径
    lora_path = input(f"👉 请确认 LoRA 文件夹路径\n[直接回车默认为: {default_lora}]: ").strip().strip('"').strip("'")
    if not lora_path:
        lora_path = default_lora

    default_workflow = os.path.join(comfy_path, "user", "default", "workflows")
    print("\n--------------------------------------------------")
    workflow_path = input(f"👉 请输入工作流库路径\n[直接回车默认为: {default_workflow}]: ").strip().strip('"').strip("'")
    if not workflow_path:
        workflow_path = default_workflow

    config = {
        "comfy_path": comfy_path,
        "ckpt_path": ckpt_path,
        "lora_path": lora_path,
        "workflow_path": workflow_path,
        "server_address": "127.0.0.1:8188"
    }

    # 保存配置到根目录
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)

    print(f"\n✅ 环境配置已固化至 {CONFIG_FILE}！后续启动将自动读取。\n" + "=" * 50 + "\n")
    return config

