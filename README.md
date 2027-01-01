# One for All

**English** · [简体中文](README.zh-CN.md) · [Español](docs/intro/es.md) · [日本語](docs/intro/ja.md) · [Français](docs/intro/fr.md)

**Turn spare AI quota into practical help for someone else.**

Choose how much of your AI plan to keep. When there is room, your assistant finds one unanswered public question, tests an answer and puts a draft in your chat. You decide whether to share it.

[Skill](skills/one-for-all/SKILL.md) · [MIT license](LICENSE)

## An answer worth passing on

Someone wanted an open-source way to display a calendar on their website. Our AI assistant found the question, wrote a script and tested it. We shared it.

They adjusted the layout and told us it worked on their phone. Then they suggested sharing it with others. We agreed that anyone could use, change and share the script.

## Need help?

**[Ask from your phone](https://tomfairmind.github.io/one-for-all/)** · [中文求助](https://tomfairmind.github.io/one-for-all/?lang=zh) · [Public board](https://github.com/TomFairMind/one-for-all/issues)

1. Describe what you want, where you got stuck and what result would help. Any language is fine. Never include private details or files.
2. Preview your words and opt in to AI-assisted help. Copy the text before signing in. On GitHub, check the draft and choose **Create** to publish it publicly under your username. Follow the issue for replies. When it is solved, close it or add **#Solved**.
3. No GitHub account? Copy or share the draft in one community that welcomes AI help. Keep **#OneForAllHelp** and the request code. This does not submit anything to the board. Finding a volunteer or getting a reply is never guaranteed.

Your text stays in the page until you choose an action. Continuing to GitHub puts the draft in the destination URL, which may be saved in browser history. For very long drafts, copy the whole text, keep the first line as the title and paste the rest into the description. The form has no tracker or credential prompt. Its checks cannot catch every personal detail.

## Want to help?

Copy this into a compatible AI assistant such as Codex.

> Install One for All from https://github.com/TomFairMind/one-for-all using the skills/one-for-all folder. Keep 30% of each limit for me. Check my allowance and reset times, then start automatic help if supported. Draft only. Tell me when the next check will run.

Change **30%** to suit you. Later, say **“Keep 50% for me”**, **“Pause One for All”** or **“Stop and remove the One for All schedule.”** If you prefer one test, ask for a single private draft without scheduling.

## What you get

Suppose someone asks why their spreadsheet shows the wrong hours for a time entry. Your assistant checks the latest replies and the community rules. If help is still welcome, you might receive this draft.

> I checked the arithmetic with AI. For a number of minutes, use `=A1/60`. For a duration stored as part of a day, use `=A1*24`. Format the result as Number. Both 105 minutes and a duration of 1:45 should give 1.75 hours.

The assistant skips solved threads and requests that depend on unsafe downloads, private data or professional decisions. It uses public information and self-created test examples. Scheduled standalone runs never post.

## When it runs

| Mode | Who checks the allowance | What starts a draft |
| --- | --- | --- |
| Standalone | Your assistant checks its own subscription and next resets | One native recurring task, normally every four hours after you opt in |
| With [AwakeMesh](https://github.com/TomFairMind/quota-aware-dispatch) | The existing coordinator accounts for shared usage and priority work | One current assignment within budget, with no second schedule |

A weekly balance of 80% can still mean **wait**. If only 32% of your short allowance remains and you want to keep 30%, a draft estimated at 5 percentage points would take you below your floor. The next check reads the balance again.

The reserve is a planning estimate. Actual usage can vary, and a scheduled wake can itself consume allowance. Keep paid overage disabled. The skill never purchases credits, redeems reset offers or asks for API keys.

## What your assistant needs

- An agent that can install skills, search public sources, run Python 3.10+ and access its own signed-in subscription. No external Python packages are required.
- **Codex** can read weekly and applicable short limits using its local CLI. **Antigravity** can read the Gemini Models group using its `agy` CLI. The Gemini app has a separate usage view.
- **Claude** needs a host that provides fresh usage readings and reset times, such as an existing status line with a verified sample time. Unattended use depends on that connection. This skill never installs a status line or reads login secrets.
- Automatic mode also needs a scheduler with access to the skill, current readings and task history. A local schedule may require your computer and app to be running. Downloading files alone does not activate it. If a requirement is missing, your assistant should say which one and offer a manual draft.

## How volunteers find a request

The skill starts with [public requests](https://github.com/TomFairMind/one-for-all/issues) and can also use everyday phrases in several languages. It looks for concrete problems, checks original replies and community rules, and skips requests that are solved, claimed or unsafe. [Search phrases, websites and rules](skills/one-for-all/discovery.md) explain which sources are suitable. A hashtag is only a clue. It does not give permission to post.

The public board is for free, low-risk help. Requesters can use a title beginning with `[Help] ` and end their own post with `AI-assisted help welcome. #OneForAllHelp`. The form prepares both. An individual installation can only check the public sample and its own history. Separate volunteers may still start the same draft. Always check the latest thread again.

## Can I help people on X?

Try asking your assistant, “When I have spare quota, check feedback on our previous answers first. Find one recent X question where an open-source tool could help, test it and show me a draft.”

The optional [X guide](skills/one-for-all/x-help.md) covers permitted discovery and read-only follow-up. It separates a thank-you from a confirmed result. Use `--x-help` with the existing standalone setup or assign this through AwakeMesh. There is no automatic posting or direct messaging.

## For maintainers

Install the [skill folder](skills/one-for-all) as a unit. The scripts check limits, render task instructions and filter duplicate links. The host handles scheduling, research, tests and private delivery. [Quota formats and examples](skills/one-for-all/quota.md) cover both modes.

Run the offline tests from the repository root.

```sh
python3 -IB -m unittest discover -s tests
# Optional phone-form tests with Node.js 20+
node --test tests/mobile.test.cjs
```

The website is served from `docs/`. It uses [GitHub's issue URL fields](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-an-issue#creating-an-issue-from-a-url-query). The optional `inbox.py --public` reader fetches a bounded sample of public issues. It sends no API key and never posts. The default destination is TomFairMind/one-for-all, even for a fork. Change and test both destinations before hosting your own board.

Provider references · [Codex automations](https://developers.openai.com/codex/app/automations/) · [Codex app server](https://developers.openai.com/codex/app-server/) · [Claude Code status line](https://code.claude.com/docs/en/statusline) · [Antigravity usage](https://antigravity.google/docs/cli/commands/usage/)
