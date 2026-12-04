"""Seven-day desk-break plan for office workers.

One short routine per day, five minutes or less, no equipment. The plan
is written to ``$MAKEFUN_OUTPUT_DIR/entry.txt`` (default ``/output``).
Every move comes from the safe office-stretch whitelist: slow, gentle,
stop at a light pull, never bounce, never force.
"""

import os
import re
from pathlib import Path

PLAN = """Mon 10:30 — Neck & shoulders (4 min): ear-to-shoulder stretch, each side 30 sec; slow chin tucks x8; shoulder rolls x10.
Tue 15:00 — Eyes & breath (4 min): 20-20-20 — look 20 feet away for 20 sec, x3; blinks x10; box breathing 4-4-4-4 x4.
Wed 11:00 — Spine & posture (4 min): seated cat-cow, 6 breaths; seated spinal twist, each side 30 sec; overhead stretch 20 sec.
Thu 14:30 — Hips & legs (4 min): seated figure-four hip stretch, each side 30 sec; seated calf raises x15; ankle circles, each foot 20 sec.
Fri 10:30 — Full-body link (5 min): ear-to-shoulder stretch 20 sec each side; cross-shoulder stretch 20 sec each side; seated spinal twist 20 sec each side; box breathing x3.
Sat 11:00 — Eyes & wrists (4 min): 20-20-20 x3; wrist stretch, each hand 20 sec; forearm stretch, each hand 20 sec; blinks x10.
Sun 16:00 — Breath & gentle full body (5 min): box breathing x4; slow chin tucks x6; seated cat-cow, 5 breaths; overhead stretch 20 sec."""

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# Seconds charged per rep when a move is counted in reps, not seconds.
REP_COST = {"chin tuck": 4, "shoulder roll": 3, "blink": 1, "calf raise": 2}
BREATH_SECONDS = 5          # one slow breath
BOX_ROUND_SECONDS = 16     # 4 in + 4 hold + 4 out + 4 rest


def estimate_day_seconds(line: str) -> int:
    """Add up a day's stated seconds, doubling two-sided holds."""
    total = 0
    work = line
    # 20-20-20 sets: each set is 20 seconds of looking far away.
    eye = re.search(r"20-20-20[^\n;]*?x(\d+)", work)
    if eye:
        total += int(eye.group(1)) * 20
        work = work[:eye.start()] + work[eye.end():]
    for match in re.finditer(r"(\d+)\s*sec", work):
        seconds = int(match.group(1))
        around = work[max(0, match.start() - 14):match.end() + 12].lower()
        if "each side" in around or "each hand" in around or "each foot" in around:
            seconds *= 2
        total += seconds
    for match in re.finditer(r"(\d+)\s*breaths", work):
        total += int(match.group(1)) * BREATH_SECONDS
    for match in re.finditer(r"box breathing(?: 4-4-4-4)?\s*x(\d+)", work):
        total += int(match.group(1)) * BOX_ROUND_SECONDS
    lowered = work.lower()
    for move, cost in REP_COST.items():
        for match in re.finditer(re.escape(move) + r"[^\d]*x(\d+)", lowered):
            total += int(match.group(1)) * cost
    return total


def check_plan(text: str) -> None:
    """Fail loudly if the plan breaks any contest rule."""
    assert text.strip(), "plan must not be blank"
    assert 1 <= len(text) <= 1000, f"plan is {len(text)} chars, must be 1-1000"
    lines = [line for line in text.splitlines() if line.strip()]
    assert len(lines) == 7, f"expected 7 day lines, got {len(lines)}"
    for day in WEEKDAYS:
        assert any(line.startswith(day) for line in lines), f"missing day {day}"
    lowered = text.lower()
    assert "20-20-20" in text, "eye rest missing"
    assert "blink" in lowered, "eye rest missing"
    assert "posture" in lowered, "posture work missing"
    assert "chin tuck" in lowered, "posture work missing"
    assert "box breathing" in lowered, "breathing reset missing"
    assert "stretch" in lowered, "stretching missing"
    for line in lines:
        minutes = re.search(r"\((\d+) min\)", line)
        assert minutes, f"no minute label on line: {line[:20]}"
        assert int(minutes.group(1)) <= 5, f"day over 5 minutes: {line[:20]}"
        seconds = estimate_day_seconds(line)
        assert seconds <= 300, f"day adds to {seconds}s (>300s): {line[:20]}"


def main() -> None:
    check_plan(PLAN)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_text(PLAN, encoding="utf-8")
    print(f"wrote {target} ({len(PLAN)} chars)")


if __name__ == "__main__":
    main()
