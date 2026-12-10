# Orchestrator Mind

A single continuous interface (terminal or very light chat that can accept media) backed by one orchestrator LLM. The orchestrator routes work to specialised models running on different machines, but the user always interacts with one mind.

## Interface

- Simple terminal / chat. No heavy web GUI.
- Accepts text and media (paths or inline) when needed.
- One continuous conversation. No separate chat windows per specialist.
- Feels like talking to a single person.

## Continuous consciousness

A single continuous consciousness.

- Same agent identity
- Same persistent memory (active + short-term + long-term)
- Same conversation thread
- Accessible from any terminal or access point

The mind lives on the server (Letta App Server or thin orchestrator + memory on SSD/ZFS). Every client is just another window into the same agent:

```
Terminal 1  ──┐
Terminal 2  ──┤──►  Letta / orchestrator server  ──►  same agent + same memory
Web / SSH   ──┘         (PolyStrata underneath)
```

Memory updates from one client are immediately visible to all others. As long as every connection targets the same agent identity, it remains one continuous consciousness no matter how many places it is opened from.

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

## Inner-voice nodes

Parallel processes that run alongside the main conversation and can inject thoughts. They share the same memory and conversation stream but have different system prompts and roles. From the outside the system still feels like one continuous consciousness; internally there are quiet background voices.

Possible inner nodes (any number can run):

- **Reflective** — steps back, summarises, notices patterns.
- **Critical** — questions assumptions, looks for flaws or missing pieces.
- **Associative** — draws connections to older memories or unrelated domains.
- **Quiet** — mostly silent; only surfaces when something feels important.

Behaviour:

- Continuously (or periodically) watches the main conversation and memory.
- Runs its own model with a role-specific prompt.
- May inject a short thought back into the orchestrator when it judges the contribution useful.
- Injection is rate-limited and tagged so the orchestrator can accept, ignore, or fold it in.
- Can live on lighter hardware; does not need to answer every turn.

```
Main conversation
        ↕
Orchestrator
        ↕
Inner-voice nodes (reflective, critical, associative, quiet …)
```

## Inference backend: PolyStrata

PolyStrata (fork of Strata) is the preferred local inference engine.

- Runs large mixture-of-experts models by keeping hot experts on GPU and computing cold experts from system RAM/CPU.
- Exposes an OpenAI-compatible API on `http://127.0.0.1:8080/v1` (and Anthropic-compatible endpoint).
- Good fit for the 16 GB 9070 XT + 96 GB RAM setup; has AMD support.
- Multiple specialist models can be served from one or more PolyStrata instances on different ports.
- The orchestrator (or any OpenAI-compatible client) simply points at the local PolyStrata URL instead of Ollama.

Memory and routing stay in the orchestrator layer; PolyStrata is only the inference engine.

## Orchestration / memory platform: Letta

Letta (formerly MemGPT) is the strongest existing open-source match for the “one continuous mind with hierarchical self-editing memory” requirement.

- Stateful agents with persistent, hierarchical memory that the agent can manage itself.
- Terminal UI + local App Server.
- Can use any OpenAI-compatible backend (including PolyStrata on `localhost:8080`).
- Apache-2.0.

Possible paths:
- Use Letta as the orchestrator core and point it at PolyStrata.
- Or keep a thin custom router and borrow Letta’s memory patterns.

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

- PolyStrata as the inference backend (OpenAI-compatible endpoint).
- Letta (or a thin router inspired by it) as the orchestration + memory layer.
- Memory as a folder tree + small Python/Go layer for continuous conversation, retrieval, scoring, and nightly prune/consolidation.
- Specialists called by the orchestrator; results returned into the same thread.
- Optional inner-voice nodes that watch and occasionally inject.

## References

- PolyStrata — https://github.com/simplexai-labs/PolyStrata
- Letta (MemGPT) — https://github.com/letta-ai/letta
- FadeMem (arXiv 2601.18642) — differential decay across dual-layer memory.
- Generative Agents (Park et al., 2023) — recency + importance scoring with access reset.
- AgeMem, A-Mem, H-MEM — agent-controlled and hierarchical memory systems.
