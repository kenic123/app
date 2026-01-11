import requests
# ↑ 导入第三方库 requests，用来发 HTTP 请求（GET/POST 等）。
#   你现在就是用它去调用 CNB 的 API。

CNB_API = "https://api.cnb.cool"
# ↑ CNB 的 API 服务地址（域名）。后面所有请求都会拼到这个域名下面。

REPO = "W3C/33095019/tt03"
# ↑ 目标仓库的“路径/标识”（slug）。
#   你要启动哪个仓库的流水线/云开发任务，就填哪个。

TOKEN = "01aadUf1m7ffrs97OmTYkaVps7d"   # 你说可以写死
# ↑ 访问令牌（Access Token）。
#   CNB API 用它判断“你是谁、你有没有权限对这个仓库做操作”。

url = f"{CNB_API}/{REPO}/-/build/start"
# ↑ 拼出最终要调用的接口 URL。
#   /-/build/start 这个接口的语义是：“触发一次构建/流水线”（也就是你说的启动任务）。
#   所以最后 url 会长成：
#   https://api.cnb.cool/W3C/33095019/tt03/-/build/start

payload = {
    "event": "api_trigger_in_cnb",
    # ↑ 你要触发的事件名（event）。
    #   CNB 会去仓库里的 .cnb.yml 里找同名的事件配置，然后按那段配置来执行。
    #   你之前 422 的原因就是：没找到这个 event 的配置。

    "branch": "main",
    # ↑ 指定用哪个分支的配置（通常 .cnb.yml 在 main 分支）。
    #   如果你把 .cnb.yml 放在别的分支，这里就要改成对应分支名。

    "env": {
        "KEEP_ALIVE": "1",
        # ↑ 给这次任务注入一个环境变量 KEEP_ALIVE=1。
        #   这不是 CNB 固定字段，而是你在 .cnb.yml / welcome.sh 里可以读取到的变量。
        #   你可以用它控制脚本走不同逻辑，比如“是否 sleep infinity 保活”。

        "START_MODE": "comfyui"
        # ↑ 同理，注入 START_MODE=comfyui。
        #   让你的脚本知道：这次启动的目标是 ComfyUI，而不是别的任务。
    }
}
# ↑ payload 就是你要发给 CNB 的“请求体（JSON）”。
#   CNB 后端收到后，会根据 event/branch/env 这些信息去启动对应任务。

headers = {
    "Authorization": f"Bearer {TOKEN}",
    # ↑ HTTP 请求头：Authorization。
    #   "Bearer xxx" 是一种常见的认证方式（OAuth2/Bearer Token 风格）。
    #   服务器看到这个头，就用 TOKEN 来鉴权。
    #
    #   如果不带这个头，通常会返回 401/403。

    "Content-Type": "application/json",
    # ↑ 告诉服务器：我发送的请求体是 JSON 格式。
    #   因为你下面用 json=payload 发送，requests 会把 payload 序列化成 JSON。
    #   加这个头能确保服务端按 JSON 解析。
    
    # （可选）"Accept": "application/json",
    # ↑ 可选：告诉服务器“我希望你返回 JSON”。
}

r = requests.post(url, json=payload, headers=headers, timeout=30)
# ↑ 发起一个 HTTP POST 请求：
#   - url：请求地址（触发 build/start）
#   - json=payload：把 payload 自动转成 JSON 放进请求体
#   - headers：把认证信息 + 内容类型带上
#   - timeout=30：最多等 30 秒，如果 30 秒没响应就抛异常（防止卡住）
#
# 返回值 r 是 Response 对象，里面包含：
#   r.status_code  HTTP 状态码（200/422/403 等）
#   r.text         返回的原始文本（通常是 JSON 字符串）
#   r.json()       把返回内容解析成 Python dict（前提是返回是 JSON）

print(r.status_code)
# ↑ 打印 HTTP 状态码：
#   200/201 通常代表“已受理/成功触发”
#   422 通常代表“参数/配置不匹配”（比如找不到 event）
#   403 通常代表“权限不够”

print(r.text)
# ↑ 打印服务器返回的内容（一般是 JSON 字符串）。
#   你之前看到的：
#   {"sn": "...", "buildLogUrl": "...", "success": true, ...}
#   就是从这里打印出来的。

# （可选）如果你想直接拿到 sn 和 buildLogUrl，用这个：
# data = r.json()
# print("sn:", data.get("sn"))
# print("log:", data.get("buildLogUrl"))
