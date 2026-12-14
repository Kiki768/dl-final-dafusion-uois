# r24 final-model rule (LOCKED 12/14, owner OK; 12/14 ~11:50 Taipei, written before PairSep_s33/s44, ValidGate_s22/s33/s44 dev results exist)

Deviation from r22 ("r22 does not change the final model; no sealed evaluation of r22 variants"). Owner's request 12/14:
"present the best model". EXPLORATORY rule, logged before the remaining results exist.

## Candidates (all LDResCP recipe + one change, 4 seeds s11/s22/s33/s44, TOD-val-selected checkpoint as usual)
LDResCP (incumbent, R15), LDResCP12k, PairSep, ValidGate. Nothing else; no new runs are added for this rule.

## Inputs
OCID-dev only: OF / BF = ocid_dev.json, merge = merge_ocid_dev summary `ocid_dev|stage0|d2` merged_pair_rate. Same-seed differences to LDResCP, unrounded.

## Qualification and winner
- A challenger qualifies iff all 4 seeds are evaluated by the decision time, d2 merge is lower than same-seed LDResCP on EACH seed,
  mean paired dOF >= 0 AND mean paired dBF >= 0.
- Winner = qualifier with the lowest 4-seed mean merge; ties -> higher mean BF -> higher mean OF. No qualifier -> LDResCP stays.
- Decision time: once, at the first check after the last candidate seed is evaluated, at the latest Wed 12/16 18:00 (missing seeds -> not eligible).

## Sealed (only if the winner is not LDResCP)
- Winner_s44 (same seed as the R15 panel), its TOD-val-selected checkpoint, evaluated ONCE on OCID-sealed, OSD, TOD-test-300 with the R15 evaluator and digests.
- Reported next to LDResCP_s44 whatever the direction. No retry, no other seed, no switching back based on sealed scores.
- The talk says: the final model was chosen on OCID-dev after R15; LDResCP's sealed scores were already known; one training seed on sealed.
