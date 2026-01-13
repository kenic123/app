import requests

CNB_API = "https://api.cnb.cool"
REPO = "W3C/33095019/tt03"
TOKEN = "01aadUf1m7ffrs97OmTYkaVps7d"   # 你说可以写死

url = f"{CNB_API}/{REPO}/-/build/start"

payload = {
    "event": "api_trigger_in_cnb",
    "branch": "main",
    "env": {
        "KEEP_ALIVE": "1",
        "START_MODE": "comfyui"
    }
}

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
}

r = requests.post(url, json=payload, headers=headers, timeout=30)
print(r.status_code)
print(r.text)
