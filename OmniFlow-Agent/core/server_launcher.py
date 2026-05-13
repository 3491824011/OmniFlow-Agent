import socket
import subprocess
import time
import os
import json


def is_server_running(port=8188, host='127.0.0.1'):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1)
        try:
            return s.connect_ex((host, port)) == 0
        except Exception:
            return False


def auto_launch_comfyui(config_path="agent_config.json"):

    if is_server_running():
        print("✅ [系统自检] 检测到 ComfyUI 引擎已在后台运行，直接放行。")
        return True

    print("⚠️ [系统自检] ComfyUI 引擎未启动，准备自动唤醒...")

    if not os.path.exists(config_path):
        print("❌ 找不到 agent_config.json，请先运行程序完成基础配置。")
        return False

    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    launcher_path = config.get("launcher_path")
    if not launcher_path or not os.path.exists(launcher_path):
        print("\n" + "*" * 50)
        print("⚙️ 首次自启动配置：需要指定 ComfyUI 启动文件")
        print("由于您使用的是秋叶整合包，您可以直接填入【A启动器.exe】的完整路径。")
        print("（如果您在目录下有 run_nvidia_gpu.bat，填那个可以实现真正的零点击启动！）")
        default_base = config.get('comfy_path', 'D:/sd')
        launcher_path = input(
            f"👉 请输入启动文件路径 (例如 {default_base}\\A启动器.exe):\n> ").strip().strip('"').strip("'")

        # 保存
        config["launcher_path"] = launcher_path
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)

    try:
        print(f"🚀 正在呼叫执行程序: {launcher_path}")

        subprocess.Popen([launcher_path], cwd=os.path.dirname(launcher_path),
                         creationflags=subprocess.CREATE_NEW_CONSOLE)

        print("⏳ 等待引擎点火 (如果您指定的是A启动器，请在弹出的界面点击'一键启动')...")
        timeout = 300
        for _ in range(timeout):
            if is_server_running():
                print("\n✅ 引擎点火成功！端口 8188 已接通！\n")
                time.sleep(2) 
                return True
            time.sleep(1)
            print(".", end="", flush=True)

        print("\n❌ 启动超时，请检查弹出的 ComfyUI 窗口是否报错。")
        return False

    except Exception as e:
        print(f"\n❌ 启动器调用失败: {e}")
        return False