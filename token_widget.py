import sys
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

CLAUDE_DIR = Path.home() / ".claude"
CONFIG_FILE = CLAUDE_DIR / "token_widget_config.json"
PROJECTS_DIR = CLAUDE_DIR / "projects"
WINDOW_HOURS = 5

PLAN_LIMITS = {
    "pro":  44_000,
    "max5": 88_000,
    "max20": 220_000,
}


def load_or_create_config():
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())

    print("First run — let's set up your plan.")
    print("Which Claude Code plan are you on?")
    print("  1. Pro    (~44,000 tokens / 5h)")
    print("  2. Max5   (~88,000 tokens / 5h)")
    print("  3. Max20  (~220,000 tokens / 5h)")

    choice = input("\nEnter 1, 2, or 3: ").strip()
    plan = {"1": "pro", "2": "max5", "3": "max20"}.get(choice, "pro")
    config = {"plan": plan, "limit": PLAN_LIMITS[plan]}

    CONFIG_FILE.write_text(json.dumps(config, indent=2))
    print(f"Saved. Using {plan.upper()} with {config['limit']:,} token limit.\n")
    return config


def get_tokens_in_window():
    window_start = datetime.now(timezone.utc) - timedelta(hours=WINDOW_HOURS)
    totals = {"input": 0, "output": 0, "cache_creation": 0}

    if not PROJECTS_DIR.exists():
        return totals

    for jsonl_file in PROJECTS_DIR.glob("**/*.jsonl"):
        with open(jsonl_file, encoding="utf-8") as f:
            for line in f:
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue

                if record.get("type") != "assistant":
                    continue

                timestamp = record.get("timestamp")
                if not timestamp:
                    continue

                record_time = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                if record_time < window_start:
                    continue

                usage = record.get("message", {}).get("usage", {})
                totals["input"]          += usage.get("input_tokens", 0)
                totals["output"]         += usage.get("output_tokens", 0)
                totals["cache_creation"] += usage.get("cache_creation_input_tokens", 0)

    return totals


def progress_bar(percentage, width=30):
    filled = int(width * percentage / 100)
    return "[" + "█" * filled + "░" * (width - filled) + "]"


def main():
    config = load_or_create_config()
    plan   = config["plan"]
    limit  = config["limit"]

    totals    = get_tokens_in_window()
    used      = totals["input"] + totals["output"]
    remaining = max(0, limit - used)
    percentage = min(100, (used / limit) * 100) if limit > 0 else 0

    status = "OK" if percentage < 60 else "MODERATE" if percentage < 85 else "HIGH"

    print()
    print(f"  Claude Code Tokens  |  {plan.upper()} plan  |  {WINDOW_HOURS}h rolling window")
    print(f"  {progress_bar(percentage)}  {percentage:.1f}%  {status}")
    print()
    print(f"  Used:      {used:>10,}")
    print(f"  Remaining: {remaining:>10,}")
    print(f"  Limit:     {limit:>10,}")
    print()
    print(f"  Breakdown:")
    print(f"    Input:          {totals['input']:>10,}")
    print(f"    Output:         {totals['output']:>10,}")
    print(f"    Cache creation: {totals['cache_creation']:>10,}")
    print()
    print("  Note: limit is approximate — Anthropic's window is fuzzy by design.")
    print()


if __name__ == "__main__":
    main()
