# Notes

## Parked threads

### Why the page tasks never rendered (A3, moved from plan.md in D1)

- **Seen so far:** in 16 of 16 page runs the first shell command (`which chromium google-chrome ...`)
  was refused by our COMMON hook ("Starting a browser ... is disabled"), and no run called the
  browser subagent (why_a3_pages.tsv). Likely the refusal wording read as "no browser at all".
- **Next experiment:** E1d, the four pages with a neutral refusal text (plan quota only).
- **Why parked:** owner reframe 2026-12-29: pages are one sentence in the method note, no rerun.
- **Own post?** no; possibly a note on refusal wording as prompt.

### Thinking effort xhigh (C2)

- **Seen so far:** `--effort xhigh` sends `thinkingLevel: XHIGH` (probe effort_xhigh); `max` is refused.
- **Next experiment:** F2 full arm at xhigh, one repeat.
- **Why parked:** the brief fixes level high; only worth it if E2/E3 failures look thinking-limited.
- **Own post?** no.

### image-generator subagent (Nano Banana)

- **Seen so far:** listed among agy's built-in subagents in the system prompt; not called in any probe.
- **Next experiment:** a task that needs a generated asset (a game sprite), checked automatically.
- **Why parked:** generation, not perception; off the promise.
- **Own post?** possibly, as part of a showcase.
- E7 xhigh (C2): parked by scope review E1 (2026-12-28); effort is a model setting, one paragraph.
