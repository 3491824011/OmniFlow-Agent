import os
import json
import copy


class WorkflowMutator:
    """
    负责解析、修改 ComfyUI 的 JSON 工作流，以及扫描本地模型库。
    """

    def __init__(self, ckpt_path, lora_path):
        self.ckpt_path = ckpt_path
        self.lora_path = lora_path

    def load_workflow(self, json_filepath):
        """安全加载工作流文件"""
        if not os.path.exists(json_filepath):
            print(f"❌ [数据层] 找不到工作流文件: {json_filepath}")
            return None
        with open(json_filepath, 'r', encoding='utf-8') as f:
            # 使用 deepcopy 保证我们在内存中修改的是副本，不污染原始数据
            return copy.deepcopy(json.load(f))

    def list_models(self, path_type):
        """
        扫描本地模型库
        :param path_type: "checkpoints" 或 "loras"
        """
        folder_path = self.ckpt_path if path_type == "checkpoints" else self.lora_path

        if not os.path.exists(folder_path):
            print(f"⚠️ [数据层] 路径不存在: {folder_path}")
            return []

        # 兼容常见的模型后缀
        valid_extensions = ('.safetensors', '.ckpt', '.pt')
        models = [f for f in os.listdir(folder_path) if f.endswith(valid_extensions)]
        return models

    def set_checkpoint(self, workflow, target_model_name):
        """遍历图节点，寻找并替换基础大模型"""
        for node_id, node_info in workflow.items():
            # 确保 node_info 是字典，防止非 API 格式的 JSON 导致崩溃
            if isinstance(node_info, dict) and node_info.get("class_type") == "CheckpointLoaderSimple":
                old_model = node_info["inputs"]["ckpt_name"]
                if old_model != target_model_name:
                    node_info["inputs"]["ckpt_name"] = target_model_name
                    print(f"🔧 [节点修改] Checkpoint: [{old_model}] -> [{target_model_name}]")
                return True

        print("⚠️ [数据层] 工作流中未找到 CheckpointLoaderSimple 节点！")
        return False

    def set_lora(self, workflow, target_lora_name, strength_model=1.0, strength_clip=1.0):
        """
        遍历图节点，寻找并替换 LoRA 模型及权重
        """
        for node_id, node_info in workflow.items():
            if node_info.get("class_type") == "LoraLoader":
                old_lora = node_info["inputs"]["lora_name"]

                node_info["inputs"]["lora_name"] = target_lora_name
                node_info["inputs"]["strength_model"] = strength_model
                node_info["inputs"]["strength_clip"] = strength_clip

                print(f"🔧 [节点修改] LoRA: [{old_lora}] -> [{target_lora_name}] (权重: {strength_model})")
                return True

        print("⚠️ [数据层] 工作流中未找到 LoraLoader 节点！")
        return False

    def set_prompt(self, workflow, positive_prompt, negative_prompt=""):
        """
        智能寻找并替换正负向提示词。
        采用双重保险策略：优先读取节点标题(Title)，若无标题则按顺序盲猜(1正2负)。
        """
        pos_injected = False
        neg_injected = False

        for node_id, node_info in workflow.items():
            # 找到所有的文本编码节点
            if node_info.get("class_type") == "CLIPTextEncode":

                # 获取你在 ComfyUI 里给节点改的名字（如果有的话）
                title = node_info.get("_meta", {}).get("title", "").lower()

                # 策略 1：如果标题里带有 "positive" 或 "正"
                if "positive" in title or "正" in title:
                    node_info["inputs"]["text"] = positive_prompt
                    print(f"🎯 [精确制导] 找到正向提示词节点(ID:{node_id})，已注入。")
                    pos_injected = True
                    continue

                # 策略 2：如果标题里带有 "negative" 或 "负"
                if "negative" in title or "负" in title:
                    node_info["inputs"]["text"] = negative_prompt
                    print(f"🎯 [精确制导] 找到负向提示词节点(ID:{node_id})，已注入。")
                    neg_injected = True
                    continue

                # 策略 3：默认碰到的第一个是正向，第二个是负向
                if not pos_injected:
                    node_info["inputs"]["text"] = positive_prompt
                    print(f"盲猜 🎯 [兜底注入] 默认第一个文本节点(ID:{node_id})为正向，已注入。")
                    pos_injected = True
                elif pos_injected and not neg_injected:
                    node_info["inputs"]["text"] = negative_prompt
                    print(f"盲猜 🎯 [兜底注入] 默认第二个文本节点(ID:{node_id})为负向，已注入。")
                    neg_injected = True

        if not pos_injected:
            print("⚠️ [数据层] 严重警告：工作流中未找到 CLIPTextEncode 节点，提示词注入失败！")
        return pos_injected


