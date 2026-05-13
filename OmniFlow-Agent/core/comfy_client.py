import json
import urllib.request
import urllib.parse
import websocket
import uuid


class ComfyClient:
    """
    负责与 ComfyUI API 进行底层通信的网络客户端。
    纯粹的传输层：与具体的业务逻辑（生图内容）完全解耦。
    """

    def __init__(self, server_address="127.0.0.1:8188"):
        self.server_address = server_address
        self.client_id = str(uuid.uuid4())

    def queue_prompt(self, prompt_workflow):
        """向 ComfyUI 的 HTTP 接口发送工作流字典"""
        p = {"prompt": prompt_workflow, "client_id": self.client_id}
        data = json.dumps(p).encode('utf-8')
        req = urllib.request.Request(f"http://{self.server_address}/prompt", data=data)

        try:
            response = urllib.request.urlopen(req)
            return json.loads(response.read())
        except Exception as e:
            print(f"❌ [网络层] HTTP 请求发送失败: {e}")
            return None

    def generate(self, prompt_workflow):
        """
        发送请求并建立 WebSocket 监听显卡进度
        """
        ws = websocket.WebSocket()
        try:
            # 1. 建立长连接
            ws.connect(f"ws://{self.server_address}/ws?clientId={self.client_id}")
            print(f"📡 [网络层] WebSocket 成功连接至 {self.server_address}")

            # 2. 发送任务并获取任务 ID
            queue_response = self.queue_prompt(prompt_workflow)
            if not queue_response:
                return False

            prompt_id = queue_response['prompt_id']
            print(f"📦 [网络层] 任务已排队，ID: {prompt_id}")

            # 3. 实时监听渲染进度
            while True:
                out = ws.recv()
                if isinstance(out, str):
                    message = json.loads(out)

                    # 检查执行进度
                    if message['type'] == 'progress':
                        data = message['data']
                        print(f"\r⏳ [网络层] GPU 渲染进度: {data['value']}/{data['max']} 步", end="")

                    # 🚨精准拦截 ComfyUI 后端崩溃信号！
                    elif message['type'] == 'execution_error':
                        error_msg = message.get('data', {}).get('exception_message', '未知错误')
                        print(f"\n❌ [网络层] ComfyUI 引擎内部崩溃: {error_msg}")
                        return False

                    # 检查是否全部执行完毕
                    elif message['type'] == 'executing':
                        data = message['data']
                        if data['node'] is None and data['prompt_id'] == prompt_id:
                            print("\n✅ [网络层] GPU 节点运算全部完成！")
                            break

            return True

        except ConnectionRefusedError:
            print(f"❌ [网络层] 连接被拒绝！请确认 ComfyUI 是否已启动，且地址 {self.server_address} 正确。")
            return False
        except Exception as e:
            print(f"❌ [网络层] 发生未知错误: {e}")
            return False
        finally:
            ws.close()


