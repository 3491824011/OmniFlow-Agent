import os
import json
from openai import OpenAI


def interactive_api_setup():
    """
    交互式 API 配置向导：读取本地 .env 或在终端弹窗提问
    """
    env_file = ".env"

    # 1. 读取现有的配置 (已修复：读取所有行)
    if os.path.exists(env_file):
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("LLM_API_KEY="):
                    os.environ["LLM_API_KEY"] = line.split("=", 1)[1]
                elif line.startswith("LLM_BASE_URL="):
                    os.environ["LLM_BASE_URL"] = line.split("=", 1)[1]
                elif line.startswith("LLM_MODEL_NAME="):
                    os.environ["LLM_MODEL_NAME"] = line.split("=", 1)[1]

        # 只要读到了 key 就返回，保证后续逻辑畅通
        if "LLM_API_KEY" in os.environ:
            return os.environ["LLM_API_KEY"]

    # 2. 没找到，触发终端交互向导
    print("\n" + "✨" * 25)
    print("🧠 首次唤醒 Planner Agent：需要配置大模型 API")
    print("✨" * 25)
    print("本程序支持所有兼容 OpenAI 格式的接口 (如 DeepSeek, 硅基流动, 阿里通义等)\n")

    api_key = input("🔑 请输入您的 API Key (例如 sk-xxxx...):\n> ").strip()

    base_url = input("\n🌐 请输入 API 基础地址 \n[直接回车则默认使用 OpenAI: https://api.openai.com/v1]:\n> ").strip()
    if not base_url:
        base_url = "https://api.openai.com/v1"

    model_name = input("\n🤖 请输入你要调用的模型名称 \n[直接回车则默认使用 gpt-3.5-turbo]:\n> ").strip()
    if not model_name:
        model_name = "gpt-3.5-turbo"

    # 3. 创建并写入 .env 文件
    with open(env_file, "w", encoding="utf-8") as f:
        f.write(f"LLM_API_KEY={api_key}\n")
        f.write(f"LLM_BASE_URL={base_url}\n")
        f.write(f"LLM_MODEL_NAME={model_name}\n")

    print(f"\n✅ 密钥已安全锁入本地 {env_file} 文件！下次运行将自动读取。")

    os.environ["LLM_API_KEY"] = api_key
    os.environ["LLM_BASE_URL"] = base_url
    os.environ["LLM_MODEL_NAME"] = model_name

    return api_key

class PlannerAgent:
    """
    规划者智能体
    """

    def __init__(self, api_key=None, base_url=None, model_name=None):
        if not api_key:
            api_key = os.getenv("LLM_API_KEY") or interactive_api_setup()
            base_url = base_url or os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
            model_name = model_name or os.getenv("LLM_MODEL_NAME", "gpt-3.5-turbo")

        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model_name = model_name

    def analyze_intent(self, user_prompt, available_ckpts, available_loras, available_workflows):
        """核心推理逻辑"""
        print(f"\n🧠 [大脑运转中] 正在思考如何实现: '{user_prompt}'...")

        system_prompt = f"""
        你是一个资深的 AI 绘画提示词专家。
        用户的需求是：{user_prompt}

        本地可用的大模型(Checkpoints)：{available_ckpts}
        本地可用的微调模型(LoRAs)：{available_loras}
        本地可用的工作流图纸(Workflows)：{available_workflows}

        任务：
        1. 扩写高质量的英文正向提示词。
        2. 写出通用的英文负面提示词。
        3. 从列表中挑选最合适的大模型、LoRA 和 工作流图纸。没有合适的留空。

        必须输出合法的 JSON 格式，不要任何其他文字：
        {{
            "positive_prompt": "masterpiece, 1girl, ...",
            "negative_prompt": "worst quality, ...",
            "target_checkpoint": "模型全名.safetensors",
            "target_lora": "lora全名.safetensors",
            "target_workflow": "图纸全名.json"
        }}
        """

        # 👇 必须补上这块向大模型发起请求的执行逻辑
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"} # 强制要求返回 JSON 格式
            )

            result = response.choices[0].message.content
            print("\n💡 [决策完成] AI 制定的参数组合如下：")
            print(result)
            return json.loads(result)

        except Exception as e:
            print(f"❌ [大脑报错] 请求大模型失败: {e}")
            return None


