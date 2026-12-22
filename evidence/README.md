# Portfolio verification and new measurements

This branch preserves the application commits as published. [Builds and live model runs](https://github.com/jasonluculence/jasonluculence/actions/runs/50958437782), [profile checks](https://github.com/jasonluculence/jasonluculence/actions/runs/50958437642) and [additional experiments](https://github.com/jasonluculence/jasonluculence/actions/runs/50958661413) ran on GitHub-hosted Linux machines. The runners can differ between jobs. All measurements are controlled tests. They cannot establish customer adoption, production capacity or behavior on other hardware.

## Reproduction

The five project suites and profile passed 81 test executions, covering 74 distinct tests. Trace repeats five API tests with PostgreSQL and the profile repeats two tests across Python versions. A push normally skips inference. This run loaded pinned SmolLM2-135M-Instruct weights separately and executed both published study scripts.

- [jobs.json](jobs.json) records the job IDs, counts from test logs and SHA-256 digests emitted on the runners.
- [sources.json](sources.json) records the six Git commits, file paths and Git blob IDs.
- Run `python3 evidence/verify.py` from this branch's root to check eight raw outputs and recompute the metrics using the Python standard library. The evidence workflow also checks out all six pinned sources to compare the Git trees and historical findings. The other two workflows rerun the experiments and upload new artifacts. Those runs do not overwrite this snapshot.

## Trace

The [fresh fixed-menu run](measured.json) matched every stored decision for 120 cases under two prompt variants. Accuracy was 20/120 with tool names and 23/120 with descriptions. Eight cases improved and five regressed. The task-level exact two-sided McNemar p-value was 0.581. Thirty phrasings each repeat four times with different reference IDs. Grouping by wording, three phrasings gained correct predictions, three lost them and 24 had no net change. Both prompts were wrong on 92 cases and both were right on 15. Treat the interval and test as descriptive. The model picked a letter among six options. It never executed tools.

### Does changing the order change the result?

The [order test](../experiments/rotate.py) cycled six menu positions for every request under both prompts, producing 1,440 model decisions. The tool descriptions move with their tools. The letters A through F stay fixed. Every tool appears in each position once per request.

| Prompt | Correct / 720 | First position / 720 | Same tool under all six orders / 120 |
|---|---:|---:|---:|
| Names only | 121 | 629 | 0 |
| Descriptions | 124 | 473 | 0 |

[Raw predictions by rotation](measured-rotation.json) show how often an unchanged request gets a different tool. Each request appears six times. These repeated observations cannot be counted as 720 independent requests. The design cannot separate a preference for the letter A from a preference for the first position.

## Inference Bench

[Trial 1](measured-1.json), [trial 2](measured-2.json) and [trial 3](measured-3.json) rotated concurrency levels on one Intel Xeon Platinum 8573C runner with four logical CPUs. Timings include loopback HTTP, tokenization and generation. Each trial made 12 measured requests per level plus separate warmups. The 108 measured requests used one short prompt and a cap of 16 tokens. Throughput divides reported completion tokens by elapsed group time. With only 12 requests per level, nearest-rank p95 is the maximum in each group.

| Concurrent requests | Original median tokens/s | New median tokens/s | New worst trial p95 completion |
|---|---:|---:|---:|
| 1 | 18.53 | 19.03 | 853 ms |
| 2 | 27.56 | 30.42 | 1,109 ms |
| 4 | 25.23 | 24.33 | 2,666 ms |

Two requests delivered the highest throughput in each of the three fresh trials. One was the only tested level below a 950 ms completion budget across all trials. The original runner used a different CPU. Do not attribute the rate difference to code changes.

## Relay

[Raw timings and review responses](measured-relay.json) · [Harness](../experiments/relay.py)

The test inserted 10,000 generated events with equal timestamps and a 40-asset distribution. A repeated batch added zero events. Each read path was warmed once, then timed 12 times in rotating order using FastAPI TestClient. Times include application processing and response construction. They exclude browser work and network transit.

| Request | Median time | Response body |
|---|---:|---:|
| All 10,000 events | 139.51 ms | 1,569,501 bytes |
| First 50 events plus counts | 7.83 ms | 7,955 bytes |
| Unchanged revision | 2.45 ms | 18 bytes |
| Filtered first page | 7.68 ms | 8,003 bytes |

These endpoints return different amounts of information. Eight writers submitted the same review revision concurrently. One succeeded and seven received HTTP 409. The next conditional read reflected the change.

## Leaseboard

[Raw trials](measured-lease.json) · [Harness](../experiments/lease.py)

Six batches of 150 small integer jobs completed with verified answers and one accepted completion each. The median was 616 jobs/s using one worker and 545 using four. These short runs included process startup and 20 ms polling, excluded enqueue time and shared one SQLite file per trial. The trial ranges overlap. Extra workers did not improve the median here.

A separate worker claimed a job and exited before acknowledgment. A replacement completed the job on its second attempt after 30.19 seconds from the start of the first process, consistent with a 30-second lease. This does not test arbitrary external side effects.

## Thermal Watch

[Recorded readings](measured-thermal.json) · [Harness](../experiments/thermal.py)

Median CPU use moved from 0.25% idle to 50.25% while two processes ran for 22 seconds on four logical CPUs. There were six usable samples in each window after excluding the transition. The virtual machine exposed clock and CPU readings. Temperature, GPU and fan measurements were unavailable. No hardware temperature or cooling claims follow from this run.
