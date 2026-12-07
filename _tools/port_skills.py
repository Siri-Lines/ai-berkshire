"""Port xbtlin/ai-berkshire (Claude Code / Codex skills) into a WorkBuddy skill package.

Source : D:\\Project\\ai-berkshire\\upstream   (read-only checkout of the upstream repo)
Target : C:\\Users\\Siri\\.workbuddy\\skills\\ai-berkshire

Transformations applied to each skills/*.md:
  * `$ARGUMENTS`            -> "用户请求" (WorkBuddy passes the request via the conversation)
  * `python3 tools/x.py`    -> `$AB_PY $AB_TOOLS/x.py`
  * `skills/<name>.md`      -> `references/<name>.md`
  * TeamCreate / shutdown   -> WorkBuddy Agent-tool equivalents
  * Claude-only `.claude` permission precheck -> dropped (WebSearch is always available)
  * a standard adapter banner is prepended to every reference file
"""

import os
import re
import shutil

SRC = r"D:\Project\ai-berkshire\upstream"
DST = r"C:\Users\Siri\.workbuddy\skills\ai-berkshire"
REPORTS_DIR = "D:/Project/ai-berkshire/reports"
PY = "C:/Users/Siri/.workbuddy/binaries/python/versions/3.13.12/python.exe"
TOOLS = "C:/Users/Siri/.workbuddy/skills/ai-berkshire/scripts"

# name -> (display_name, purpose)
SKILLS = {
    "investment-research": ("四大师综合深度研究", "对一家上市公司做全方位投资研究：数据收集 → 生意本质(段永平) → 护城河(巴菲特) → 逆向思考(芒格) → 管理层 → 文明趋势(李录) → 估值与安全边际，输出综合决策备忘录"),
    "investment-team": ("多 Agent 并行投研团队", "启动 4 个并行子 Agent（商业模式/财务估值/行业竞争/风险管理层），各自独立联网检索与判断，team-lead 汇总研判，输出四维评分总表与分层建仓建议"),
    "management-deep-dive": ("管理层纵深研究", "“买股票就是买人”——当管理层是核心变量时，深挖关键人物的履历、诚信、资本配置记录与激励机制"),
    "private-company-research": ("未上市公司深度研究", "研究蚂蚁、SpaceX、小红书等信息稀缺的未上市公司：多源拼凑财务、逐项标注置信度、四种估值方法交叉、退出路径分析"),
    "deep-company-series": ("深度长文系列", "用 3-8 篇长文把一个公司拆透，公众号/视频号级深度系列，含事实核查标准"),
    "earnings-review": ("财报精读", "只读一手财报原文（年报/季报），不依赖二手研报，像巴菲特一样读年报"),
    "earnings-team": ("财报精读团队", "四大师并行解读财报 → 编辑润色 → 读者评审 → 产出可直接发布的文章"),
    "industry-research": ("产业链全景扫描", "从一个投资主题出发，构建投资逻辑链，按产业链环节切片扫描全球上市公司并给出组合配置"),
    "industry-funnel": ("行业漏斗筛选", "全市场 → 粗筛 ≤10 家 → 终选 3 家深度分析，按组合互补性而非打分排序"),
    "quality-screen": ("去劣筛选", "7 条硬指标快速排除非一流公司，支持个股/行业/指数/主题批量筛"),
    "bottleneck-hunter": ("供应链瓶颈猎手", "从超级趋势出发，寻找产业链上的物理瓶颈环节与套利机会"),
    "era-alpha": ("时代 α 捕手", "识别时代级高增长主线中的核心 α，验证增长可持续性，给出介入与退出纪律"),
    "investment-checklist": ("买入前 Checklist", "六关快速筛选（能力圈→好生意→护城河→管理层→安全边际→决策纪律），10 分钟决定是否值得深入，支持多公司横向对比"),
    "income-investment": ("收益型股票分析", "区分可持续收益、机会型高息与收益率陷阱，结合税负与持有期分析股息投资"),
    "portfolio-review": ("组合管理与优化", "从“研究公司”升级到“管理组合”：仓位、集中度、相关性与再平衡"),
    "thesis-tracker": ("投资论文追踪", "买入后的纪律系统：持续跟踪投资论文是否被证伪，给出加仓/减仓/清仓信号"),
    "thesis-drift": ("投资论文漂移检测", "对比两份论文或报告，区分事实变化、估值变化与措辞变化"),
    "news-pulse": ("股价异动快速归因", "股价大涨/大跌时 10 分钟搞清发生了什么：4 维并行侦察 + 归因排序 + 性质判断（价值事件/情绪波动/真因不明/混合）"),
    "dyp-ask": ("段永平问答", "以段永平的思维方式思考任何问题——商业、投资、人生"),
    "financial-data": ("财务数据获取与交叉验证规范", "规定关键数据必须来自 2 个独立来源、误差 >1% 告警，含 A 股/台股取数脚本用法"),
    "wechat-article": ("微信公众号文章", "作者、编辑、读者三个 Agent 协作，产出可发布的公众号文章"),
}

ADAPTER = """> **WorkBuddy 适配说明（优先级高于下文任何客户端专有指令）**
>
> 本文件由 `xbtlin/ai-berkshire` 的 `skills/{fname}` 移植而来，方法论与流程保持原样，仅做客户端适配。
>
> - **输入**：原文中的 `$ARGUMENTS` / "用户请求" = 调用本 skill 时用户给出的目标（公司名、股票代码、行业方向等）。
> - **并行子 Agent**：用 **Agent 工具**启动（`run_in_background: true`、`subagent_type: "general-purpose"`、`name` 必须唯一）。**不要用 TeamCreate**，也不要发送 `shutdown_request`——子 Agent 返回结果后自动结束。
> - **联网**：WebSearch / WebFetch 原生可用，**无需任何权限预检**。原文中检查 `.claude/settings.local.json` 白名单的步骤一律跳过。
> - **计算脚本**：`$AB_PY $AB_TOOLS/<脚本>.py`，其中
>   `$AB_PY` = `{py}`
>   `$AB_TOOLS` = `{tools}`
> - **报告输出目录**：`{reports}`（不存在就创建）。
> - **金融严谨性**：所有计算走脚本（decimal 精确十进制），禁止 LLM 心算；关键数据至少 2 个独立来源交叉验证。

"""


def adapt(text: str, fname: str) -> str:
    # 1. drop the Claude-only WebSearch permission precheck block
    text = re.sub(
        r"###\s*第一步¾：WebSearch 权限预检.*?(?=\n###\s*第二步)",
        "### 第一步¾：联网能力确认\n\nWorkBuddy 中 WebSearch / WebFetch 原生可用，无需权限预检，直接进入第二步。\n",
        text,
        flags=re.S,
    )

    # 2. multi-agent plumbing
    text = text.replace(
        "使用 TeamCreate 创建团队：",
        "用 **Agent 工具**并行启动下列子 Agent（每个 Agent 给唯一 `name`，`run_in_background: true`）：",
    )
    text = re.sub(r"^-\s*agent_type:\s*`team-lead`[ \t]*$", "- 你自己即 team-lead，负责汇总研判", text, flags=re.M)
    text = re.sub(r"^-\s*team_name:\s*(.+)$", r"- 建议 Agent `name` 前缀：\1", text, flags=re.M)
    text = text.replace("### 第二步：创建团队", "### 第二步：启动并行子 Agent")
    text = re.sub(
        r"向\s*\d*\s*个?\s*Agent\s*发送\s*shutdown_request[^。\n]*[。]?",
        "子 Agent 返回结果后即自动结束，无需 shutdown_request。",
        text,
    )
    text = re.sub(
        r"通过 SendMessage[^，。\n]*shutdown_request[^。\n]*[。]?",
        "子 Agent 返回结果后即自动结束，无需 shutdown_request。",
        text,
    )

    # 3. commands and paths
    text = text.replace("python3 tools/", "$AB_PY $AB_TOOLS/")
    text = text.replace("python tools/", "$AB_PY $AB_TOOLS/")
    text = re.sub(r"(?<![\w$/])tools/", "$AB_TOOLS/", text)
    text = text.replace("$AB_TOOLS/$AB_TOOLS/", "$AB_TOOLS/")
    text = re.sub(r"skills/([a-z\-]+)\.md", r"references/\1.md", text)
    text = text.replace("/tmp/", "%TEMP%/")

    # 4. arguments placeholder
    text = text.replace("$ARGUMENTS", "用户请求")

    return ADAPTER.format(fname=fname, py=PY, tools=TOOLS, reports=REPORTS_DIR) + text


def main() -> int:
    ref_dir = os.path.join(DST, "references")
    scripts_dir = os.path.join(DST, "scripts")
    os.makedirs(ref_dir, exist_ok=True)
    os.makedirs(scripts_dir, exist_ok=True)

    # reference files
    for fname in sorted(SKILLS):
        src = os.path.join(SRC, "skills", fname + ".md")
        body = open(src, encoding="utf-8").read()
        open(os.path.join(ref_dir, fname + ".md"), "w", encoding="utf-8").write(adapt(body, fname + ".md"))
    print("wrote", len(SKILLS), "reference files")

    # calculator scripts (stdlib-only; xueqiu_scraper needs playwright so it is optional)
    n = 0
    for f in sorted(os.listdir(os.path.join(SRC, "tools"))):
        if f.endswith(".py"):
            shutil.copyfile(os.path.join(SRC, "tools", f), os.path.join(scripts_dir, f))
            n += 1
    print("copied", n, "scripts")

    # routing table for SKILL.md
    rows = []
    for name, (display, purpose) in SKILLS.items():
        rows.append(f"| [`{name}`](references/{name}.md) | {display} | {purpose} |")
    open(os.path.join(DST, "_routes.md"), "w", encoding="utf-8").write(
        "| Skill | 名称 | 用途 |\n|---|---|---|\n" + "\n".join(rows) + "\n"
    )
    print("wrote routing table")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
