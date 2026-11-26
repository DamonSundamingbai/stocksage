# 推广文案（直接复制发布）

---

## 1. V2EX（发到 /go/share 或 /go/programmer）

**标题**：开源了一个 A 股分析 AI Agent，完全本地跑，不幻觉、不劝补仓

**正文**：

做了个 Qoder 原生的 A 股分析智能体「股神」，MIT 开源，分享给各位。

痛点：让 LLM 分析股票，它张嘴就来一个价格，全是幻觉。追跌的票它劝你补仓，套牢更深。

股神的解法：
- 所有数字必须本回合实时抓取（akshare 东财/腾讯/百度），带时间戳和来源，抓不到就说抓不到，绝不编
- 六项排雷闸门：公告利空/财报变脸/政策依赖/突发利空/票性交底/套牢票只出应对，缺一项不推买入
- 盈亏比 < 2:1 硬门槛，过不了就不给买
- 结论必带：R:R + 概率 + 牛/基准/熊三情景 + 具体点位
- 台账自动回填 T+3/5/10 结果，算命中率，自我校准

无需 API key，无需外置依赖，clone 下来跑个 setup 脚本就能用。

GitHub：https://github.com/DamonSundamingbai/gushen-agent

欢迎 star / fork / PR，也欢迎吐槽分析框架哪里不合理。

---

## 2. 掘金（发到 人工智能 / 量化交易 标签）

**标题**：我用 AI Agent 做 A 股分析，如何让它不幻觉、不劝补仓、结论可量化

**正文**：

## 问题

让 ChatGPT/Claude 分析一只股票，你会得到：
- 一个不知道哪来的"现价"（幻觉）
- "建议逢低补仓"（套牢票最毒的建议）
- "看好后市"（没有盈亏比、没有概率、没有止损位）

## 股神的方案

开源了一个 Qoder 原生 Agent，核心设计：

**1. 反幻觉数据层**

所有行情/财务/资金数字必须本回合通过 akshare 实时抓取，输出带 `ts` 时间戳 + `source` 字段。抓不到就如实说"未取到"，严禁用训练数据补。

**2. 排雷闸门（最高优先级）**

买入推荐前六项逐项过：近30天公告扫描 → 财报同比方向 → 政策依赖 → 近3天突发 → 票性交底 → 套牢票只出应对。缺任一项，不推。

**3. 结论三件套**

任何买/卖/加建议必附：
- 盈亏比 R:R = (目标-现价)/(现价-止损)，< 2:1 不给买
- 主观成功概率 %
- 牛/基准/熊三情景 + 目标区间

**4. 自我校准**

推荐写入台账 → T+3/5/10 自动回填实际涨跌 → 算命中率/平均盈亏比 → 输出"哪类判断准/不准"。

## 安装

```bash
git clone https://github.com/DamonSundamingbai/gushen-agent.git ~/gushen
bash ~/gushen/tools/setup_data_env.sh
cp ~/gushen/股神.md ~/.qoder-cn/agents/股神.md
```

三步，无需 API key。

## 链接

- GitHub：https://github.com/DamonSundamingbai/gushen-agent
- 已提 PR 到 akshare 生态推荐：https://github.com/akfamily/akshare/pull/7511

MIT 开源，欢迎贡献。

---

## 3. Reddit r/algotrading（English）

**Title**: [Open Source] GuShen — an AI agent for China A-share analysis that refuses to hallucinate prices

**Body**:

I built and open-sourced **GuShen**, a fully local stock analysis agent for [Qoder Desktop](https://qoder.ai) that analyzes China A-shares using real-time data from [akshare](https://github.com/akfamily/akshare).

**The problem it solves:** LLMs hallucinate stock prices, recommend averaging down into broken positions, and give vague "looks bullish" conclusions with no quantified risk.

**Design principles:**

1. **Anti-hallucination gate** — every number must come from a live API fetch this turn (timestamp + source attached). If the fetch fails, it says so. Never fills from training data.
2. **6-point risk gate** — scans announcements, earnings direction, policy dependency, recent news, stock character, and trapped-position rules. Fails any → no buy rec.
3. **Hard R:R threshold** — risk/reward < 2:1 = no buy, period. Every conclusion includes R:R + probability % + bull/base/bear scenarios with price targets.
4. **Never average down** — trapped positions get exit plans only.
5. **Self-calibrating ledger** — recommendations logged → T+3/5/10 actual returns backfilled → win-rate dashboard → bias correction.

**Stack:** Python + akshare (Eastmoney/Tencent/Baidu public endpoints) + Qoder agent runtime. No API keys. No cloud dependency. MIT licensed.

**Repo:** https://github.com/DamonSundamingbai/gushen-agent

Happy to discuss the framework design, especially the risk gate logic and calibration approach. PRs welcome.

---

## 4. Twitter/X（短推文）

Just open-sourced 股神 GuShen 🏆 — an AI agent for China A-share analysis that:
✅ Fetches every price live (zero hallucination)
✅ Refuses to recommend buying if R:R < 2:1
✅ Never tells you to average down
✅ Self-calibrates via win-rate ledger

MIT, no API key needed.
github.com/DamonSundamingbai/gushen-agent

#OpenSource #AlgoTrading #AIShares #Qoder

---

*以上文案按需修改后发布。V2EX/掘金/Reddit 需要你自己的账号登录发布。*