import os
from core import load_or_setup_config, ComfyClient, WorkflowMutator, auto_launch_comfyui
from agents import PlannerAgent


def main():
    print("\n" + "=" * 50)
    print("🚀 OmniFlow-Agent 终极自动驾驶模式启动")
    print("=" * 50)

    if not auto_launch_comfyui():
        return

    # 1. 检查并获取本地 ComfyUI 路径
    config = load_or_setup_config()

    # 2. 检查并获取 LLM API 配置
    planner = PlannerAgent()

    # 3. 实例化核心引擎
    client = ComfyClient(server_address=config.get('server_address', '127.0.0.1:8188'))
    mutator = WorkflowMutator(ckpt_path=config['ckpt_path'], lora_path=config['lora_path'])

    # 4. 接收人类最高指令
    print("\n" + "-" * 50)
    user_intent = input("🎙️ 请输入您的生图需求\n(例如：画一个叫zhixu的女师尊，水彩风格，要有仙气)\n> ").strip()
    if not user_intent:
        print("需求不能为空，程序退出。")
        return

    # 5. 扫描本地资产库，给大脑提供情报
    checkpoints = mutator.list_models("checkpoints")
    loras = mutator.list_models("loras")

    # 6. 思考与策略制定
    plan = planner.analyze_intent(user_intent, checkpoints, loras)
    if not plan:
        print("❌ AI 思考失败，请检查网络或 API Key。")
        return

    # 7. 加载基础工作流
    workflow = mutator.load_workflow("workflow_api.json")
    if not workflow:
        print("🛑 致命错误：当前目录下找不到 workflow_api.json。请先从 ComfyUI 导出。")
        return

    print("\n--- 正在重写底层计算图 (JSON 注入) ---")

    # 动态切换大模型
    if plan.get("target_checkpoint"):
        mutator.set_checkpoint(workflow, plan["target_checkpoint"])

    # 动态切换 LoRA
    if plan.get("target_lora"):
        mutator.set_lora(workflow, plan["target_lora"])

    #动态替换提示词节点
    if plan.get("positive_prompt"):
        mutator.set_prompt(workflow, plan.get("positive_prompt"), plan.get("negative_prompt", ""))

    # 打印提示词以供检查
    print(f"📝 注入正向提示词: {plan.get('positive_prompt')[:50]}...")
    print(f"📝 注入负向提示词: {plan.get('negative_prompt')[:50]}...")
    print("--- 计算图重写完成 ---\n")

    # 8. 发送给显卡执行
    print("🔥 正在呼叫 RTX 4060 显卡，准备渲染...")
    success = client.generate(workflow)

    if success:
        print("\n🎉 自动化流程圆满结束！请前往 ComfyUI 的 outputs 文件夹验收大作！")
    else:
        print("\n❌ 自动化流程执行失败，请检查 ComfyUI 终端报错。")


if __name__ == "__main__":
    main()