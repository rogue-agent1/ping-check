#!/usr/bin/env python3
"""ping_check - Host availability and latency check."""
import sys, argparse, json, subprocess, re, time, statistics

def ping(host, count=4, timeout=2):
    try:
        result = subprocess.run(["ping", "-c", str(count), "-W", str(timeout*1000), host], capture_output=True, text=True, timeout=count*timeout+5)
        times = re.findall(r"time[=<](\d+\.?\d*)", result.stdout)
        latencies = [float(t) for t in times]
        loss_m = re.search(r"(\d+\.?\d*)% packet loss", result.stdout)
        loss = float(loss_m.group(1)) if loss_m else 100
        return {"host": host, "alive": loss < 100, "packets_sent": count, "loss_pct": loss, "latencies_ms": latencies, "min_ms": round(min(latencies), 2) if latencies else None, "max_ms": round(max(latencies), 2) if latencies else None, "avg_ms": round(statistics.mean(latencies), 2) if latencies else None, "stddev_ms": round(statistics.stdev(latencies), 2) if len(latencies) > 1 else None}
    except subprocess.TimeoutExpired:
        return {"host": host, "alive": False, "error": "timeout"}
    except Exception as e:
        return {"host": host, "alive": False, "error": str(e)}

def main():
    p = argparse.ArgumentParser(description="Ping checker")
    p.add_argument("hosts", nargs="+")
    p.add_argument("-c", "--count", type=int, default=4)
    p.add_argument("--timeout", type=float, default=2)
    args = p.parse_args()
    results = [ping(h, args.count, args.timeout) for h in args.hosts]
    up = sum(1 for r in results if r.get("alive"))
    print(json.dumps({"total": len(results), "up": up, "down": len(results)-up, "results": results}, indent=2))

if __name__ == "__main__": main()
