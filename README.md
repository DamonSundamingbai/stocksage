<div align="center">

# 🏆 股神 StockSage

**The A-Share Analysis Agent That Refuses to Hallucinate.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/DamonSundamingbai/stocksage?style=social)](https://github.com/DamonSundamingbai/stocksage/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/DamonSundamingbai/stocksage?style=social)](https://github.com/DamonSundamingbai/stocksage/network/members)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Qoder](https://img.shields.io/badge/runtime-Qoder_Desktop-8A2BE2)](https://qoder.ai)
[![akshare](https://img.shields.io/badge/data-akshare-orange)](https://github.com/akfamily/akshare)

[English](#english) · [中文](#中文) · [安装](#安装-install) · [示例输出](#示例输出-demo)

</div>

---

## English

**StockSage** is a fully local, zero-API-key stock analysis agent for [Qoder Desktop](https://qoder.ai). It pulls real-time A-share data via [akshare](https://github.com/akfamily/akshare) (Eastmoney / Tencent / Baidu public endpoints) and delivers structured, quantified conclusions — never vibes.

### Why StockSage?

| Problem | StockSage's Answer |
|---------|----------------|
| LLMs hallucinate prices | **Anti-hallucination gate**: every number must come from a live fetch this turn, with timestamp + source |
| "Buy the dip!" on broken stocks | **6-point risk gate**: fails any → no buy recommendation, period |
| Vague "looks bullish" | **Mandatory R:R ≥ 2:1** + probability % + bull/base/bear scenarios |
| Averaging down into losses | **Hard rule**: trapped positions get exit plans only, never "add more" |
| No feedback loop | **Self-calibrating ledger**: T+3/5/10 backfill → win-rate dashboard → bias correction |

### 5 Modes

1. **Deep Dive** — 4-dimension framework (fundamentals / technicals / fund flow / news) + cycle positioning + valuation percentile
2. **T-Trade Signal** — intraday decision card, ATR-adaptive thresholds, long-T / short-T dual channel
3. **Portfolio Health Check** — concentration, correlation, risk exposure, per-position advice
4. **Multi-Stock Screening** — score & rank a watchlist, only surface tickers that pass the R:R gate
5. **Win-Rate Dashboard** — historical recommendation backfill, hit-rate by scenario, calibration insights

### Quick Start

```bash
git clone https://github.com/DamonSundamingbai/stocksage.git ~/stocksage
bash ~/stocksage/tools/setup_data_env.sh          # needs Python 3.10–3.12
cp ~/stocksage/股神.md ~/.qoder-cn/agents/股神.md   # register agent
```

Restart Qoder → invoke "股神" in any conversation. Done.

---

## 中文

**股神**——完全本地自包含的 Qoder 原生 A 股分析智能体。数据来自 akshare（东财/腾讯/百度公开接口），**无需 API key，无需外置依赖，无需 Claude CLI**。

信条：不预测神迹，只死磕盘面。用结构化数据、可量化的结论和持续的自我复盘说话。

### 核心能力

- **个股深度分析**：四维框架（基本面/技术面/资金面/消息面）+ 排雷闸门 + 周期定位 + 估值分位
- **做T快评**：盘中决策卡，ATR 自适应阈值，正T/反T 双通道
- **持仓组合体检**：集中度、相关性、风险敞口、逐票建议
- **横向选股**：标的池打分排序，只推过盈亏比闸门的票
- **胜率看板**：历史推荐 T+3/5/10 回填，自我校准

### 设计原则

1. **反幻觉**：所有数字必须本回合实时抓取，严禁用记忆补数
2. **排雷优先**：六项闸门未过，一律不推买入
3. **盈亏比硬门槛**：R:R < 2:1 不给买
4. **套牢票只出应对**：永不劝补仓
5. **自我校准**：台账回填 → 胜率看板 → 修正判断偏差

---

## 安装 Install

```bash
# 1. Clone
git clone https://github.com/DamonSundamingbai/stocksage.git ~/stocksage

# 2. 建数据环境（需 Python 3.10~3.12）
bash ~/stocksage/tools/setup_data_env.sh

# 3. 注册 Agent（Qoder 用户级）
cp ~/stocksage/股神.md ~/.qoder-cn/agents/股神.md
```

重启 Qoder，在对话中即可调用「股神」智能体。

> **路径配置**：agent 定义中 `<STOCKSAGE_HOME>` 默认为 `~/stocksage`。clone 到其他位置时，打开 `~/.qoder-cn/agents/股神.md` 全局替换路径即可。

**依赖**：macOS / Linux（Windows 需 WSL）· Python 3.10–3.12 · [Qoder Desktop](https://qoder.ai) · akshare + pandas（自动安装）

---

## 示例输出 Demo

输入：`分析下紫光股份，今天跌穿了`

```
# 股神：紫光股份(000938)

数据时效：2026-11-25 收盘 20.96 元 [腾讯@16:14]

## 排雷结论：闸门未通过
- Q3 毛利率环比 -3.33pct，现金流 -85.76 亿
- 缩量阴跌破位（量比 0.71），非洗盘

## 结论三件套
- R:R = 1.3:1 < 2:1 → 不买
- 三情景：牛10%(→24-25) | 基准50%(20-22.5磨底) | 熊40%(→18.5-19.5)
- 认错线：收盘破 20.5 无条件清仓
- 反弹减仓带：21.9–22.2

以上仅为基于公开数据的盘面推演，不构成投资建议。
```

---

## 数据层 Data Layer

```bash
~/stocksage/tools/.venv/bin/python ~/stocksage/tools/stocksage_data.py <command> [args]
```

| 命令 Command | 作用 Description |
|------|------|
| `quote <code>` | 实时盘口 Real-time quote (price/vol/PE/PB/cap) |
| `kline <code> [period] [n]` | K线+指标 Candles + MA/ATR/RSI/MACD/S&R |
| `fund <code>` | 资金流 Fund flow (main/super/big/mid/small) |
| `valuation <code>` | 估值分位 PE/PB historical percentile |
| `lhb <code> [days]` | 龙虎榜 Top trader list |
| `fin <code>` | 财务摘要 Financial summary |
| `index` | 大盘快照 Market index snapshot |

每行输出单条 JSON，带 `ts` 时间戳与 `source` 字段 → 反幻觉溯源。

---

## 目录结构 Structure

```
stocksage/
├── 股神.md              Agent definition → copy to ~/.qoder-cn/agents/
├── AGENTS.md            Workspace session rules
├── tools/
│   ├── stocksage_data.py   Data layer (akshare + Tencent fallback)
│   └── setup_data_env.sh One-click venv setup
├── memory/              Cross-session memory (auto-created at runtime)
└── 台账/                Recommendation ledger + trigger monitor (auto-created)
```

---

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=DamonSundamingbai/stocksage&type=Date)](https://star-history.com/#DamonSundamingbai/stocksage&Date)

---

## Contributing

PRs welcome! Ideas: more data sources, backtesting engine, sector rotation model, English agent definition.

## License

[MIT](LICENSE) — use it, fork it, ship it.

## 免责声明 Disclaimer

本工具仅为基于公开数据的盘面推演辅助，**不构成投资建议**。A 股荐股涉及投资顾问资质，使用者应自行判断并承担全部投资风险。作者不对任何交易损失负责。

This tool is for informational purposes only and does **NOT** constitute investment advice. Users bear all trading risks.