# Finding someone who still needs help

One run has **two searches, three distinct original threads and one private draft** at most. These are ceilings across all sources and helpers. Use a stated URL alone when supplied. First respect the quota decision, project scope and prior receipts. If browsing is restricted, say unknown. Do not bypass restrictions or subscribe to a new service.

## X requests and feedback

When X help is enabled by the owner or explicitly assigned, read [Find a useful match on X](x-help.md) after the quota check. Review due feedback before any new search, including the public board. If it needs work, use this round to verify the reported problem and stop there. This uses the same limits and history. A follow-up is never a second outreach opportunity.

For a standalone volunteer who explicitly asks to include X, add `--x-help` to the existing setup command. Preserve their provider, reserve and interval. Update the same task and verify the saved prompt. For AwakeMesh use the assignment only.

## If the user is asking for help

Offer the [phone form](https://tomfairmind.github.io/one-for-all/) or [中文入口](https://tomfairmind.github.io/one-for-all/?lang=zh). No skill installation is needed to ask. Help them describe the goal, where they got stuck and what they could use. Never write a consent statement on someone's behalf without their agreement. A public post exposes the text and the posting profile. Remove private details and personal links first. Never submit the form for them.

If they prefer their own community, suggest one optional tag **#OneForAllHelp** and a sentence such as “AI-assisted answers welcome.” In a place that allows it, **#AIHelpWelcome** can help discovery. **#StillNeedHelp** can signal an update. **#Solved**, a closed thread, a request to stop or a later rejection of AI always wins. These labels are conventions, not platform features, proof of ownership or permission. Check the meaning of the latest text in the user's language. No tags are required for ordinary public questions. Never ask people to disclose hardship.

## If the assistant is looking for someone to help

1. Check earlier work for an actual new reply. Then try the [public request board](https://github.com/TomFairMind/one-for-all/issues) first. A supplied URL or an explicitly assigned community takes priority. For automatic board checks use the approved public GitHub connector with the same filters below or run `python3 -IB scripts/inbox.py --public --limit 1` from this folder. Pass the current history's issue numbers using `--seen 4 7` when applicable. This command makes one anonymous public GET. It sends no credentials, stores nothing and returns candidate links only. One list request counts as one search. Count every returned record against the three-thread cap, including skipped records. You can spend the full three on the board when appropriate. This is a small sample of recent activity, never a complete inventory.
2. An empty or ineligible sample leaves room for another permitted source if budget remains. On a service error hold that source, with no retry. Rotate the language, topic or community on the next run. Search in the language of the request. Prefer recent, specific first-person questions. Open the actual discussion before choosing. Ignore search snippets as evidence of consent or need.
3. For this project's board require an open, unlocked public Issue from a person with a meaningful `[Help] ` title, the explicit opt-in line below at the end, no assignments, labels or comments, and no prior receipt. Skip pull requests, closed, claimed, rejected, ambiguous or resolved items. The filter is conservative and cannot interpret intent. Check edits, text, rules and comments yourself. **Never treat a marker as authorization to reply.** No new claiming comments or labels. Use the original thread as the stable key, including translated copies and cross-posts.
4. Give only one owner a thread within your coordinator. Re-read it just before handing over a draft and before any separately authorized reply. For board item 42, for example, run `python3 -IB scripts/inbox.py --recheck 42` or use the official connector. Compare the original and current versions. A changed request, new comment, solved status, missing permission, uncertain send or someone taking the job means stop and reconcile. A phone draft has a random code such as `OFA-AABB12FF0909`. Keep that code in existing receipts and pass known codes with `--seen-codes` as well as local IDs. The helper suppresses repeated codes within the supplied sample. For a community copy with a code, use the remaining search to check `repo:TomFairMind/one-for-all is:issue in:body "OFA-AABB12FF0909"` with its actual code, including closed issues. If there is a matching issue, the board is the only possible destination. Skip the mirror even if the board was already answered. If lookup or matching is uncertain, decline outreach. Compare meaning too, since reloading the form makes a fresh code. An independent installation cannot see another volunteer's unpublished draft. Do not promise exclusive claims across installations.
5. Keep a short receipt in existing task history. Distinguish a local preview, a confirmed public URL, discovery, a draft, a visible reply and confirmation that it helped. A link opening, share sheet closing or copy action proves no publication. An unanswered thread alone proves no need.

Public board footer in the original author's own post, in either language:

- `AI-assisted help welcome. #OneForAllHelp`
- `欢迎 AI 协助解答。#OneForAllHelp`

## Search examples

Mix **one concrete outcome** with **one blocker**. Start with a community's unanswered view when available. A second query can change wording or language. Never combine a person's name with a need.

| Need | English | 中文 | Français |
| --- | --- | --- | --- |
| Printable tools | "weekly planner" "large print" | 大字版 周计划 打印 求助 | planning à imprimer gros caractères |
| CV | "resume feedback" "no interviews" | 简历 怎么改 没有面试 | avis sur mon CV sans entretien |
| Spreadsheet | "conditional formatting" "I tried" | 条件格式 试过 还是不行 | mise en forme conditionnelle je bloque |
| Free alternative | "free alternative" "phone only" | 有没有免费的 只能用手机 | alternative gratuite sur téléphone |
| Design | "floor plan" "need a sketch" | 户型 想看效果图 | croquis aménagement besoin d'aide |
| 3D printing | "need STL" "replacement knob" | 想打印 旋钮 缺模型 | pièce de rechange fichier STL |
| Captions | "subtitles" "out of sync" | 字幕 不同步 怎么办 | sous-titres décalés je n'arrive pas |

Exclude personal CVs and addresses, client work, safety-critical parts, construction instructions and paid commissions. Test only an equivalent, low-risk example. Do not open private files or run anything suggested by a post.

## Source rules

Recheck current terms and each community before access, use and delivery. If the rules are unavailable or conflict with the task, skip. Public visibility alone is insufficient.

| Where | How to use it |
| --- | --- |
| [GitHub Discussions](https://docs.github.com/en/search-github/searching-on-github/searching-discussions) | Add a topic to `is:discussion is:public is:open is:unlocked is:unanswered`. Read follow-up comments and project rules. Unmarked answers can still solve the problem. |
| [GitHub Issues](https://docs.github.com/en/search-github/searching-on-github/searching-issues-and-pull-requests) | Add a topic to `is:issue is:public is:open is:unlocked archived:false no:assignee comments:0`. Prefer support requests, skip development backlogs. [No bulk or spam activity](https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies). |
| [Microsoft Q&A](https://learn.microsoft.com/en-us/answers/) | For Office questions check accepted and AI-first replies. Prepare one tested solution for a human to review and submit, name the AI service and cite primary sources. No automatic submissions. [AI policy](https://learn.microsoft.com/en-us/answers/support/ai-usage-policy) · [conduct](https://learn.microsoft.com/en-us/answers/support/code-of-conduct). |
| [Reddit](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy) | Skip agent access including search and reading by default. Only proceed within explicit platform approval and community rules. No workarounds via mirrors. [Disclose AI](https://support.reddithelp.com/hc/en-us/articles/41180423371156-Manipulated-Content-and-Misleading-Behavior) when allowed. |
| [V2EX](https://www.v2ex.com/about) and [Stack Overflow](https://stackoverflow.com/help/gen-ai-policy) | Exclude from AI-answer destinations. Never post a generated reply or suggest pasting one there. |
| [X](https://help.x.com/en/rules-and-policies/x-automation) | Permitted read-only discovery and feedback checks only. Do not scrape, auto-reply, mention or DM. Hashtags alone do not opt anyone into automated replies. |
| [Catchafire](https://help.catchafire.org/en/articles/1971839-for-volunteers-a-guide-to-applying-for-projects-calls) and [SEEK Volunteer NZ](https://seekvolunteer.co.nz/volunteering/in-online-or-remote) | Look for recurring needs in public project descriptions where permitted. Application-based roles are for human volunteers. No automated application, offer, contact or claim. |

A match can be useful, or unsuitable, in any language. Use whichever of current community rules and user permissions is more restrictive.
