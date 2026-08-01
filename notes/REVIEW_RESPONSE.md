# Response to the Codex review (2026-08-01)

Every code-level claim in the review was checked against the source. **All six were
correct.** This file records what was verified, what has been fixed, what the fixes
changed substantively, and what remains open. `notes/RESULTS.md` has been rewritten
around these findings; anything that contradicts this file is stale.

## Verified as correct (with the check)
| review claim | verified how | status |
|---|---|---|
| era Γ includes chairs despite prose saying otherwise | `grep -n Chairperson code/era_harmonized.py` → no filter | **confirmed; fixed** |
| `era_ci.py` tests only first-vs-last era | line 80 `a, b = keys[0], keys[-1]` | **confirmed; fixed** |
| `ntr_days.py` lacks chamber grouping | no `--groups` argument existed | **confirmed; fixed** |
| `cross_country2.py` reads unharmonized `ntr.tsv.gz` | line 27 | **confirmed; table deprecated** |
| Γ may be partly mechanical (Γ = 1 − β(T\|N)) | see permutation null below | **confirmed — largely true** |
| temporal-lda not committed | absent from repo | **confirmed; now vendored** |

## The permutation null — the most consequential fix
Implemented in `code/null_and_ci.py`: speech order is shuffled **within sitting day
and chamber**, preserving topic-mixture distributions, speech lengths, day
composition and era boundaries, while destroying sequence. NTR is recomputed on each
shuffle (60 permutations).

Greece, harmonized, non-chair-corrected:

| era | Γ (all) | Γ (non-chair) | **Γ null** | **obs − null** | p |
|---|---|---|---|---|---|
| post-junta | 0.339 | 0.571 | 0.267 | **+0.072** | 0.016 |
| PASOK | 0.296 | 0.548 | 0.209 | **+0.087** | 0.016 |
| ND pre-crisis | 0.249 | 0.505 | 0.173 | **+0.076** | 0.016 |
| bailout | 0.215 | 0.447 | 0.155 | **+0.060** | 0.016 |
| SYRIZA | 0.210 | 0.325 | 0.175 | **+0.035** | 0.016 |
| COVID | 0.263 | 0.407 | 0.214 | **+0.048** | 0.016 |

Three conclusions, all of which weaken earlier claims:
1. **Most of Γ is mechanical.** The order-shuffled null reproduces 60–80% of the
   observed value. Raw Γ badly overstates "innovation payoff".
2. **But sequence does matter.** Observed exceeds null in 60/60 permutations in every
   era (p ≈ 0.016, the resolution floor). There is a real, order-dependent component.
3. **The mechanical component itself declines across eras** (0.267 → 0.175). So the
   headline "38% decline in Γ" is substantially a decline in the *covariance
   structure*, not in sequence-dependent innovation. The excess-over-null also
   declines (0.072 → 0.035, roughly halving) but this is a much more modest claim
   than what was previously written.

## Chairs: a real defect with large effects
Excluding chairpersons **raises** Greek Γ from 0.339 to 0.571 in the post-junta era —
chairs strongly depress Γ, and their share varies across eras and corpora (14.6% of
harmonized Greek speeches; 36–43% unharmonized in several corpora). Era *ordering*
survives (0.571 → 0.548 → 0.505 → 0.447 → 0.325), but every previously reported Γ
level is wrong for the stated population. All figures are now reported both ways.

## Pairwise contrasts with a sequence-aware bootstrap
The old bootstrap resampled days while holding precomputed NTR fixed — invalid for a
sequence statistic, as the review says. Replaced with a **moving-block bootstrap
(blocks of 720 = 20w consecutive speeches) that recomputes NTR on every replicate**,
and all pairwise era contrasts are now reported. For Greece, 12 of 15 pairwise
contrasts are significant at p<0.05; post-junta → SYRIZA = **−0.243
[−0.289, −0.203]**. The specific comparison quoted in the old prose (post-junta →
SYRIZA, "p<0.01") was never actually computed — the script had tested post-junta →
COVID. It now is computed, and it does hold, but the earlier text asserted a test
that had not been run. That was the most serious reporting error found.

## Other fixes
- `ntr_days.py` now takes `--groups`; all previously generated day-window outputs for
  multi-chamber corpora (GB, PL, TR50, ZA) are **invalid** and the day-window results
  were already retracted for other reasons.
- `code/temporal-lda/` vendored with `PINNED_VERSION.txt`: commit
  `f014229`, source and binary sha256, gcc version.
- **Convergence disclosed:** `results/lda_convergence.tsv` shows **41 of 42 runs hit
  the 1000-iteration cap without meeting the 1e-6 threshold** ("Did not converge").
  This was not previously stated anywhere. The threshold is strict and this is common
  for collapsed Gibbs samplers, but it must be reported, and K/seed robustness
  (which passed) is the only evidence that it does not matter.
- `code/era_harmonized.py` and the unharmonized `cross_country2.py` table are marked
  superseded in-file.
- Validation output saved to `results/validation_frevnca.txt`.

## Accepted, not yet done
- Min-length sensitivity at 20/100/200 tokens (only 50 was run).
- Lemmatization / length-matched controls for cross-country Γ.
- Speaker-level clustering and hierarchical models; group means still weight prolific
  speakers.
- Country-by-country validation of `Party_status` semantics. **Known already:** South
  Africa has no party metadata (my parser extracts none), and UK status coverage is
  incomplete — any gov/opp claim for those is unsupported.
- Change-point detection instead of hand-chosen eras.
- Exact per-speech reproduction of Barron et al. (current validation matches speaker
  z-scores but uses a NaN→uniform patch on 40 rows and a "close variant" of the
  presidential exclusion).
- Quantifying "party-system vitality" with effective number of parties, majority
  size, fragmentation — currently a post-hoc label on a small selected sample.

## Language adopted going forward
The review's suggested framing is adopted verbatim as the project's headline claim:
> Parliamentary discourse often shows a positive novelty–resonance association, but
> its magnitude is highly sensitive to corpus composition, temporal scale, role
> composition, and topic-model specification. Within-country changes are suggestive,
> not yet causal evidence about democratic backsliding or party-system vitality.

"H1c is refuted" is withdrawn in favour of "we find no evidence of a Γ decline in
these observed periods", with the low day-counts (76 Hungarian, 29 Serbian
Milošević-era sitting days) stated alongside.
