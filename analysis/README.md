# What happens when more observations reach review?

WAINET keeps model analysis and human review separate. This exercise asks how much review work might accumulate during a week of higher intake.

## What the numbers show

Across 30 simulated days, 133 arrivals include 112 analyzed cases that enter the review queue. Both scenarios use the identical ordered workload.

| Daily review limit | Reviews completed | Highest day-end backlog | Backlog on day 30 |
| ---: | ---: | ---: | ---: |
| 2 | 59 | 54 | 53 |
| 4 | 106 | 26 | 6 |

![Synthetic queue over 30 days for two review capacities](results/review-capacity.png)

With four reviews a day, the queue grows during the surge and falls to six by day 30. With two reviews a day, the queue peaks at 54 and ends at 53. These figures illustrate sensitivity to a staffing assumption. Actual arrival rates, processing times and reviewer availability would need to be measured for planning.

## How the scenario works

- The source is the [240-record synthetic presentation fixture](../docs/downloads/observations.csv). The generator samples with replacement using seed 42 and retains each template ID for tracing.
- The repeating seven-day arrival pattern is 3, 4, 5, 4, 3, 1, 1. Days 12 through 18 inclusive add six arrivals per day.
- Each generated case gets a new ID. Only templates marked `analyzed` create a review task. Pending, failed and duplicate cases keep their status for the duration. Template review decisions and official water measurements are excluded.
- The review queue starts empty. Arrivals enter before daily reviews. Each scenario completes up to its limit, including on weekends. At day end, open cases carry forward and unused review capacity expires.

## Reproduce the result

From the repository root, run `python analysis/review_capacity.py`. This uses Python's standard library and writes [one row per arrival](results/synthetic_intake.csv) and [one row per day and capacity](results/daily_queue.csv). The synthetic workload is a separate experiment from the public presentation.

To try a different draw without overwriting the reference CSVs, run `python analysis/review_capacity.py --seed 7 --out analysis/results-local`. To redraw the figure, install Matplotlib 3.6 or later and add `--plot` to either command.
