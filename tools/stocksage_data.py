#!/usr/bin/env python3.11
# -*- coding: utf-8 -*-
"""股神数据助手 v1 — akshare 结构化数据层。
用法:  <venv-python> stocksage_data.py <command> [args...]
统一输出一行 JSON: {"ok":..,"cmd":..,"code":..,"ts":"ISO","source":"akshare:<fn>","data":{...}}
所有数字均来自本次实时抓取并带时间戳; 失败返回 ok=false + error, 调用方据此判时效, 严禁用记忆补数。
命令:
  quote <code>            实时盘口(现价/涨跌/量比/换手/振幅/PE/PB/市值)
  kline <code> [p] [n]    K线+指标  p=day|week|60m|30m|15m|5m  n=根数(默认120) → MA/ATR14/RSI14/MACD/量价/支撑压力
  fund <code>             个股资金流(主力/超大/大/中/小单净额与占比)
  valuation <code>        PE/PB 历史分位(近若干年 percentile)
  lhb <code> [days]       龙虎榜(默认近30天)
  fin <code>              财务摘要(营收/净利/ROE/毛利率/负债/现金流 关键指标)
  index                   大盘指数快照(上证/深成/创业/沪深300)
"""
import sys, json, math, time
from datetime import datetime, timedelta

def _now(): return datetime.now().isoformat(timespec="seconds")

def _ok(cmd, source, data, code=None):
    print(json.dumps({"ok": True, "cmd": cmd, "code": code, "ts": _now(), "source": source, "data": data}, ensure_ascii=False, default=str))

def _err(cmd, e, code=None):
    print(json.dumps({"ok": False, "cmd": cmd, "code": code, "ts": _now(), "error": str(e)[:300]}, ensure_ascii=False))

def _market(code):
    c = str(code).zfill(6)
    return "sh" if c[0] in "569" or c.startswith("68") else ("bj" if c[0] in "48" else "sz")

def _num(x):
    try:
        f = float(x)
        return None if math.isnan(f) or math.isinf(f) else round(f, 4)
    except Exception:
        return None

def _tencent_quote(code):
    """腾讯盘口兜底源: 东财 push2 限流时自动切。字段下标已实测(现价3/昨收4/涨跌%32/高33低34/额37换手38/PE39振幅43市净46量比49/时间30)。"""
    import urllib.request
    c = str(code).zfill(6)
    m = _market(c)
    url = f"https://qt.gtimg.cn/q={m}{c}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://gu.qq.com/"})
    raw = urllib.request.urlopen(req, timeout=10).read().decode("gbk", errors="replace")
    f = raw.split('="', 1)[1].rsplit('"', 1)[0].split("~")
    def g(i):
        try: return _num(f[i])
        except Exception: return None
    ts = f[30] if len(f) > 30 else ""
    qts = (f"{ts[0:4]}-{ts[4:6]}-{ts[6:8]} {ts[8:10]}:{ts[10:12]}:{ts[12:14]}") if len(ts) >= 14 else ts
    return {
        "name": f[1] if len(f) > 1 else None,
        "price": g(3), "prev_close": g(4), "open": g(5), "high": g(33), "low": g(34),
        "chg_pct": g(32), "vol_hand": g(6), "amount_wan": g(37),
        "turnover": g(38), "volume_ratio": g(49), "amplitude": g(43),
        "pe": g(39), "pb": g(46),
        "circ_cap_yi": g(44), "total_cap_yi": g(45),
        "buy_sell_ratio": None, "quote_ts": qts,
    }

def cmd_quote(code):
    c = str(code).zfill(6)
    # 主源: 东财(含五档/委比); push2 易限流 -> 失败自动切腾讯兜底
    try:
        import akshare as ak
        df = ak.stock_bid_ask_em(symbol=c)
        d = dict(zip(df["item"], df["value"]))
        out = {
            "price": _num(d.get("最新")), "prev_close": _num(d.get("昨收")),
            "open": _num(d.get("今开")), "high": _num(d.get("最高")), "low": _num(d.get("最低")),
            "chg_pct": _num(d.get("涨幅")), "vol_hand": _num(d.get("总手")), "amount_wan": _num(d.get("金额")),
            "turnover": _num(d.get("换手")), "volume_ratio": _num(d.get("量比")), "amplitude": _num(d.get("振幅")),
            "pe": _num(d.get("市盈")), "pb": _num(d.get("市净")),
            "buy_sell_ratio": _num(d.get("委比")),
        }
        _ok("quote", "akshare:stock_bid_ask_em", out, c)
        return
    except Exception as em_err:
        pass
    try:
        out = _tencent_quote(c)
        if out.get("price") is None:
            raise ValueError("腾讯兜底无有效盘口(代码无效或长期停牌)")
        out["fallback_from"] = "eastmoney:stock_bid_ask_em(throttled/failed)"
        _ok("quote", "tencent:qt.gtimg.cn", out, c)
    except Exception as e2:
        _err("quote", f"东财失败且腾讯兜底失败: {str(e2)[:120]}", c)

def cmd_kline(code, period="day", count=120):
    import akshare as ak, pandas as pd
    c = str(code).zfill(6)
    count = int(count)
    pmap = {"day": "daily", "week": "weekly"}
    if period in ("day", "week"):
        df = ak.stock_zh_a_hist_em(symbol=c, period=pmap[period], start_date=(datetime.now()-timedelta(days=20000)).strftime("%Y%m%d"), end_date=datetime.now().strftime("%Y%m%d"), adjust="qfq")
        df = df.rename(columns={"日期":"date","开盘":"open","收盘":"close","最高":"high","最低":"low","成交量":"vol","成交额":"amount","换手率":"turnover"})
    else:
        per = {"60m":"60","30m":"30","15m":"15","5m":"5"}[period]
        df = ak.stock_zh_a_hist_min_em(symbol=c, period=per, adjust="")
        df = df.rename(columns={"时间":"date","开盘":"open","收盘":"close","最高":"high","最低":"low","成交量":"vol","成交额":"amount"})
    df = df.tail(count).reset_index(drop=True)
    for col in ("open","high","low","close","vol"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    close, high, low = df["close"], df["high"], df["low"]
    # MA
    ma = {f"MA{n}": _num(close.rolling(n).mean().iloc[-1]) for n in (5,10,20,30,60)}
    # ATR14
    tr = pd.concat([high-low, (high-close.shift()).abs(), (low-close.shift()).abs()], axis=1).max(axis=1)
    atr = _num(tr.rolling(14).mean().iloc[-1])
    # RSI14
    delta = close.diff(); gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean(); loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rsi = _num(100 - 100/(1 + (gain/(loss.replace(0, float("nan")))).iloc[-1]))
    # MACD 12/26/9
    ema12 = close.ewm(span=12, adjust=False).mean(); ema26 = close.ewm(span=26, adjust=False).mean()
    dif = ema12-ema26; dea = dif.ewm(span=9, adjust=False).mean(); macd = 2*(dif-dea)
    # 支撑压力近似: 近60根高低点 & 现价上下最近整数位
    win = df.tail(60)
    sup = _num(win["low"].min()); res = _num(win["high"].max())
    last = _num(close.iloc[-1])
    out = {
        "period": period, "bars": int(len(df)), "last_bar": str(df["date"].iloc[-1]),
        "price": last,
        "ma": ma,
        "indicators": {"ATR14": atr, "ATR_pct": _num(atr/last*100 if (atr and last) else None), "RSI14": rsi,
                        "MACD_DIF": _num(dif.iloc[-1]), "MACD_DEA": _num(dea.iloc[-1]), "MACD": _num(macd.iloc[-1]),
                        "macd_state": "金叉" if dif.iloc[-1]>dea.iloc[-1] else "死叉"},
        "support_60": sup, "resist_60": res,
        "vol_last": _num(df["vol"].iloc[-1]), "vol_ma5": _num(df["vol"].rolling(5).mean().iloc[-1]),
        "vol_price_note": ("放量" if _num(df["vol"].iloc[-1]) and _num(df["vol"].rolling(5).mean().iloc[-1]) and df["vol"].iloc[-1] > df["vol"].rolling(5).mean().iloc[-1] else "缩量"),
        "trend": ("多头排列" if all([ma.get("MA5"), ma.get("MA10"), ma.get("MA20")]) and ma["MA5"]>ma["MA10"]>ma["MA20"]
                  else ("空头排列" if all([ma.get("MA5"), ma.get("MA10"), ma.get("MA20")]) and ma["MA5"]<ma["MA10"]<ma["MA20"] else "震荡")),
        "recent": [{"date": str(r["date"]), "close": _num(r["close"]), "vol": _num(r["vol"])} for _, r in df.tail(10).iterrows()],
    }
    _ok("kline", f"akshare:stock_zh_a_hist_em[{period}]", out, c)

def cmd_fund(code):
    import akshare as ak
    c = str(code).zfill(6)
    df = ak.stock_fund_flow_individual_hist_em(symbol=c, market=_market(c))
    r = df.iloc[-1]
    _ok("fund", "akshare:stock_fund_flow_individual_hist_em", {
        "date": str(r.get("日期")),
        "close": _num(r.get("收盘价")), "chg_pct": _num(r.get("涨跌幅")),
        "main_net_wan": _num(r.get("主力净流入-净额")), "main_net_pct": _num(r.get("主力净流入-净占比")),
        "super_net_wan": _num(r.get("超大单净流入-净额")), "big_net_wan": _num(r.get("大单净流入-净额")),
        "mid_net_wan": _num(r.get("中单净流入-净额")), "small_net_wan": _num(r.get("小单净流入-净额")),
    }, c)

def cmd_valuation(code, period="近五年"):
    import akshare as ak
    c = str(code).zfill(6)
    def pct(ind):
        d = ak.stock_zh_valuation_baidu(symbol=c, indicator=ind, period=period)
        d = d.dropna(subset=["value"])
        if len(d) == 0:
            return (None, None, None, None)
        v = d["value"].astype(float)
        return (_num(v.iloc[-1]), _num((v < v.iloc[-1]).mean()*100), str(d["date"].iloc[-1]), round(len(v)/244, 1))
    pe = pct("市盈率(TTM)"); pb = pct("市净率")
    out = {
        "period": period,
        "pe_ttm": pe[0], "pe_percentile": pe[1],
        "pb": pb[0], "pb_percentile": pb[1],
        "date": pe[2] or pb[2], "hist_years": pe[3] or pb[3],
        "note": "percentile=历史百分位(0最低估,100最高估)；负PE=当前亏损",
    }
    _ok("valuation", "akshare:stock_zh_valuation_baidu", out, c)

def cmd_lhb(code, days=30):
    import akshare as ak
    c = str(code).zfill(6); days = int(days)
    end = datetime.now(); start = end - timedelta(days=days)
    df = ak.stock_lhb_detail_em(start_date=start.strftime("%Y%m%d"), end_date=end.strftime("%Y%m%d"))
    hit = df[df["代码"].astype(str).str.zfill(6) == c]
    rows = [{"date": str(r["上榜日"]), "reason": str(r.get("解读")), "chg": _num(r.get("涨跌幅")),
             "buy_wan": _num(r.get("龙虎榜净买额"))} for _, r in hit.iterrows()]
    _ok("lhb", "akshare:stock_lhb_detail_em", {"window_days": days, "count": len(rows), "records": rows}, c)

def cmd_fin(code):
    import akshare as ak
    c = str(code).zfill(6)
    df = ak.stock_financial_abstract(symbol=c)
    # df: 选项/指标 列 + 报告期列; 取关键指标
    key_metrics = ["归母净利润","营业总收入","净资产收益率(ROE)" ,"销售毛利率","资产负债率","经营现金流量净额","扣非净利润"]
    try:
        df = df.set_index("指标")
    except Exception:
        pass
    cols = [x for x in df.columns if str(x)[:4].isdigit()]
    cols = sorted(cols)[-4:]
    out = {}
    for m in key_metrics:
        if m in df.index:
            out[m] = {c: _num(df.loc[m, c]) for c in cols}
    _ok("fin", "akshare:stock_financial_abstract", {"periods": cols, "metrics": out}, c)

def cmd_index():
    import akshare as ak
    df = ak.index_zh_spot_em(symbol="沪深重要指数")
    want = {"上证指数", "深证成指", "创业板指", "沪深300"}
    rows = [{"name": str(r.get("名称")), "code": str(r.get("代码")), "price": _num(r.get("最新价")),
             "chg_pct": _num(r.get("涨跌幅")), "amount": _num(r.get("成交额"))}
            for _, r in df.iterrows() if str(r.get("名称")) in want]
    _ok("index", "akshare:index_zh_spot_em", {"boards": rows})

def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    cmd = sys.argv[1]; a = sys.argv[2:]
    try:
        if cmd == "quote": cmd_quote(a[0])
        elif cmd == "kline": cmd_kline(a[0], a[1] if len(a)>1 else "day", a[2] if len(a)>2 else 120)
        elif cmd == "fund": cmd_fund(a[0])
        elif cmd == "valuation": cmd_valuation(a[0])
        elif cmd == "lhb": cmd_lhb(a[0], a[1] if len(a)>1 else 30)
        elif cmd == "fin": cmd_fin(a[0])
        elif cmd == "index": cmd_index()
        else: _err(cmd, f"unknown command: {cmd}")
    except Exception as e:
        _err(cmd, e, a[0] if a else None)

if __name__ == "__main__":
    main()
