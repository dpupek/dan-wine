# Data model (v1)

## Files and coverage
- `config.json`: version, earliest recording month, maximum records per shard,
  explicit preference path. Start at 2026-12; backfilled observations have a
  historical reported_on date, not a fabricated tasting date.
- `preferences/dan.json`: explicit preferences, avoidance criteria, provisional
  style hypotheses and recommendation weights totaling 100. Edit only for
  explicit preference updates; do not save inferred patterns as facts.
- `tastings/YYYY/MM.json`: canonical monthly shard with schema_version,
  recorded_month, records array. Each record has a UUID, recorded_on (local
  capture date), reported_on and tasted_on (nullable), wine identity, outcome,
  sensory descriptors, faithful notes, optional flight ID, purchase-again flag
  and source. Each distinct occasion gets its own ID. A repeat tasting is not
  automatically a duplicate. Reuse the same ID/path on retry.
- `research/evidence/YYYY/MM.json`: separate atomic sourced claims about a wine
  (e.g., MLF percentage, status, pH, TA, residual sugar, ABV, oak aging, producer
  descriptions). Claim ID, record date, identity, vintage applicability, metric,
  value, explicit unit and source required. Conflicting claims coexist; explain
  conflicts and source priority, never average unsupported measurements.
- `schemas/`: strict JSON Schema 2020-12. Cross-record checks supplement it.
  Wine identity is an embedded snapshot, intentionally not a foreign key, so a
  single tasting write is atomic even without Git tree or multi-file tools.
  No separate mandatory catalog/index can become stale. A catalog can be
  derived from these snapshots later, retaining unresolved identities separately.

Use null for unknown attributes, [] for unknown lists, NV only when the release
is actually non-vintage. Missing producer/label is allowed for unresolved wine;
use identity_notes to say why. Never join on variety alone or assume the same
wine/vintage from a similar label. Where vintage is unknown, label-level
evidence may provide context but not vintage-specific certainty. Menu-derived
identities must say menu in source.identity_basis.

The sensory vocabulary is qualitative, not fabricated numeric ratings.
Preserve qualifiers and original wording; if a qualitative bucket is uncertain,
leave it null and retain language in notes/descriptors. Outcome is favorite,
liked, mixed, disliked or unrated; do not turn criticism alone into dislike.
A favorite can be relative to a flight, not a lifetime ranking. A shared flight
UUID identifies a comparison without imposing a full ranking.

## Reads
Resolve main to a commit (compare main to main if supported, then use returned
base_commit.sha) and pin all reads using ref to that commit. Access config and
profile first. Enumerate every monthly path in the relevant date range starting
at first_recorded_month; historic tasting/report-date searches must check *all*
recording months. A confirmed path-not-found/404 on an accessible pinned commit
is an empty shard; permission/rate/other failures or truncation are not empties.
Fetch complete files or all ranges and parse; report number of months/records
read, snapshot, and any inaccessible/truncated paths. No universal completeness
claim from search or a partial context. If snapshot pinning is unavailable, use
direct paths, note non-atomic reads and do not claim a consistent snapshot.
A learned profile is a derived analysis with snapshot and record IDs, not a
replacement for explicit preferences.

## Writes and limits
Default current-month file only; check full data and schema first. Start a
missing shard with the exact wrapper schema. Keep all existing records, append
one or more validated records in a single update. Repeated notes for distinct
occasions are retained. A correction edits the original record only when
requested, keeping its ID and recorded_on; cite the old/new commit. Before saving
a correction find the ID from complete history or ask the user to disambiguate.
Max 150 records per shard; if full or too large to fetch safely, stop and propose
a coordinated paging format upgrade; never truncate or silently use extra paths.
Use strict JSON, validated date strings and UUIDs. No queue: a committed and
read-back matching record is saved. Readback mismatch or inaccessible file means
unverified; inspect branch before retrying. Validation checks are not an
enforced precommit gateway on direct GitHub writes.

Public scope: only wine-related observations/prefs and public research evidence.
Do not persist recommendations unless asked to save research or tasting feedback.
