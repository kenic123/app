# Repository Guidelines

## Project Structure & Module Organization
- `main.py` 包含 pywebview 界面（HTML/CSS/JS）以及 PowerShell 远程控制逻辑。
- UI 以 `HTML` 字符串内嵌，没有独立的 `assets/` 目录。
- 配置常量位于 `main.py` 顶部（`VPS_IP`、`USERNAME`、`PASSWORD`、`REMOTE_COMFY_LOCAL`）。

## Build, Test, and Development Commands
- `python main.py` 启动桌面 UI，并提供隧道控制。
- 依赖未锁定；缺什么装什么（示例：`pip install pywebview`）。
- 无构建流程；本地开发直接运行脚本。

## Coding Style & Naming Conventions
- Python 使用 4 空格缩进；常量为大写，函数使用 `snake_case`。
- UI 文案保留在 `HTML` 块内，除非需要动态生成。
- 未配置格式化或 lint；改动保持小而一致。

## Testing Guidelines
- 当前没有自动化测试。
- 手动验证：启动应用、点击 Start/Stop，确认 URL 出现且日志更新。

## Commit & Pull Request Guidelines
- 当前目录没有 git 历史，暂无既定提交规范。
- 如需规范，建议使用简短祈使句（如“Add tunnel stop handling”），并在 PR 中写明验证步骤。

## Security & Configuration Notes
- 凭据直接写在 `main.py` 中，避免提交真实密钥。
- 优先使用环境变量或本地配置文件，并从版本控制中排除。
