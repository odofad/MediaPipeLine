# Orchestrator Mind

A single continuous interface (terminal or very light chat that can accept media) backed by one orchestrator LLM. The orchestrator routes work to specialised models running on different machines, but the user always interacts with one mind.

## Interface

- Simple terminal / chat. No heavy web GUI.
- Accepts text and media (paths or inline) when needed.
- One continuous conversation. No separate chat windows per specialist.
- Feels like talking to a single person.

## Architecture

```
User
  ↓
Orchestrator LLM (always resident, good at routing + context)
  ├─→ Coding specialist
  ├─→ Vision / media specialist
  ├─→ General reasoning
  ├─→ Tool runner (bash, ZFS, files, etc.)
  └─→ Other nodes on other servers
```

Load is spread across machines; the user only sees one mind.

## Memory

Always active. Hierarchical, with natural forgetting so the system develops a personality.

### Layers

| Layer              | Storage          | Purpose                              |
|--------------------|------------------|--------------------------------------|
| Active context     | RAM / small SSD  | Current working set + recent turns   |
| Short-term         | Fast SSD         | Full detail of recent days/weeks     |
| Long-term          | ZFS              | Distilled summaries, durable facts   |

### Fade / Forget (research-aligned)

Differential decay by layer, inspired by FadeMem and Generative Agents-style scoring.

- **Short-term**: fast exponential (or super-linear) decay. Base half-life on the order of hours to a few days.
- **Long-term**: much slower, sub-linear decay so personality-level facts persist.
- Each memory carries a strength / importance score.
- Access (retrieval or use) resets or boosts the recency clock and increments strength (spaced-repetition style).
- Background job periodically:
  - Promotes high-strength items from short-term → long-term (with optional summarisation).
  - Summarises and demotes mid-tier items.
  - Drops anything that has fallen below a low-strength / expired threshold.
- Optional: orchestrator can also explicitly store, update, or forget via tools (MemGPT / AgeMem style) so the mind itself participates in memory management.

The original 20 s half-on-access rule remains a possible simple discrete mechanic for very hot active context, but the primary system uses the differential half-life + strength model above.

Result: noise fades quickly, reinforced and important memories survive and consolidate, personality emerges from what persists on ZFS.

### Retrieval on every turn

1. Load active context.
2. Retrieve relevant short-term + long-term memories (scoring by recency + strength + relevance; access updates their clocks/strength).
3. Inject the most relevant into the orchestrator prompt.
4. After reply, append the new turn and any extracted facts to short-term (new items start with base half-life and low strength).
5. Periodic fade/consolidation job runs independently.

Plain files (or a simple local database) on SSD for short-term, summaries on ZFS for long-term. Transparent and easy to inspect or edit by hand.

## Starting point

- Thin router in front of Ollama endpoints.
- Memory as a folder tree + small Python/Go layer for continuous conversation, retrieval, scoring, and nightly prune/consolidation.
- Specialists called by the orchestrator; results returned into the same thread.

## References

- FadeMem (arXiv 2601.18642) — differential decay across dual-layer memory.
- MemGPT / Letta — OS-style hierarchical paging.
- Generative Agents (Park et al., 2023) — recency + importance scoring with access reset.
- AgeMem, A-Mem, H-MEM — agent-controlled and hierarchical memory systems.
