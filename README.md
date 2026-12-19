# Jason Lu

I work on AI evaluation, security tooling and distributed systems. I like building tools that let people inspect a failure, reproduce it and decide what to do next.

## Selected projects

### [Trace](https://github.com/jasonluculence/agent-eval) · Agent evaluation

A higher pass rate can hide a broken workflow. Trace compares two runs task by task, shows where tool calls diverge and saves review decisions separately from the score.

[Run a live comparison](https://github.com/jasonluculence/agent-eval#capture-a-live-run) · React, TypeScript, FastAPI, PostgreSQL

### [Relay](https://github.com/jasonluculence/incident-workspace) · Incident review

Record events or connect a collector. Review incoming events, save decisions and export a handoff with the selected evidence. Revision checks catch competing edits.

[View the timeline](https://github.com/jasonluculence/incident-workspace/blob/main/preview.png) · React, TypeScript, FastAPI, SQLite

## Systems tools

- [Leaseboard](https://github.com/jasonluculence/distributed-scheduler) — Submit jobs to a persistent SQLite queue, monitor independent workers and inspect results and retries.
- [Inference Bench](https://github.com/jasonluculence/inference-bench) — Benchmark a local streaming model at different concurrency levels, save runs and compare latency and throughput.
