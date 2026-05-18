# Claude Code Token Widget

A lightweight CLI tool that shows your Claude Code token usage against your plan's 5-hour rolling window limit.

## What it does

Reads Claude Code's local session logs (`~/.claude/projects/**/*.jsonl`) and reports how many tokens you've consumed in the last 5 hours, with a progress bar and status indicator.

```
  Claude Code Tokens  |  PRO plan  |  5h rolling window
  [████████████░░░░░░░░░░░░░░░░░░]  41.2%  OK

  Used:          18,132
  Remaining:     25,868
  Limit:         44,000

  Breakdown:
    Input:            1,200
    Output:          16,932
    Cache creation:  98,441

  Note: limit is approximate — Anthropic's window is fuzzy by design.
```

## Plans supported

| Plan  | Token limit / 5h window |
|-------|------------------------|
| Pro   | ~44,000                |
| Max5  | ~88,000                |
| Max20 | ~220,000               |

## Usage

```bash
python token_widget.py
```

On first run it will ask which plan you're on and save the answer to `~/.claude/token_widget_config.json`. Every subsequent run skips the prompt.

## Notes

- **Cache creation tokens are excluded from the used total.** They are shown in the breakdown for transparency but are not counted toward the limit, as they represent caching overhead rather than actual content consumed.
- The token limits are community estimates — Anthropic does not publish exact figures. Treat the percentage as a directional indicator, not a hard cutoff.
- Requires Python 3.7+ (uses `datetime.fromisoformat` and `sys.stdout.reconfigure`).
