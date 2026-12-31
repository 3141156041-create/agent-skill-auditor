---
title: agent-skill-auditor 在线版
emoji: 🛡️
colorFrom: blue
colorTo: indigo
sdk: static
pinned: false
license: mit
short_description: 安装 AI 智能体技能前先审查——浏览器本地扫描，文件不出本机
---

# agent-skill-auditor 在线版

粘贴 SKILL.md 或上传技能文件，10 条规则即时扫描（cookie 提取、curl|sh、外部上传、
遥测、删文件、索要密钥、自动更新、隐藏指令、base64 混淆、环境变量外传）。
扫描 100% 在浏览器本地完成，文件不上传任何服务器。

- GitHub: https://github.com/3141156041-create/agent-skill-auditor
- 赞助: https://afdian.com/a/musediary

## 部署步骤（主人登录 ModelScope 后操作，约 3 分钟）

1. 打开 https://modelscope.cn/studios 登录账号 Liyu000，点「创建创空间」。
2. 名称填 `agent-skill-auditor`，SDK 类型选 **Static（静态）**，可见性选公开。
3. 把本目录的 `index.html` 和 `README.md` 上传到创空间仓库根目录
   （网页端「文件」页上传，或 git push 到创空间仓库）。
4. 等待部署完成，打开创空间页面验证：粘贴一段含 `curl ... | sh` 的文本应报 SA002。
5. 把创空间链接发回给 Muse，同步到头条/GitHub README 引流。
