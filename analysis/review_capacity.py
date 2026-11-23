"""Compare two review capacities against the same synthetic intake schedule."""
import argparse
from collections import Counter
import csv
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "downloads" / "observations.csv"
RESULTS = Path(__file__).resolve().parent / "results"
WEEKLY_INTAKE = (3, 4, 5, 4, 3, 1, 1)
CAPACITIES = (2, 4)


def load_templates(source):
    with source.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows or any(row["synthetic"] != "1" for row in rows):
        raise ValueError("Expected an explicitly synthetic WAINET fixture.")
    if any(row["analysis_status"] not in {"analyzed", "pending", "failed", "duplicate"} for row in rows):
        raise ValueError("Unexpected analysis status in the input snapshot.")
    return sorted(rows, key=lambda row: row["id"])


def arrivals(templates, seed):
    """Hash IDs into a stable sorted pool; sample with replacement."""
    for day in range(1, 31):
        count = WEEKLY_INTAKE[(day - 1) % 7] + (6 if 12 <= day <= 18 else 0)
        for slot in range(1, count + 1):
            case = f"D{day:02}-S{slot:02}"
            draw = hashlib.sha256(f"{seed}:{case}".encode("ascii")).digest()
            template = templates[int.from_bytes(draw, "big") % len(templates)]
            yield {"case_id": case, "synthetic": 1, "day": day, "template_id": template["id"],
                   "analysis_status": template["analysis_status"]}


def review_queues(cases, days=30, capacities=CAPACITIES):
    """Complete up to capacity after same-day arrivals. No overnight capacity carry."""
    arrivals_by_day = Counter()
    ready = Counter()
    for case in cases:
        day = case["day"]
        arrivals_by_day[day] += 1
        if case["analysis_status"] == "analyzed":
            ready[day] += 1
    for capacity in capacities:
        backlog = 0
        for day in range(1, days + 1):
            completed = min(capacity, backlog + ready[day])
            backlog += ready[day] - completed
            yield {"day": day, "reviews_per_day": capacity, "arrivals": arrivals_by_day[day],
                   "entering_review": ready[day], "completed": completed, "end_backlog": backlog}


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def plot_queues(queues, cases, output):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    colours = ["#a8502c", "#146b72"]
    fig, ax = plt.subplots(figsize=(10, 5.8), layout="constrained")
    ax.axvspan(11.5, 18.5, color="#efede9", label="Six extra arrivals/day")
    for capacity, colour in zip(CAPACITIES, colours):
        series = [row for row in queues if row["reviews_per_day"] == capacity]
        ax.plot([0] + [r["day"] for r in series], [0] + [r["end_backlog"] for r in series],
                color=colour, linewidth=3, label=f"Capacity: {capacity} reviews/day")
        ending = series[-1]["end_backlog"]
        ax.text(30.5, ending, str(ending), color=colour, va="center", size=14, weight="bold")
    ax.set(xlim=(0, 32), ylim=(0, None), xlabel="Day in simulation", ylabel="Records awaiting review at day end")
    ax.set_xticks(range(0, 31, 5))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=6))
    ax.grid(axis="y", color="#d6dedf", lw=0.7)
    ax.set_axisbelow(True)
    ax.spines[["right", "top"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left")
    fig.suptitle("How review capacity affects the queue", x=0.01, ha="left", fontsize=21, weight="bold")
    ready = sum(case["analysis_status"] == "analyzed" for case in cases)
    ax.set_title(f"Synthetic scenario  |  {len(cases)} arrivals across 30 days  |  {ready} enter review",
                 loc="left", fontsize=11, pad=13, color="#455867")
    fig.savefig(output, dpi=160, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--plot", action="store_true", help="Also render the chart (requires Matplotlib).")
    args = parser.parse_args()
    cases = list(arrivals(load_templates(SOURCE), args.seed))
    queues = list(review_queues(cases))
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "synthetic_intake.csv", cases)
    write_csv(args.out / "daily_queue.csv", queues)
    if args.plot:
        plot_queues(queues, cases, args.out / "review-capacity.png")
    print(f"{len(cases)} synthetic arrivals; {sum(c['analysis_status'] == 'analyzed' for c in cases)} enter review.")
    for cap in CAPACITIES:
        rows = [r for r in queues if r["reviews_per_day"] == cap]
        print(f"{cap} reviews/day: peak {max(r['end_backlog'] for r in rows)}; ending {rows[-1]['end_backlog']}")


if __name__ == "__main__":
    main()
