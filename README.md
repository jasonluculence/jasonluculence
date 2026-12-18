# Jason Lu

I work on AI evaluation, security tooling and distributed systems. I like building tools that let people inspect a failure, reproduce it and decide what to do next.

## Selected projects

### [Trace](https://github.com/jasonluculence/agent-eval) · Agent evaluation

A higher pass rate can hide a broken workflow. Trace compares two runs task by task, shows where tool calls diverge and saves review decisions separately from the score.

[Walk through the example](https://github.com/jasonluculence/agent-eval#trace) · React, TypeScript, FastAPI, PostgreSQL

### [Relay](https://github.com/jasonluculence/incident-workspace) · Incident review

Filter an event timeline, record decisions and export a handoff that preserves the selected evidence. Revision checks catch competing edits.

[View the timeline](https://github.com/jasonluculence/incident-workspace/blob/main/preview.png) · React, TypeScript, FastAPI, SQLite

## Systems experiments

- [Leaseboard](https://github.com/jasonluculence/distributed-scheduler) — Advance a simulated clock and see what happens when a worker finishes after its lease expires.
- [Inference Bench](https://github.com/jasonluculence/inference-bench) — Compare first-content latency and throughput from streaming responses, then inspect the raw samples.
