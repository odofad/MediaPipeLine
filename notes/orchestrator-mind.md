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

### Fade / Forget (time deamplification)

Each thought/memory has a remaining fade time.

- New thought starts with fade_time = 20 seconds.
- Every time the thought is accessed (retrieved, referenced, or used in a prompt):
  - remaining fade_time is halved.
- When remaining fade_time reaches 0 (or a small threshold):
  - The thought is demoted (short-term → summarised long-term) or deleted if it has no residual strength.
- Frequently accessed thoughts get their timers halved repeatedly, so they stay “active” longer in the sense that the system keeps re-evaluating them, while unused ones expire quickly.
- Combined with strength (incremented on access), this creates rapid fade for noise and longer survival for useful memories.

Background job (or per-access check) applies the decay. Stronger / repeatedly useful memories can be promoted before full expiry so important records persist on ZFS.

Result: noise disappears fast, reinforced thoughts stick around, personality emerges from what survives.

### Retrieval on every turn

1. Load active context.
2. Retrieve relevant short-term + long-term memories (and halve their fade timers on access).
3. Inject the most relevant into the orchestrator prompt.
4. After reply, append the new turn and any extracted facts to short-term (new items start at 20s).
5. Periodic fade job runs independently to clean expired items.

Plain files (or a simple local database) on SSD for short-term, summaries on ZFS for long-term. Transparent and easy to inspect or edit by hand.

## Starting point

- Thin router in front of Ollama endpoints.
- Memory as a folder tree + small Python/Go layer for continuous conversation, retrieval, and nightly prune.
- Specialists called by the orchestrator; results returned into the same thread.
