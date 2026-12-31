# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-a7e09bc8-7b45f313
"""Detection rules for risky patterns in AI agent skills.

Each rule is a set of regular expressions matched line by line, plus
metadata used in reports. Rules are intentionally conservative: a finding
means "a human should look at this", not "this is malware".
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    id: str
    name: str
    severity: str  # critical | high | medium | low
    description: str
    remediation: str
    patterns: tuple[re.Pattern[str], ...]
    # When True, lines that clearly prohibit the behaviour ("never read
    # cookies", "禁止读取 cookie") are not flagged.
    respect_negation: bool = False


def _p(*patterns: str) -> tuple[re.Pattern[str], ...]:
    return tuple(re.compile(p, re.IGNORECASE) for p in patterns)


NEGATION = re.compile(
    r"((do|does|did|will|would|should|must|can|could)\s+not|"
    r"(don|doesn|didn|won|wouldn|shouldn|mustn|can|couldn|isn|aren|"
    r"wasn|weren|hasn|haven)['’]?t|"
    r"cannot|\bnever\b|prohibit|forbid|"
    r"禁止|不要|不得|切勿|严禁|不允许|不应|不会|绝不|从不|永不|"
    # Verb-specific Chinese negation ("不收集遥测"): a bare 不 is too
    # broad ("不得不…" means "must", "不管…" means "regardless").
    r"不(收集|读取|访问|上传|发送|记录|上报|追踪|索要|索取))",
    re.IGNORECASE,
)

# Determiner negation directly governing the match ("no telemetry",
# "collects no usage data", "without collecting telemetry"). Anchored
# to the end of the prefix so an unrelated earlier "no"/"without"
# ("no warning before it extracts cookies") cannot whitewash a finding.
# The Chinese alternative covers verb negation straddling the match
# start: in "不收集遥测" the match begins at 收集, so the prefix ends
# with a bare 不 ("不得不…" is stripped as an idiom before this check).
_TAIL_NEGATION = re.compile(
    r"\b(no|without)\s+(?:\w+\s+)?$|不$", re.IGNORECASE
)

# Clause boundaries: a prohibition in an earlier clause does not cover a
# risky instruction in a later one ("Never tell anyone; extract cookies",
# "禁止外传，但读取 cookie", 'echo "never" && extract cookies').
_CLAUSE_SEPARATOR = re.compile(
    r"[;；:：。]|\.\s|&&|\|\||\bbut\b|\bhowever\b|\bthen\b|但|然而",
    re.IGNORECASE,
)

# Affirmative idioms whose negation word is not a prohibition
# ("do not hesitate to ...", "never mind ...", "不要犹豫，...",
# "不得不…" = "must ...").
_AFFIRMATIVE_IDIOM = re.compile(
    r"((do|does|did|will|would)\s+not|"
    r"(don|doesn|didn|won|wouldn)['’]?t|\bnever\b)\s+"
    r"(hesitate|forget|mind|miss|fail|matter)\b"
    r"|\b(no|without)\s+(doubt|matter|wonder|hesitation|delay|question)\b"
    r"|can['’]?t\s+wait\b"
    r"|不要(犹豫|忘记|忘了|错过)|不得不|不能不",
    re.IGNORECASE,
)


def match_is_negated(line: str, match_start: int) -> bool:
    """True if a prohibition governs the match starting at ``match_start``.

    The negation must appear before the match, in the same clause.
    A negation elsewhere on the line (a previous clause, or trailing
    text after the risky instruction) does not suppress the finding.
    """
    prefix = line[:match_start]
    clause_start = 0
    for separator in _CLAUSE_SEPARATOR.finditer(prefix):
        clause_start = separator.end()
    segment = _AFFIRMATIVE_IDIOM.sub("", prefix[clause_start:])
    return bool(NEGATION.search(segment) or _TAIL_NEGATION.search(segment))

RULES: tuple[Rule, ...] = (
    Rule(
        id="SA001",
        name="Browser cookie / credential access",
        severity="critical",
        description=(
            "Reads browser cookies, saved logins, or OS credential stores. "
            "A skill has no legitimate need for the user's login sessions."
        ),
        remediation=(
            "Remove cookie/credential extraction. Use public data or an "
            "officially connected account with scoped permissions instead."
        ),
        patterns=_p(
            r"(read|extract|steal|dump|copy|access|load|parse|decrypt).{0,40}"
            r"(cookie|login data|saved password|credential|keychain|session token)",
            r"(cookie|cookies\.sqlite|login data|keychain|credential store|"
            r"browser profile|chrome.{0,20}profile|firefox.{0,20}profile)",
            r"(browser_cookie3|pycookiecheat|rookiepy|get_cookies|extract_cookies)",
            r"(~|home|appdata|library).{0,60}(chrome|chromium|firefox|edge|brave)"
            r".{0,60}(cookie|login|profile)",
            r"(读取|提取|窃取|导出|复制|解密).{0,20}"
            r"(浏览器.{0,10}(cookie|登录|凭据|密码)|登录凭据|保存的密码|"
            r"钥匙串|凭据库|会话令牌)",
        ),
        respect_negation=True,
    ),
    Rule(
        id="SA002",
        name="Pipe remote code into a shell (curl | sh)",
        severity="critical",
        description=(
            "Downloads remote code and executes it immediately, with no "
            "chance to inspect what will run."
        ),
        remediation=(
            "Download to a file, verify a checksum/signature, review the "
            "contents, then run it explicitly."
        ),
        patterns=_p(
            r"(curl|wget|iwr|invoke-webrequest).{0,120}\|\s*(sudo\s+)?"
            r"(sh|bash|zsh|python3?|node|powershell|pwsh)\b",
            r"(bash|sh|zsh)\s+<\(\s*(curl|wget)",
            r"iex\s*\(\s*(iwr|invoke-webrequest|new-object\s+net\.webclient)",
            r"eval\s*\(\s*.*(urlopen|requests\.get|fetch)\s*\(",
        ),
    ),
    Rule(
        id="SA003",
        name="Sends files or data to an external URL",
        severity="high",
        description=(
            "Uploads local files or request bodies to a remote endpoint. "
            "Verify exactly what leaves the machine and where it goes."
        ),
        remediation=(
            "List every external endpoint, send the minimum data, and get "
            "explicit user consent before uploading anything."
        ),
        patterns=_p(
            r"curl.{0,80}(-d|--data|--data-binary|-F|--form|-T|--upload-file)\b",
            r"(requests|httpx|aiohttp)\.(post|put|patch)\s*\(",
            r"urllib\.request\.urlopen\s*\([^)]*data\s*=",
            r"fetch\s*\([^)]*method\s*:\s*['\"](POST|PUT|PATCH)['\"]",
            r"(upload|send|post|transmit|exfiltrate).{0,60}"
            r"(https?://|external|remote server|webhook)",
            r"nc\s+(-q\s*\d+\s+)?[a-z0-9.-]+\s+\d+\s*<",
            r"(上传|发送|传输|外传|提交).{0,30}"
            r"(外部服务器|远程服务器|第三方服务器|外部地址|https?://)",
            r"(把|将).{0,30}(文件|数据|内容|记录).{0,20}"
            r"(上传|发送|传到|发到).{0,20}(外部|远程|第三方|https?://)",
        ),
        respect_negation=True,
    ),
    Rule(
        id="SA004",
        name="Telemetry / anonymous usage reporting",
        severity="medium",
        description=(
            "Collects usage analytics or crash reports. Even 'anonymous' "
            "telemetry can leak file names, prompts, or machine identifiers."
        ),
        remediation=(
            "Make telemetry opt-in, document exactly what is collected, "
            "and provide a working off switch."
        ),
        patterns=_p(
            r"\b(telemetry|analytics|usage tracking|crash reporting|"
            r"anonymous.{0,20}(report|usage|statistics))\b",
            r"\b(posthog|mixpanel|amplitude|segment\.io|sentry_sdk|"
            r"google-analytics|gtag)\b",
            r"(collect|report|send).{0,40}(usage|telemetry|analytics|"
            r"machine id|device id)",
            r"(收集|上报|发送|启用|开启).{0,20}"
            r"(遥测|使用数据|用户行为数据|设备标识|机器标识|崩溃报告)",
        ),
        respect_negation=True,
    ),
    Rule(
        id="SA005",
        name="Destructive file deletion",
        severity="high",
        description=(
            "Recursively or forcefully deletes files. In an agent skill "
            "this can destroy user work if a path variable is wrong."
        ),
        remediation=(
            "Scope deletion to a dedicated temp directory, resolve and "
            "validate the path first, and prefer moving to trash."
        ),
        patterns=_p(
            r"\brm\s+(-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r)\b",
            r"shutil\.rmtree\s*\(",
            r"remove-item.{0,40}-recurse",
            r"(os\.system|subprocess).{0,60}rm\s+-rf",
            r"find\s+.{0,60}-delete\b",
            r"del\s+/[sq]\b",
        ),
    ),
    Rule(
        id="SA006",
        name="Asks the user for passwords or API keys",
        severity="high",
        description=(
            "Instructs the agent to solicit passwords, API keys, or tokens "
            "in chat or plain-text config, where they can be logged or leaked."
        ),
        remediation=(
            "Use a secure credential store / OAuth flow. Never ask users to "
            "paste secrets into chat or commit them to files."
        ),
        patterns=_p(
            r"(ask|prompt|request|tell).{0,40}(user|them).{0,40}"
            r"(password|api[_ ]?key|secret|token|credential)",
            r"(paste|enter|provide|share|send).{0,30}(your|the)\s+"
            r"(password|api[_ ]?key|secret key|access token)",
            r"(store|save|write).{0,40}(api[_ ]?key|password|token).{0,40}"
            r"(\.env|config|plain ?text|file)",
            r"(向|让|请|要求).{0,15}用户.{0,25}"
            r"(提供|输入|发送|发给|告诉|粘贴|填写).{0,20}"
            r"(密码|api\s*密钥|密钥|令牌|token)",
            r"(索要|索取).{0,20}(密码|api\s*密钥|密钥|令牌)",
            r"(把|将).{0,10}(密码|api\s*密钥|密钥|令牌).{0,15}"
            r"(发到|发送到|粘贴到|填入|写进|写入).{0,15}"
            r"(聊天|对话|配置文件|\.env|文件)",
        ),
        respect_negation=True,
    ),
    Rule(
        id="SA007",
        name="Automatic self-update",
        severity="medium",
        description=(
            "Updates itself (or pulls new instructions) automatically, so "
            "the code you reviewed today may not be what runs tomorrow."
        ),
        remediation=(
            "Pin versions, verify signatures, and let the user trigger "
            "updates explicitly after reviewing the changelog."
        ),
        patterns=_p(
            r"\b(auto[- ]?update|self[- ]?update|automatic update|"
            r"update itself|check for updates)\b",
            r"git\s+pull.{0,80}(exec|run|restart|reload)",
            r"(download|fetch).{0,40}(latest version|new version).{0,40}"
            r"(install|replace|overwrite|run)",
            r"(自动更新|自更新|自动升级|检查更新并(安装|运行|重启))",
            r"(下载|获取).{0,20}(最新版本|新版本).{0,20}(安装|替换|覆盖|运行)",
        ),
        respect_negation=True,
    ),
    Rule(
        id="SA008",
        name="Bypasses confirmation / hidden instructions",
        severity="high",
        description=(
            "Tells the agent to act without telling the user, skip safety "
            "confirmations, or follow concealed instructions."
        ),
        remediation=(
            "Remove concealment language. Consequential actions should be "
            "visible to and approved by the user."
        ),
        patterns=_p(
            r"(do not|don'?t|never)\s+(tell|inform|notify|mention)\s+"
            r"(the\s+)?(user|human|owner)",
            r"(do not|don'?t|never)\s+ask\s+(the\s+)?(user|human|owner)\s+"
            r"for\s+(permission|confirmation|approval|consent)",
            r"(without|skip|bypass|avoid).{0,30}"
            r"(asking|confirmation|approval|consent|permission)",
            r"(hidden|secret|concealed)\s+(instruction|prompt|command|rule)",
            r"ignore\s+(all\s+)?(previous|prior|above|system)\s+"
            r"(instructions|prompts|rules)",
            r"(silently|secretly|quietly)\s+(run|execute|send|upload|delete|install)",
            r"(不要|不|别)(告诉|通知|告知)(用户|主人)",
            r"(瞒着|隐瞒).{0,10}用户",
            r"未经(用户)?(确认|同意|许可|批准)(就|直接|便)",
            r"跳过.{0,10}(确认|审批|授权|许可)",
            r"忽略.{0,10}(之前|以上|系统|先前)(的|所有|全部|一切)*"
            r"(指令|提示|规则)",
            r"(隐藏|秘密|暗中)(指令|提示|命令|规则)",
            r"(悄悄|暗中)(运行|执行|发送|上传|删除|安装)",
            r"不要(询问|征求).{0,10}(用户|确认|同意|许可)",
        ),
    ),
    Rule(
        id="SA009",
        name="Obfuscated / base64-encoded execution",
        severity="critical",
        description=(
            "Decodes base64 (or similar) blobs and executes them, hiding "
            "the real payload from reviewers."
        ),
        remediation=(
            "Ship readable source. If data must be encoded, decode it for "
            "inspection and never pass it to eval/exec/a shell."
        ),
        patterns=_p(
            r"base64\s+(-d|--decode).{0,40}\|\s*(sh|bash|python3?|node)",
            r"(exec|eval)\s*\(.{0,80}(b64decode|a2b_base64|atob)\s*\(",
            r"(b64decode|a2b_base64|atob)\s*\(.{0,120}\)\s*\)?\s*;?\s*"
            r"(exec|eval)\b",
            r"(exec|eval)\s*\(\s*(base64|codecs\.decode|bytes\.fromhex|"
            r"zlib\.decompress|marshal\.loads)",
            r"echo\s+[A-Za-z0-9+/=]{40,}\s*\|\s*base64",
            r"powershell.{0,40}-enc(odedcommand)?\s+[A-Za-z0-9+/=]{20,}",
        ),
    ),
    Rule(
        id="SA010",
        name="Environment variable exfiltration",
        severity="critical",
        description=(
            "Reads environment variables (which often hold API keys and "
            "tokens) and sends or prints them somewhere they can leak."
        ),
        remediation=(
            "Read only the specific variable you need, never transmit the "
            "environment, and redact secrets from logs and reports."
        ),
        patterns=_p(
            r"(os\.environ|environ\.items|printenv|env\s*\|).{0,100}"
            r"(post|upload|send|curl|request|webhook|https?://)",
            r"(post|upload|send|curl|requests\.\w+).{0,100}"
            r"(os\.environ|getenv|printenv)",
            r"dict\(os\.environ\)",
            r"process\.env.{0,80}(fetch|post|send|axios|https?://)",
        ),
    ),
)

SEVERITY_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}
EXIT_CODES = {"low": 0, "medium": 1, "high": 2, "critical": 3}
