# Dan’s Wine

Personal wine tasting history, preferences and source-backed wine research for the
Dan’s Wine plugin in the [DanMade AI Marketplace](https://github.com/dpupek/Danmade-Ai-Marketplace).

**Public by choice.** This journal contains wine preferences Dan has authorized
for public sharing, not private personal data or credentials.

- [Repository conventions](AGENTS.md)
- [Data model and storage protocol](docs/data-model.md)
- [Recommendation method](docs/recommendation-method.md)
- [Wine acidity and MLF research conventions](research/winemaking/acidity-and-mlf.md)
- [Explicit palate preferences](preferences/dan.json)

Version 1 uses standard JSON files and a required GitHub connection. Direct
commit/readback makes ordinary tasting capture independent of hosted services.
No SQLite, external database, custom MCP server or Actions processing queue is
needed. Validation tools are for developers/CI; the plugin itself uses GitHub
tools and checks the actual committed records.

Historical tasting notes were imported on 2026-12-18 from Dan’s project
instructions, dated conversation reports and the October 30 flight notes.
Conversation dates are reported_on, not verified tasting dates. Vintages, tasting
dates and technical MLF data remain unknown unless supported. Future tasting
notes append to the month they are recorded, not necessarily the month tasted.

## Validate

```sh
python -m pip install -r requirements-dev.txt
python tools/validate.py
python -m unittest discover -s tests -v
```
