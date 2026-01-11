import re
import subprocess
import threading
import queue
import webview

VPS_IP = "47.95.216.131"
USERNAME = "Administrator"
PASSWORD = "你的VPS密码"  # TODO: 改成你的

DEFAULT_LOCAL_URL = "http://127.0.0.1:1001"  # VPS 本机默认端口

HTML = r"""
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>ComfyUI Tunnel 控制台</title>
<style>
  :root{
    --bg: #0b0f17;
    --panel: rgba(255,255,255,.06);
    --panel2: rgba(255,255,255,.08);
    --border: rgba(255,255,255,.10);
    --text: rgba(255,255,255,.92);
    --muted: rgba(255,255,255,.62);
    --accent: #7c5cff;
    --accent2:#3dd6ff;
    --danger:#ff4d6d;
    --ok:#2ee59d;
    --shadow: 0 20px 60px rgba(0,0,0,.45);
    --radius: 18px;
  }
  *{box-sizing:border-box}
  body{
    margin:0;
    font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, "PingFang SC","Microsoft YaHei", Arial;
    background:
      radial-gradient(1200px 700px at 20% 10%, rgba(124,92,255,.18), transparent 55%),
      radial-gradient(900px 600px at 80% 20%, rgba(61,214,255,.14), transparent 55%),
      radial-gradient(800px 600px at 50% 90%, rgba(46,229,157,.10), transparent 60%),
      var(--bg);
    color: var(--text);
    height:100vh;
    overflow:hidden;
  }
  .wrap{
    height:100%;
    display:flex;
    padding:24px;
    gap:18px;
  }
  .left{
    flex: 1.1;
    min-width: 420px;
    background: var(--panel);
    border:1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    padding:22px 22px 18px 22px;
    position:relative;
    overflow:hidden;
  }
  .right{
    flex: .9;
    min-width: 360px;
    background: var(--panel);
    border:1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    padding:18px;
    display:flex;
    flex-direction:column;
    overflow:hidden;
  }
  .title{
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:12px;
    margin-bottom:14px;
  }
  .brand{
    display:flex;
    align-items:center;
    gap:12px;
  }
  .logo{
    width:38px;height:38px;border-radius:12px;
    background: linear-gradient(135deg, rgba(124,92,255,.85), rgba(61,214,255,.65));
    box-shadow: 0 10px 30px rgba(124,92,255,.25);
    position:relative;
  }
  .logo:after{
    content:"";
    position:absolute; inset:10px;
    border-radius:10px;
    background: rgba(0,0,0,.25);
    border:1px solid rgba(255,255,255,.12);
  }
  h1{
    font-size:18px; margin:0; letter-spacing:.3px;
  }
  .sub{
    margin:2px 0 0 0;
    font-size:12px;
    color: var(--muted);
  }
  .badge{
    display:inline-flex;
    align-items:center;
    gap:8px;
    padding:8px 12px;
    border-radius:999px;
    border:1px solid var(--border);
    background: rgba(255,255,255,.04);
    font-size:12px;
    color: var(--muted);
    user-select:none;
  }
  .dot{
    width:8px;height:8px;border-radius:50%;
    background: rgba(255,255,255,.35);
    box-shadow: 0 0 0 4px rgba(255,255,255,.06);
  }
  .dot.ok{ background: var(--ok); box-shadow: 0 0 0 4px rgba(46,229,157,.14);}
  .dot.bad{ background: var(--danger); box-shadow: 0 0 0 4px rgba(255,77,109,.14);}
  .dot.run{ background: var(--accent2); box-shadow: 0 0 0 4px rgba(61,214,255,.14);}

  .card{
    background: var(--panel2);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding:16px;
    margin-top:14px;
  }
  .configList{
    margin-top:12px;
    display:flex;
    flex-direction:column;
    gap:12px;
    max-height: calc(100vh - 320px);
    overflow:auto;
    padding-right:6px;
  }
  .configItem{
    border:1px solid var(--border);
    border-radius: 14px;
    padding:12px;
    background: rgba(0,0,0,.18);
  }
  .configHeader{
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:10px;
  }
  .statusBadge{
    font-size:11px;
    padding:4px 8px;
    border-radius:999px;
    border:1px solid var(--border);
    color: var(--muted);
  }
  .statusReady{ color: var(--muted); }
  .statusRunning{ color: var(--ok); }
  .statusError{ color: var(--danger); }
  .row{
    display:flex;
    gap:12px;
    flex-wrap:wrap;
    margin-top:10px;
  }
  .btn{
    border:none;
    border-radius: 14px;
    padding:12px 14px;
    color: white;
    font-weight: 600;
    letter-spacing:.2px;
    cursor:pointer;
    background: linear-gradient(135deg, rgba(124,92,255,.95), rgba(61,214,255,.85));
    box-shadow: 0 12px 30px rgba(124,92,255,.22);
    transition: transform .08s ease, filter .2s ease, opacity .2s ease;
    user-select:none;
  }
  .btn:hover{ filter: brightness(1.05); }
  .btn:active{ transform: translateY(1px) scale(.99); }
  .btn:disabled{ opacity:.45; cursor:not-allowed; filter:saturate(.4); }

  .btn2{
    background: rgba(255,255,255,.06);
    border:1px solid var(--border);
    box-shadow: none;
    color: var(--text);
  }
  .btnDanger{
    background: rgba(255,77,109,.12);
    border:1px solid rgba(255,77,109,.25);
    color:#ffd8df;
  }

  .field{
    margin-top:10px;
    display:flex;
    gap:10px;
    align-items:center;
  }
  input{
    flex:1;
    background: rgba(0,0,0,.25);
    border:1px solid var(--border);
    border-radius: 14px;
    padding:12px 12px;
    color: var(--text);
    outline:none;
  }
  input::placeholder{ color: rgba(255,255,255,.35); }

  .hint{
    color: var(--muted);
    font-size:12px;
    line-height:1.5;
    margin-top:10px;
  }

  .logTitle{
    display:flex;
    justify-content:space-between;
    align-items:center;
    margin-bottom:10px;
  }
  .log{
    flex:1;
    background: rgba(0,0,0,.30);
    border:1px solid var(--border);
    border-radius: 14px;
    padding:12px;
    overflow:auto;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size:12px;
    line-height:1.45;
    color: rgba(255,255,255,.85);
    white-space: pre-wrap;
  }
  .small{
    font-size:12px;
    color: var(--muted);
  }

  .toast{
    position:absolute;
    right:18px;
    bottom:18px;
    background: rgba(0,0,0,.55);
    border:1px solid var(--border);
    border-radius: 14px;
    padding:10px 12px;
    color: rgba(255,255,255,.9);
    font-size:12px;
    opacity:0;
    transform: translateY(8px);
    transition: all .18s ease;
    pointer-events:none;
  }
  .toast.show{
    opacity:1;
    transform: translateY(0);
  }
</style>
</head>
<body>
<div class="wrap">
  <div class="left">
    <div class="title">
      <div class="brand">
        <div class="logo"></div>
        <div>
          <h1>ComfyUI Cloudflare Tunnel 控制台</h1>
          <div class="sub">支持管理多个目标端口（最多 50 组配置）</div>
        </div>
      </div>
      <div class="badge"><span id="dot" class="dot"></span><span id="statusText">就绪</span></div>
    </div>

    <div class="card">
      <div class="row" style="justify-content:space-between; align-items:center;">
        <div style="font-weight:700;">隧道配置</div>
        <button class="btn btn2" onclick="addConfig()">新增配置</button>
      </div>
      <div id="configList" class="configList"></div>
      <div class="hint">最多可管理 50 组目标地址，数据保存在本地。</div>
    </div>

    <div class="toast" id="toast">已复制</div>
  </div>

  <div class="right">
    <div class="logTitle">
      <div style="font-weight:700;">实时日志</div>
      <div class="small">点击启动后会持续输出</div>
    </div>
    <div id="log" class="log"></div>
  </div>
</div>

<script>
  const MAX_CONFIGS = 50;
  const DEFAULT_URL = "http://127.0.0.1:1001";
  const STR = {
    ready: "\u5c31\u7eea",
    running: "\u8fd0\u884c\u4e2d",
    starting: "\u542f\u52a8\u4e2d",
    stopping: "\u505c\u6b62\u4e2d",
    failed: "\u5931\u8d25",
    start: "\u542f\u52a8",
    stop: "\u505c\u6b62",
    copyUrl: "\u590d\u5236 URL",
    open: "\u6253\u5f00",
    remove: "\u79fb\u9664",
    address: "\u5730\u5740\uff1a",
    name: "\u540d\u79f0",
    config: "\u914d\u7f6e",
    limit: "\u5df2\u5230\u4e0a\u9650",
    noUrl: "\u8fd8\u6ca1\u6709 URL",
    copied: "\u5df2\u590d\u5236",
    urlPrefix: "\u5730\u5740\uff1a"
  };

  function setStatus(kind, text){
    const dot = document.getElementById('dot');
    dot.className = 'dot ' + (kind || '');
    document.getElementById('statusText').innerText = text;
  }
  
  function appendLog(line){
    const el = document.getElementById('log');
    el.textContent += line;
    if(!line.endsWith("\\n")) el.textContent += "\\n";
    el.scrollTop = el.scrollHeight;
  }
  
  function toast(msg){
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.classList.add('show');
    setTimeout(()=>t.classList.remove('show'), 900);
  }

  function loadConfigs(){
    let raw = null;
    try{ raw = localStorage.getItem('tunnelConfigs'); }catch(e){ raw = null; }
    if(raw){
      try{ return JSON.parse(raw); }catch(e){ return []; }
    }
    return [{
      id: String(Date.now()),
      name: "ComfyUI",
      localUrl: DEFAULT_URL,
      publicUrl: "",
      status: STR.ready
    }];
  }

  function saveConfigs(configs){
    try{ localStorage.setItem('tunnelConfigs', JSON.stringify(configs)); }catch(e){}
  }

  let configs = loadConfigs();

  function statusClass(status){
    if(status === STR.running) return 'statusRunning';
    if(status === STR.failed) return 'statusError';
    return 'statusReady';
  }

  function renderConfigs(){
    const list = document.getElementById('configList');
    list.innerHTML = configs.map(c => `
      <div class="configItem" data-id="${c.id}">
        <div class="configHeader">
          <input class="nameInput" value="${c.name || ''}" placeholder="${STR.name}" />
          <span class="statusBadge ${statusClass(c.status)}">${c.status || STR.ready}</span>
        </div>
        <div class="field">
          <input class="urlInput" value="${c.localUrl || ''}" placeholder="${DEFAULT_URL}" />
        </div>
        <div class="row">
          <button class="btn" data-action="start">${STR.start}</button>
          <button class="btn btn2 btnDanger" data-action="stop">${STR.stop}</button>
          <button class="btn btn2" data-action="copy">${STR.copyUrl}</button>
          <button class="btn btn2" data-action="open">${STR.open}</button>
          <button class="btn btn2" data-action="remove">${STR.remove}</button>
        </div>
        <div class="small">${STR.address}<span class="publicUrl">${c.publicUrl || '--'}</span></div>
      </div>
    `).join('');
  }

  function updateConfig(id, patch){
    configs = configs.map(c => c.id === id ? {...c, ...patch} : c);
    saveConfigs(configs);
    renderConfigs();
  }

  function addConfig(){
    if(configs.length >= MAX_CONFIGS){
      toast(STR.limit);
      return;
    }
    configs.push({
      id: String(Date.now() + Math.floor(Math.random()*1000)),
      name: `${STR.config} ${configs.length + 1}`,
      localUrl: DEFAULT_URL,
      publicUrl: "",
      status: STR.ready
    });
    saveConfigs(configs);
    renderConfigs();
  }

  async function startConfig(id){
    const cfg = configs.find(c => c.id === id);
    if(!cfg){ return; }
    setStatus('run', STR.running);
    updateConfig(id, { status: STR.starting });
    appendLog(`[${cfg.name}] ${STR.start} -> ${cfg.localUrl}`);
    try{
      const res = await pywebview.api.start_tunnel(id, cfg.localUrl);
      if(res.ok){
        updateConfig(id, { status: STR.running, publicUrl: res.url });
        appendLog(`[${cfg.name}] ${STR.urlPrefix}${res.url}`);
      }else{
        updateConfig(id, { status: STR.failed });
        appendLog(`[${cfg.name}] ${STR.start} ${STR.failed}?${res.error || 'unknown'}`);
      }
    }catch(e){
      updateConfig(id, { status: STR.failed });
      appendLog(`[${cfg.name}] ${STR.failed}?${e}`);
    }finally{
      setStatus('', STR.ready);
    }
  }

  async function stopConfig(id){
    const cfg = configs.find(c => c.id === id);
    if(!cfg){ return; }
    setStatus('run', STR.stopping);
    updateConfig(id, { status: STR.stopping });
    appendLog(`[${cfg.name}] ${STR.stop}`);
    try{
      const res = await pywebview.api.stop_tunnel(id);
      if(res.ok){
        updateConfig(id, { status: STR.ready, publicUrl: '' });
        appendLog(`[${cfg.name}] ${STR.stop} ${STR.ready}`);
      }else{
        updateConfig(id, { status: STR.failed });
        appendLog(`[${cfg.name}] ${STR.stop} ${STR.failed}?${res.error || 'unknown'}`);
      }
    }catch(e){
      updateConfig(id, { status: STR.failed });
      appendLog(`[${cfg.name}] ${STR.failed}?${e}`);
    }finally{
      setStatus('', STR.ready);
    }
  }

  function copyUrl(id){
    const cfg = configs.find(c => c.id === id);
    if(!cfg || !cfg.publicUrl){
      toast(STR.noUrl);
      return;
    }
    navigator.clipboard.writeText(cfg.publicUrl);
    toast(STR.copied);
  }

  function openUrl(id){
    const cfg = configs.find(c => c.id === id);
    if(!cfg || !cfg.publicUrl){
      toast(STR.noUrl);
      return;
    }
    pywebview.api.open_in_browser(cfg.publicUrl);
  }

  function removeConfig(id){
    configs = configs.filter(c => c.id !== id);
    saveConfigs(configs);
    renderConfigs();
  }

  document.getElementById('configList').addEventListener('click', (e) => {
    const btn = e.target.closest('button');
    if(!btn){ return; }
    const item = e.target.closest('.configItem');
    if(!item){ return; }
    const id = item.getAttribute('data-id');
    const action = btn.getAttribute('data-action');
    if(action === 'start') startConfig(id);
    if(action === 'stop') stopConfig(id);
    if(action === 'copy') copyUrl(id);
    if(action === 'open') openUrl(id);
    if(action === 'remove') removeConfig(id);
  });

  document.getElementById('configList').addEventListener('input', (e) => {
    const item = e.target.closest('.configItem');
    if(!item){ return; }
    const id = item.getAttribute('data-id');
    if(e.target.classList.contains('nameInput')){
      updateConfig(id, { name: e.target.value });
    }
    if(e.target.classList.contains('urlInput')){
      updateConfig(id, { localUrl: e.target.value });
    }
  });

  renderConfigs();
</script>

</body>
</html>
"""

def _ps_escape(s: str) -> str:
    return s.replace("`", "``").replace('"', '`"')

class API:
    """
    通过 PowerShell Remoting（WinRM）远程控制 Windows VPS：
      - 启动/重启 cloudflared quick tunnel
      - 抓取 trycloudflare 随机 URL
      - 停止 cloudflared
    """
    def __init__(self):
        self._last_url = None

    def start_tunnel(self, tunnel_id: str, target_url: str):
        """
        1) 远程后台启动 cloudflared quick tunnel
        2) 从日志中解析 trycloudflare URL
        3) 保存 PID，便于按配置停止
        """
        if not target_url:
            return {"ok": False, "error": "目标地址为空"}

        safe_id = re.sub(r"[^a-zA-Z0-9_-]", "_", tunnel_id or "default")
        esc_id = _ps_escape(safe_id)
        esc_url = _ps_escape(target_url)

        ps = f'''
$sec = ConvertTo-SecureString "{_ps_escape(PASSWORD)}" -AsPlainText -Force
$cred = New-Object System.Management.Automation.PSCredential("{_ps_escape(USERNAME)}", $sec)

Invoke-Command -ComputerName {VPS_IP} -Credential $cred -ScriptBlock {{
    $ErrorActionPreference = "Continue"
    $base = "C:\\cloudflared\\agent"
    New-Item -ItemType Directory -Path $base -Force | Out-Null
    $log = Join-Path $base ("log_{esc_id}.txt")
    $pid = Join-Path $base ("pid_{esc_id}.txt")

    if(Test-Path $pid){{
        $pidValue = Get-Content $pid | Select-Object -First 1
        Stop-Process -Id $pidValue -Force -ErrorAction SilentlyContinue
        Remove-Item $pid -Force -ErrorAction SilentlyContinue
    }}

    $proc = Start-Process -FilePath "C:\\cloudflared\\cloudflared.exe" `
        -ArgumentList "tunnel --url {esc_url}" `
        -WorkingDirectory "C:\\cloudflared" `
        -RedirectStandardOutput $log `
        -RedirectStandardError $log `
        -PassThru
    $proc.Id | Out-File -FilePath $pid -Encoding ascii -Force

    $found = $null
    $deadline = (Get-Date).AddSeconds(25)
    while((Get-Date) -lt $deadline -and -not $found){{
        if(Test-Path $log){{
            $lines = Get-Content $log -Tail 80
            foreach($l in $lines){{
                if($l -match "https://\\S+trycloudflare\\.com"){{
                    $found = $Matches[0]
                    break
                }}
            }}
        }}
        Start-Sleep -Milliseconds 500
    }}

    if($found){{ $found }} else {{ "URL_NOT_FOUND" }}
}}
'''

        try:
            result = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
                capture_output=True,
                text=True,
                timeout=60,
            )
        except Exception as e:
            return {"ok": False, "error": f"无法启动 PowerShell: {e}"}

        out = (result.stdout or "") + (result.stderr or "")
        if result.returncode != 0:
            return {
                "ok": False,
                "error": f"PowerShell 执行失败 (code={result.returncode}): {out.strip()}",
            }

        m = re.search(r"https://\S+trycloudflare\.com", out)
        if not m:
            return {"ok": False, "error": "未捕获到 trycloudflare URL（请检查 WinRM/网络/目标端口）"}

        url = m.group(0).strip()
        return {"ok": True, "url": url}

    def stop_tunnel(self, tunnel_id: str):
        """
        按配置 ID 停止对应的 cloudflared 进程。
        """
        safe_id = re.sub(r"[^a-zA-Z0-9_-]", "_", tunnel_id or "default")
        esc_id = _ps_escape(safe_id)

        ps = f'''
$sec = ConvertTo-SecureString "{_ps_escape(PASSWORD)}" -AsPlainText -Force
$cred = New-Object System.Management.Automation.PSCredential("{_ps_escape(USERNAME)}", $sec)

Invoke-Command -ComputerName {VPS_IP} -Credential $cred -ScriptBlock {{
    $ErrorActionPreference = "Continue"
    $base = "C:\\cloudflared\\agent"
    $pid = Join-Path $base ("pid_{esc_id}.txt")
    if(Test-Path $pid){{
        $pidValue = Get-Content $pid | Select-Object -First 1
        Stop-Process -Id $pidValue -Force -ErrorAction SilentlyContinue
        Remove-Item $pid -Force -ErrorAction SilentlyContinue
        "stopped"
    }} else {{
        "missing"
    }}
}}
'''
        try:
            result = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
                capture_output=True,
                text=True,
                timeout=40,
            )
        except Exception as e:
            return {"ok": False, "error": str(e)}

        out = (result.stdout or "") + (result.stderr or "")
        if result.returncode != 0:
            return {
                "ok": False,
                "error": f"PowerShell 执行失败 (code={result.returncode}): {out.strip()}",
            }
        return {"ok": True, "output": out}

    def open_in_browser(self, url: str):
        """
        让本地默认浏览器打开 URL（pywebview 调用）
        """
        import webbrowser
        webbrowser.open(url)
        return {"ok": True}

if __name__ == "__main__":
    api = API()
    webview.create_window(
        "ComfyUI 控制台",
        html=HTML,
        js_api=api,
        width=980,
        height=620,
        resizable=True,
    )
    webview.start()
