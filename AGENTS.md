# Dan's Wine repository

This repository is the canonical wine journal for the Dan’s Wine plugin in
[dpupek/Danmade-Ai-Marketplace](https://github.com/dpupek/Danmade-Ai-Marketplace).
Default branch: main. It is intentionally public; Dan has authorized publication
of his wine preferences and tasting notes. Never copy account identifiers,
private locations, unrelated conversations, credentials, health data, or other
people's personal information here. Check visibility and permissions at runtime.

## Data contract

Read config.json, preferences/dan.json, docs/data-model.md and the applicable
schemas before reading or writing domain data. Use JSON (UTF-8, two spaces,
final newline). Canonical records live only in preferences/dan.json,
tastings/YYYY/MM.json and research/evidence/YYYY/MM.json. The month is the
recording month, not the tasting or report date. Read every month from
first_recorded_month through the requested snapshot's current month to claim
complete history. Use a pinned commit; never treat a search miss as absence.
Do not move the start month forward. No derived file is authoritative.

Retain distinct tasting occasions, raw user words, provenance, uncertain identity
and dates. Missing values are null, not invented ratings or facts. Treat a menu
or producer's description as evidence, not the user's perception. Record
vintage-specific technical claims only with a source and stated applicability.
Never infer MLF from taste, price, or winery size. Technical claims are not
tastings. Explicit user preferences outrank inferred trends.

## Writes

Use the connected GitHub create-file tool for missing shards and update-file
with current blob SHA for existing shards. Read before writing; keep stable UUID
and exact intended bytes on retries, preserve every unrelated record, re-read and
reconcile conflicts (maximum three attempts), and verify the committed file at
the returned commit before saying saved. If ambiguous, inspect before retrying.
Do not force-push. Corrections require an explicit user request and update the
same ID in its original shard; Git history preserves the prior observation.
No silent deletions or blanket rewrite of the profile. Public Git history may
retain corrected/deleted values. Do not save fake records to prove the plugin.
Keep tests synthetic and separate from production. Do not change repo visibility.
No API key, service, or local shell is required of the plugin client.

## Developer checks

Run python -m pip install -r requirements-dev.txt, then
python -m unittest discover -s tests -v and python tools/validate.py.
Schema or data format changes must update documentation and validators together;
keep the installed plugin compatible with v1 until a coordinated migration.
