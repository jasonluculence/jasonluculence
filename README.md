# Jason Lu

I work on AI evaluation, security tooling and distributed systems. I'm interested in the failures that a single success rate can hide.

## Engineering notes

- **Agent evaluation** · Which tasks got worse when the overall score went up? I compare traces by task ID and check tool permissions separately from final answers.
- **Job scheduling** · What happens when a slow worker returns after its job has been reassigned? I use a new lease token on every attempt and test late completions against a controlled clock.
- **Incident investigation** · Can an analyst replay the same event batch without corrupting the timeline? I normalize timestamps and reject conflicting event IDs.
- **Inference measurement** · How much of a streamed response is actually model output? I separate first visible content from protocol metadata and use reported token counts.

I like small, reproducible experiments with explicit failure cases.
