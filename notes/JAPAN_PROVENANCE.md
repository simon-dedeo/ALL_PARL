# Japan corpus provenance and status

Status: deterministic harvest/parse and CJK preprocessing completed on 2026-08-01. No topic model or NTR result is included in the current paper.

## Source and scope

- Source: Kokkai Kaigiroku API harvest, stored as monthly JSONL gzip files under `corpora/JP/raw/` on the akdeniz-backed ALL_PARL data volume.
- Harvest scope: 214 monthly archives, 1947-05 through 1965-03.
- Parsed records: 3,179,360 speeches, 1947-05-20 through 1965-03-01.
- Parser: `code/parse_secondary.py JP`, using `nameOfHouse` to assign SANGIIN or SHUGIIN and Japanese speaker-position strings to flag chairs.
- Output: `corpora/JP/speeches.tsv.gz`, plus `summary.json`.
- Parsed output integrity: gzip passes; the file contains 3,179,360 data rows plus its header. Modeling IDs contain 1,310,791 SANGIIN and 1,617,222 SHUGIIN speeches.

## Preprocessing

The tokenization rules are defined in `code/preprocess.py JP` and the completed large run used `code/preprocess_parallel.py JP --workers 3`. The pipeline uses fugashi/MeCab rather than whitespace tokenization. It retains nouns, verbs, adjectives, and adverbs with surface length greater than one, then applies document-frequency filtering and a 10,000-token vocabulary cap. This is a modeling input, not a validated political lexicon.

The first parse attempt was invalid because two concurrent parser processes wrote the same gzip output. It was discarded and regenerated from the raw monthly files with a single process at nice level 10. The regenerated gzip passes `gzip -t`.

The completed parallel preprocessing retained 2,928,013 documents, 200,200,166 in-vocabulary tokens, and a 10,000-token vocabulary. The executed preprocessing script hash was `7638e55113cf7f2729b6050903d1eac0f1bddeab0c5ce697e269c37386865bdb`.

The exhaustive validator (`code/validate_japan_preprocess.py`) reports `PASS`. It confirmed that:

- `documents.txt`, `speech_ids.txt`, and `speech_dates.txt` contain exactly 2,928,013 aligned rows;
- every modeled ID occurs in the parsed source and every modeled date agrees with the source;
- parsed and modeled IDs are unique;
- all dates are valid and globally monotone, with no backward steps;
- every document has its declared token count and all token IDs lie inside the 10,000-token vocabulary; and
- all 214 monthly archives are represented and the parsed row count and date range match `summary.json`.

The parsed speech file SHA-256 is `4469ae7ad6811429d6f5af18cbd4e6c4196ba8871ce9c069648498d4a408b70f`; the modeled document file SHA-256 is `8b135a9cc0dfde65667fece6f15463707c7554f7210293b731df3e6ddf3c1999`. The complete archive/file manifest is stored at `data/derived/japan/preprocess_validation.json`. Derived chamber groups contain 1,310,791 SANGIIN and 1,617,222 SHUGIIN documents, with their own provenance record.

## Required next checks

1. Fit topic models only on ORCHARD, with convergence diagnostics, an independently recorded seed, and a Japanese tokenization sensitivity.
2. Validate the sparse historical party field before using Japan for a government--opposition comparison; prior work on the Diet suggests that the institutional quantity of interest is the changing intensity of the government--opposition divide, not a generic national ``vitality'' score.

Until those checks and a topic-model fit are complete, Japan expands the data inventory but does not change the reported cross-country results.
