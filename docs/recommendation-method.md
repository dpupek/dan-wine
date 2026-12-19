# Recommendation method (v1)

Explicit preferences take precedence over trends; use actual tasting outcomes,
especially contrasting bottles and repeated tastings. Unknowns do not imply
negative traits. Learn from likes as well as dislikes, including cases where a
little acidity was acceptable with substantial structure.

Default weights (heuristic, not statistically fitted): smooth finish/low
perceived tartness 40; body/structure 25; fruit/spice 20; balanced oak 10;
historical style 5. Read current weights in preferences/dan.json. For each
candidate, assign each dimension match (1), partial (0.5), mismatch (0) or
unknown (omit). Require attributable description or user observation, not
invented values. Compute score = 100 * sum(weight * match) / sum(known weights)
and coverage = sum(known weights) (out of 100). If none known, no score. Report
coverage separately, use qualitative match when evidence is sparse, and do not
present the score as a probability. A score of 100 at 5% coverage is not a
strong recommendation. Prefer higher coverage in close comparisons; an explicit
strong sour-finish mismatch is a major caution even when other facets fit.

A previous tasting of the same identified bottle/vintage is stronger evidence
than manufacturer language. Other vintages or similar styles are weaker;
classify sources and show uncertainty. Do not conflate smoothness with light
body, measured acidity with sourness, residual sugar with perceived sweetness,
or MLF with a guaranteed flavor. Technical research should prioritize exact
vintage producer data and independent lab reports; distinguish retailer/review
descriptions, contradictory claims and unknowns. Provide source URLs for claims,
notes or IDs for prior tastings, reason for match, caution and confidence.
A recommendation is a prediction, never a tasting record until Dan tastes it.
