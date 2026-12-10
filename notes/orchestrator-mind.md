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

### Fade / Forget

- Every retrieval or reference updates a memory’s last-used timestamp and increases its strength.
- Background job (cron / systemd timer):
  - Demotes unused short-term items → summarised into long-term.
  - Deletes or cold-stores items that fall below a strength threshold and have not been touched for a long time.
- Stronger / repeatedly useful memories survive longer.
- Result: noise fades, important things stick, personality emerges.

### Retrieval on every turn

1. Load active context.
2. Retrieve relevant short-term + long-term memories.
3. Inject the most relevant into the orchestrator prompt.
4. After reply, append the new turn and any extracted facts to short-term.
5. Periodic fade job runs independently.

Plain files (or a simple local database) on SSD for short-term, summaries on ZFS for long-term. Transparent and easy to inspect or edit by hand.

## Starting point

- Thin router in front of Ollama endpoints.
- Memory as a folder tree + small Python/Go layer for continuous conversation, retrieval, and nightly prune.
- Specialists called by the orchestrator; results returned into the same thread.
