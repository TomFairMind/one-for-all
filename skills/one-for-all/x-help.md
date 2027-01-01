# Find a useful match on X

Use spare subscription capacity to help with one specific problem. Success means someone can do the task. Skip the link when a short answer is enough.

## Before looking

- Use the existing [capacity check](quota.md). Standalone requires the owner's opt-in and a current `draft_one`. Under AwakeMesh, require the coordinator's current assignment for this work. Stop on a hold, unknown cost, a competing job or expired approval. A high weekly percentage alone is insufficient.
- Keep one owner, the original time limit and the [discovery limits](discovery.md) across all sources combined. Two searches, three distinct original threads including follow-ups, one private draft at most. No additional schedule. Check one supplied thread only when a URL is the whole assignment.
- Use permitted public search or an approved read-only connection. Verify the [X rules](https://help.x.com/en/rules-and-policies/x-automation) before use. No scraping, scripted site interactions, paid calls, unsolicited automated replies, mentions, DMs or follow-up nudges. A public question, hashtag or like is not consent to automation. This flow cannot post.
- Use existing private task history. Keep only original and verified answer IDs, publication time of the answer (`answer_at`), public resource and version, most recent attempt time including failed reads (`last_check`), last confirmed feedback ID and outcome. Keep the last confirmed ID unchanged if a read fails. A capacity hold is not a read attempt. Do not store requester profiles, quoted text or private material. Never publish real cases or IDs in this skill.

## Follow up first

After an answer is actually shared, verify its permalink and parent once. Use the due times below for later reads. Confirm the public reply belongs to the original post. If sharing is uncertain, reconcile only. A draft is not a sent answer.

Check for a new direct response from the original requester. Read the conversation to distinguish another person's comment, a duplicate and a genuinely new issue. A reply is a different post ID. Include both known links in `seen` for [unique_threads.py](scripts/unique_threads.py) and check the parent of unfamiliar IDs before treating them as new requests. Do not treat an edited reply as a second outreach opportunity.

| Observation | Next action |
| --- | --- |
| Unreadable, incomplete or ambiguous | Keep the last confirmed position. Report unknown, never invent success or resend. |
| Silence, impressions, likes or a thank-you | No evidence of adoption. Stay quiet. |
| They tried it | Record tried. Only a clear statement about the result supports confirmed useful. |
| A missing step or failure | Reproduce on invented data. Compare the current public version with a minimal change using the same input, a counterexample and an unchanged case. Send a de-identified finding to the owning project. |
| Solved, withdrawn, opt-out or deleted | End active follow-up. Respect removal. Never contact again from this run. |

Check at the next available opportunity around 24 hours, 72 hours and seven days after a verified answer. After that, use a weekly read-only review of open threads, oldest due first. Skip missed intervals. Never chase a response. A verified new issue can take priority. Credit the same feedback once. If feedback needs work, use this round for it. Apply only tested improvements through the project's normal review and release process.

### Check one due time offline

After verifying a real answer, pass its publication timestamp, optional last check and previous outcome to `python3 -IB scripts/feedback.py` on stdin. Use timestamps with a time zone. No handles, URLs or message text are needed. Example input uses fictional dates.

```json
{"answer_at":"2030-05-03T09:00:00Z","last_check":"2030-05-04T10:00:00Z","outcome":"tried"}
```

Only `review` means due for a permitted read, subject to current capacity. Other actions are `wait`, `closed` and `hold`. Outcomes are `quiet`, `thanks`, `tried`, `useful`, `problem`, `unknown`, `solved`, `withdrawn`, `opt_out` or `removed`. Use `unknown` for a blocked view and keep the previous evidence position separate from the attempt time. Confirmed useful can be partial. Close a solved request. The helper never reads a website, infers intent, stores data or authorizes a reply.

## Find the next question

Use one recent first-person question with a clear obstacle. Search for the problem in the person's language. For instance, try `site:x.com "how do I" "switch between" "Claude" "Codex"` or `site:x.com "怎么" "剩余额度" "重置"`. Rotate the topic on the next eligible run. Inspect the original, new replies and any real solution already offered. Skip reposts of the same question, recycled engagement prompts, ads, solved requests, no-AI requests and personal or high-risk cases. Search snippets alone never qualify.

## Recommend only a tested fit

State what the person wants, which device or tool they have and which step is blocked. Start with the easiest working step. Confirm the exact public file, license, requirements and current behavior. Use one safe example and one failure case. A mismatch means no recommendation. For example, if automatic sync across consumer chats is essential, skip a manual file handoff.

| Need | A possible starting point | What to verify |
| --- | --- | --- |
| Switch assistants without retelling a project | [Shared Handoff](https://github.com/TomFairMind/quota-aware-dispatch/blob/main/skills/shared-handoff/SKILL.md) | One writer keeps decisions and dated sources. On a changed revision the CLI flags stale decisions. Chat apps need file access or a manual attachment. No automatic chat sync. |
| Choose an available assistant before a reset | [AwakeMesh](https://github.com/TomFairMind/quota-aware-dispatch) | Compare a supplied quota snapshot with the actual reserve. The planner alone does not connect accounts or run jobs. |
| Compare figures when totals match | [Document Number Check](https://github.com/TomFairMind/everyday-agent-skills/tree/main/skills/document-number-check) | Try two invented rows with offsetting differences. Do not ask for private statements. |
| Preview a post on a phone | [X Post Studio](https://github.com/TomFairMind/x-post-studio) | Test a long line in the offline preview. It cannot predict reach. |

Draft in the requester's language. Explain the step, how to verify it and one limit. Disclose AI assistance and any connection to the project. Include at most one relevant direct link, only when helpful. Do not ask for stars, contact details, installs or replies. Recheck the latest conversation before handing a draft to the owner. Suppress repeat drafts and unchanged updates.
