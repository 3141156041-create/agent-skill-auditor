# 打包说明 / Packaging — agent-skill-auditor（AI技能安全审计）

## 普通用户：直接下载使用（推荐）
1. 打开本仓库右侧 **Releases**，下载对应系统的文件：
   - Windows：`agent-skill-auditor-windows.exe`，双击运行（命令行工具会打开窗口显示用法；带参数时在终端运行 `agent-skill-auditor-windows.exe --help`）
   - macOS：`agent-skill-auditor-macos`，首次打开若提示未验证开发者，右键 → 打开
   - Linux：`agent-skill-auditor-linux`，先 `chmod +x agent-skill-auditor-linux` 再运行
2. 无需安装 Python，无需联网（工具本身零依赖、本地运行）。

> 若 Releases 暂无文件，说明维护者还没打 tag 发布；可用下面的源码一键启动，或等自动打包完成。

## 源码一键启动（已装 Python 3.10+）
- Windows：双击 `start-windows.bat`（可把要处理的文件拖到它上面）
- macOS：双击 `start-mac.command`
- Linux：`./start-linux.sh`
- 命令行：`PYTHONPATH=src python -m skill_auditor --help`

## 维护者：自动打包发布
推一个版本 tag 即自动打包三系统并发布到 Releases：
```bash
git tag v0.1.0 && git push origin v0.1.0
```
GitHub Actions（`.github/workflows/build-release.yml`）会在 Windows/macOS/Linux 上用 PyInstaller 打单文件，
产物 `agent-skill-auditor-windows.exe` / `agent-skill-auditor-macos` / `agent-skill-auditor-linux` 自动上传到该 tag 的 Release。
也可手动触发：仓库 Actions 页 → Build downloadable binaries → Run workflow（只产 artifact，不发 Release）。

## 本地手动打包
```bash
pip install pyinstaller
pyinstaller --onefile --name agent-skill-auditor --paths src pack_entry.py
# Windows 另加：--windowed --icon assets/icon.ico
# 产物在 dist/ 下
```

## 图形窗口

- 双击 exe（无参数）打开简约窗口：自动检测本机技能 / MCP 位置、一键检查、手动选路径、在线更新横幅；Windows 打包带 `--windowed --icon assets/icon.ico`，无黑框。
- 带参数运行（如 `agent-skill-auditor-windows.exe --help`）仍走原命令行，输出显示在控制台。
- 源码：双击 `start-windows.bat` / `start-mac.command` 或 `./start-linux.sh` 打开窗口；加参数则走命令行。

## 窗口与在线更新

- 无参数打开新窗口（本机服务 + 应用模式窗口，关窗进程退出不残留）；
  `--tk` 为旧窗口兜底，`--self-test` 为无界面冒烟测试，带其他参数走原命令行。
- 打开时自动检测常见技能 / MCP 目录（只读，失败在界面明示），可一键全部检查或手动填路径。
- 打开时检查 GitHub Releases（`3141156041-create/agent-skill-auditor`），有新版顶部横幅
  一键下载对应系统安装包到「下载」文件夹；侧边栏可手动检查，离线不影响打开。
  命令行 `agent-skill-auditor update [--download]` 同理。
