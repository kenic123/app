import requests
import json

CNB_API = "https://api.cnb.cool"
REPO = "W3C/33095019/tt03"
TOKEN = "01aadUf1m7ffrs97OmTYkaVps7d"

# 你已经验证能打开的 ComfyUI 公网地址
COMFY_URL = "http://47.95.216.131:1001/"

# 构造 CNB API 地址
url = f"{CNB_API}/{REPO}/-/build/start"

# 要发送给 CNB 的数据
payload = {
    "event": "api_trigger_in_cnb",
    "branch": "main",
    "env": {
        "KEEP_ALIVE": "1",
        "START_MODE": "comfyui"
    }
}

# HTTP 头，告诉 CNB：我是带 token 来的
headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

print("▶ 正在向 CNB 请求启动 ComfyUI ...")

r = requests.post(url, json=payload, headers=headers, timeout=30)

print("HTTP 状态码:", r.status_code)

data = r.json()
print("\nCNB 原始返回：")
print(json.dumps(data, ensure_ascii=False, indent=2))

# 判断是否成功
if r.status_code in (200, 201) and data.get("success"):
    print("\n✅ 已成功触发 ComfyUI 容器")
    print("日志地址:", data.get("buildLogUrl"))
    print("\n🌐 在浏览器打开 ComfyUI：")
    print(COMFY_URL)
else:
    print("\n❌ 启动失败")
    print("错误信息:", data.get("errmsg") or data.get("message"))
