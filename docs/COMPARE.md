# `deprecify compare`: is the new model as good?

Changing a model's name takes a minute. Knowing that your app still gets good answers is the hard
part. `deprecify compare` sends your own prompts to both models, checks every answer, and says
**safe**, **not safe** or **not enough data**.

It's **experimental**: its options and files may still change, and it hasn't been run against OpenAI
itself yet, only against a test server.

## Try it: no key, no cost

```bash
deprecify compare --example
deprecify ui .          # then open "Model changes"
```

The example's two models and their answers are made up. The new one gets two invoices wrong, and one
that only looked wrong passes when it's run again.

## On your own prompts

1. Write a file with one prompt per line, `prompts.jsonl`:

   ```json
   {"id": "inv-1", "prompt": "Read this invoice into JSON: ...", "expect": {"values": {"total": 129.5}}}
   {"id": "ticket-7", "prompt": "Sort this ticket: ...", "expect": {"label": "refund"}, "critical": true}
   ```

2. See the most it can cost. Nothing is sent:

   ```bash
   deprecify compare prompts.jsonl --from gpt-4o --estimate
   ```

3. Type your OpenAI key without it showing, then run it. It asks before it spends anything:

   ```bash
   read -rs OPENAI_API_KEY && export OPENAI_API_KEY
   deprecify compare prompts.jsonl --from gpt-4o
   ```

Without `--to`, the new model is the one its provider names as the replacement.

**A model that is about to retire can't be asked again.** Save its answers first, and compare later:

```bash
deprecify compare prompts.jsonl --from gpt-4o --record
```

## A prompt

| Field | What it is |
|---|---|
| `prompt` or `messages` | The text, or the whole list of messages your app sends |
| `id` | A name to find it by. Default: its line number |
| `expect` | What a right answer is (below). Without it, both answers are shown but not judged |
| `critical` | `true` for a prompt that must never break: it takes less to count as broken |
| `tools`, `options` | What your app sends with it, such as `{"temperature": 0}` |

| `expect` | The answer passes when |
|---|---|
| `"json": true` | it is JSON and nothing else |
| `"values": {"total": 129.5, "lines.0.sku": "A1"}` | it is JSON and holds these values |
| `"label": "refund"` | it is exactly this text |
| `"contains": ["#1234"]`, `"excludes": ["sorry"]` | it holds all, or none, of these |
| `"tool": {"name": "book", "arguments": {"guests": 2}}` | it makes this one call, with these arguments |
| `"tool": null` | it calls no tool |

`"ignore_case": true`, `"tolerance": 0.01` and `"fenced": true` (allow JSON inside a ``` block) make a
check less strict.

## How it decides

A model can answer the same question differently each time, so one wrong answer proves nothing.

1. Each prompt runs 3 times on each model (`--runs`).
2. A prompt that passes at least 2 fewer times of 3 on the new model runs 5 more times on both.
3. It is **broken** if the old model then passes at least 4 of 5, and the new one at most 1.
4. **Not safe:** any broken prompt, or a pass rate that is clearly lower than `--margin` allows
   (5 points).
5. **Safe:** nothing broke, and even the bad end of the likely range is within the margin.
6. **Not enough data:** anything else. With fewer than 59 checked prompts it is never safe, because
   a problem in 1 of 20 prompts could go unseen. Use 200 if you can.

In simulations of this rule, with 200 prompts of which 3% broke, it said "not safe" in 99% of runs.
When nothing had changed, it said "safe" in 95%. A problem in 1% of prompts was still missed in
about 1 run of 5. These are simulations, not measurements on real models.

## What it can't tell you

- Whether an answer without an `expect` is good: there is no AI judge.
- Anything about prompts that aren't in your file.
- Images, audio and embeddings aren't covered.

## Money and privacy

- `--max-cost` (5 dollars) is a hard limit: a call that could go past it isn't sent. The monthly limit
  is shared with AI fixes. Prices for a few OpenAI models are built in, as of 24 December 2026; give
  others with `--price MODEL=IN,OUT`.
- Requests go from your machine straight to the provider. Nothing goes to Deprecify.
- The key is only read from the environment. It is never saved, printed, or sent to another server.
- Answers are saved in `.deprecify/`, which keeps itself out of Git, because they can hold customers'
  data. Think before you share a report.

## Other models and servers

`--base-url` takes any server that speaks OpenAI's Chat Completions API. One on your own machine is free:

```bash
deprecify compare prompts.jsonl --from llama3.2 --to qwen3 --base-url http://localhost:11434/v1
```

If the new model refuses a setting your app sends, the run stops and says so, because your app would
fail too. Change it for that model only: `--new-set temperature=` leaves one out, and
`--new-set reasoning_effort=none` sets one.

## Exit codes

`0` safe, `1` not safe or not enough data, `2` it couldn't run. `--allow-unsure` turns "not enough
data" into `0`.
