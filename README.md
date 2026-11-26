# 股神 GuShen — A-Share Stock Analysis Agent for Qoder

> Data-driven A-share analysis: deep dives, intraday T-trading signals, portfolio health checks, multi-stock screening, and win-rate calibration. Every conclusion comes with risk/reward ratio, probability, and 3 scenarios.

完全本地自包含的 Qoder 原生 A 股分析智能体。数据来自 akshare（东财/腾讯/百度公开接口），无需 API key，无需外置依赖。

## 核心能力

- **个股深度分析**：四维框架（基本面/技术面/资金面/消息面）+ 排雷闸门 + 周期定位 + 估值分位
- **做T快评**：盘中决策卡，ATR 自适应阈值，正T/反T 双通道
- **持仓组合体检**：集中度、相关性、风险敞口、逐票建议
- **横向选股**：标的池打分排序，只推过盈亏比闸门的票
- **胜率看板**：历史推荐 T+3/5/10 回填，自我校准

## 安装（3 步）

```bash
# 1. Clone
git clone https://github.com/<your-username>/gushen-agent.git ~/gushen

# 2. 建数据环境（需 Python 3.10~3.12）
bash ~/gushen/tools/setup_data_env.sh

# 3. 注册 Agent（Qoder 用户级）
cp ~/gushen/股神.md ~/.qoder-cn/agents/股神.md
```

重启 Qoder，在对话中即可调用「股神」智能体。

> **路径配置**：agent 定义中 `<GUSHEN_HOME>` 默认为 `~/gushen`。如果你 clone 到其他位置，打开 `~/.qoder-cn/agents/股神.md` 全局替换即可。

## 数据层

```bash
~/gushen/tools/.venv/bin/python ~/gushen/tools/gushen_data.py <command> [args]
```

| 命令 | 作用 |
|------|------|
| `quote <代码>` | 实时盘口（现价/涨跌/量比/换手/PE/PB/市值） |
| `kline <代码> [period] [n]` | K线 + MA/ATR14/RSI14/MACD/量价/支撑压力 |
| `fund <代码>` | 个股资金流（主力/超大/大/中/小单） |
| `valuation <代码>` | PE/PB 历史分位（近五年） |
| `lhb <代码> [days]` | 龙虎榜 |
| `fin <代码>` | 财务摘要 |
| `index` | 大盘指数快照 |

输出单行 JSON，带 `ts` 时间戳与 `source` 字段，供 Agent 反幻觉溯源。

## 目录结构

```
gushen-agent/
├── 股神.md              Agent 定义（复制到 ~/.qoder-cn/agents/）
├── AGENTS.md            工作区会话规则
├── tools/
│   ├── gushen_data.py   数据抓取层（akshare + 腾讯兜底）
│   └── setup_data_env.sh 一键建 venv
├── memory/              跨会话记忆（运行时自动创建）
└── 台账/                推荐台账 + 触发监控（运行时自动创建）
```

## 设计原则

1. **反幻觉**：所有数字必须本回合实时抓取，严禁用记忆补数
2. **排雷优先**：六项闸门未过，一律不推买入
3. **盈亏比硬门槛**：R:R < 2:1 不给买
4. **套牢票只出应对**：永不劝补仓
5. **自我校准**：台账回填 → 胜率看板 → 修正判断偏差

## 依赖

- macOS / Linux（Windows 需 WSL）
- Python 3.10 ~ 3.12
- [Qoder Desktop](https://qoder.ai)（agent 运行宿主）
- akshare + pandas（setup 脚本自动安装）

## License

MIT

## 免责声明

本工具仅为基于公开数据的盘面推演辅助，**不构成投资建议**。A 股荐股涉及投资顾问资质，使用者应自行判断并承担全部投资风险。作者不对任何交易损失负责。