# Jason Lu

I build tools for investigating AI behavior, service reliability and hardware performance. I’m interested in what an aggregate score can hide.

## Selected projects

### [Trace](https://github.com/jasonluculence/agent-eval) · React, FastAPI, PostgreSQL

Compare tool calls across agent versions and review individual regressions. In a [120-case routing study](https://github.com/jasonluculence/agent-eval/blob/main/results/routing.json), adding tool descriptions fixed eight cases and broke five. The model still heavily favored the first option.

### [Inference Bench](https://github.com/jasonluculence/inference-bench) · Python, TypeScript

Measure streaming latency and throughput against a local model. On one four-vCPU runner, two concurrent requests beat four on throughput in [all three trials](https://github.com/jasonluculence/inference-bench/tree/main/results).

## More tools

- [Relay](https://github.com/jasonluculence/incident-workspace) tracks incident evidence across separate cases, catches conflicting reviews and exports handoffs.
- [Leaseboard](https://github.com/jasonluculence/distributed-scheduler) schedules jobs with expiring leases, replaces failed workers and checks latency budgets.
- [Thermal Watch](https://github.com/jasonluculence/jacksonlgamedev) uses Rust and React to monitor Linux sensors, compare CPU clock windows and simulate a fan curve without writing to hardware.
