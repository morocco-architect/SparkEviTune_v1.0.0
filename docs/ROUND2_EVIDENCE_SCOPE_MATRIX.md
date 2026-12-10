# Round 2 source-to-claim matrix

| Subject | Claims supported | Primary gap | Reference |
| --- | --- | --- | --- |
| Release v1.0.1 | Public software tag and versioned DOI | Older `CITATION.cff` text in frozen tag predates publication; do not rewrite | Tagged source vs development branch metadata |
| Release SHA reconciliation | 99 historical `SOFTWAREX_REVISION_SHA256SUMS.txt` entries: 86 matches, 13 mismatches, no absent paths against published tag; 11 mismatched expectations found in reachable history, `pipeline.py` and `registry.py` not found | Cannot certify missing historical source commit | `ROUND2_SHA_RECONCILIATION.md` |
| Table 3 | Two six-observation `p10_java` summaries, mean 9.0665 s, SD 0 vs 0.281559 | Original six run values and cross-file run-ID correspondence absent | `docs/ROUND2_TABLE3_STATISTICAL_PROVENANCE.md` |
| Original Learning01 | 270 training and 90 comparative runs audited locally; distinct scenario IDs, four ACT and six ABSTAIN; model errors reported | Original 360-run evidence deposited separately on Zenodo (DOI: 10.5281/zenodo.25024699), not bundled in Git; no independent prospective timestamp attestation or proof of leakage-free generalization | `docs/ROUND2_LEARNING01_RECOVERY.md` |
| Learning01-R2 | 120 development + 24 held-out-size runs, external R² −1.5481 and 24/24 underpredictions | Full training/external run records not part of the three published pilot/rules archives | `docs/LEARNING01_R2_PROVENANCE.md` |
| Validation and CI | Some local test runs and reported QA | Need specific commit, environment, run URL and archived logs to claim CI reproduction | `TEST_REPORT.md`, GitHub workflow runs |

**Policy:** No manuscript, editorial response or private peer-review identifiers belong in this technical repository. Historical artifacts and experiments remain separate; claims are deliberately limited to verified available evidence.
