# SparkEviTune Round 2 — SHA-256 reconciliation report

## Reference and method

- Published release: `v1.0.1` at `65c207197cd75ad095a40555f697e06920bafb24`.
- Input: `ROUND2_SHA_AUDIT/ROUND2_SHA_AUDIT_ALL.csv`, generated from the historical manifest entries.
- Each SHA-256 is calculated from raw Git file contents (`git show <commit>:<path>`), not CRLF-normalized Windows working-tree files.
- Historical manifest files are preserved unchanged. This report is supplemental and does not validate historical Spark measurements.

## Comparison to published release

| Historical manifest | Match | Mismatch | Missing |
|---|---:|---:|---:|
| `SHA256SUMS.txt` | 74 | 23 | 0 |
| `SOFTWAREX_REVISION_SHA256SUMS.txt` | 86 | 13 | 0 |
| `EVIDENCE_SHA256SUMS.txt` | 3 | 1 | 0 |

### SOFTWAREX_REVISION_SHA256SUMS.txt: 13 mismatches

| File | Expected manifest SHA-256 | Published v1.0.1 SHA-256 | Historical match |
|---|---|---|---|
| `CHANGELOG.md` | `d2a6a26671c353257f6516f8d9c0913659061d47f28b1facf274c7721b101d95` | `09957840567069d9cfc0f4e7a7860147f7d1fd2c78a1058c94ded65e724ece2e` | `53f8332b85de`, `f67333f35f19`, `9bd96638b22e`, `04adb39c5ffe` |
| `CITATION.cff` | `af7bfbb2363ffd689f0c8b34207d5030d870d93852008c2609163cc08fd11049` | `8cafc14c101281c137b95c00ef59b3bfc0f348c0f4435fe7b99c1ab42e92b27e` | `53f8332b85de`, `f67333f35f19`, `9bd96638b22e` |
| `GITHUB_UPLOAD_INSTRUCTIONS.md` | `2da028c850cc745930861d5544c5815201f2528455ad497c501b4f76f99ac944` | `2b13121f629d9c625d3bafcb0ebf6142cd5da25f758c4c857b79afa0776dc37d` | `a778bd6d0362`, `bfde3ed960c8`, `abcf50e9042b`, `184094cf582e`, `59c130708b4f`, `53f8332b85de`, `f67333f35f19`, `9bd96638b22e` |
| `README.md` | `6b6c5d3f17de238384f371a945457265ed95d48a05296c22616ccb0b10b9c62a` | `dffe65e8534784cc2541f7976c55c2a4dff0cbff17324edf096d83187719e962` | `53f8332b85de`, `f67333f35f19`, `9bd96638b22e` |
| `SOFTWAREX_RELEASE_NOTES.md` | `44774d0d15eb31c5a8c79083458a2a8f46a505c95c58783b64435e69fb7f3eab` | `cd313397874983e45e5dafca1efddbe6bd79ea598b558db3d8b8275cbbb85143` | `a778bd6d0362`, `bfde3ed960c8`, `abcf50e9042b`, `184094cf582e`, `59c130708b4f`, `53f8332b85de`, `f67333f35f19`, `9bd96638b22e`, `04adb39c5ffe` |
| `TEST_REPORT.md` | `35d221148d3dce5e69d86036fcaa83f350d64cee58e1f069a3b2fe88d38626ed` | `353c9f03a69bba801b70b2053f6248f5eec250059813a642d9b824a70a034799` | `a778bd6d0362`, `bfde3ed960c8`, `abcf50e9042b`, `184094cf582e`, `59c130708b4f`, `53f8332b85de`, `f67333f35f19`, `9bd96638b22e`, `04adb39c5ffe` |
| `artifacts/softwarex_evidence/rules_evaluation_summary.csv` | `b56013d8e2ccf0c3b31eef8decafd488d1db69624dcfebadcc4968683b8510de` | `c97086d145166321eeacbdd310dd36ee4181321b8c7cd4a8ca2ff129be8d5715` | `a778bd6d0362`, `bfde3ed960c8`, `abcf50e9042b`, `184094cf582e`, `59c130708b4f`, `02828b97197c`, `53f8332b85de`, `f67333f35f19`, `9bd96638b22e` |
| `dashboard/app.py` | `a86ca85f7352bd8326b1844f3389f7849b5142d6e5d994af41e300901e335609` | `363fff598dc4f3e9992071cef7ce74033eadafea4ff9d7a98c8f86c30f9a8ddd` | `a778bd6d0362`, `bfde3ed960c8`, `abcf50e9042b`, `184094cf582e`, `59c130708b4f`, `02828b97197c`, `53f8332b85de`, `f67333f35f19`, `9bd96638b22e` |
| `pyproject.toml` | `b4b4c99e2860f3d2be1c10e74d8ce659402c6ab26f455082419d4114a09745f5` | `7f6147d449e165642724f46c0a22f2db219af5a231abb144db50a52f4d57da66` | `a778bd6d0362`, `bfde3ed960c8`, `abcf50e9042b`, `184094cf582e`, `59c130708b4f`, `7ed7565dbf97`, `53f8332b85de`, `f67333f35f19`, `9bd96638b22e`, `04adb39c5ffe` |
| `src/sparkevitune/__init__.py` | `a71d256e1d536d32b6ebdd8fef29b9379db8ef173f24419c8a0de0e14c23044e` | `1beae24638b338ffbd18c089bf130a39f0e525d804300a9b5befca058b2c1bb9` | `a778bd6d0362`, `bfde3ed960c8`, `abcf50e9042b`, `184094cf582e`, `59c130708b4f`, `7ed7565dbf97`, `02828b97197c`, `53f8332b85de`, `f67333f35f19` |
| `src/sparkevitune/detector.py` | `a9df6913fe8d13c2b88b7ffaeb2e82516a09a8ba5723f4fe4536838b577d09b0` | `215ff8878b717b8341591c997dfda8c4b2c8f676fd52c48c7543fa149e124b61` | `a778bd6d0362`, `bfde3ed960c8`, `abcf50e9042b`, `184094cf582e`, `59c130708b4f`, `02828b97197c`, `53f8332b85de`, `f67333f35f19` |
| `src/sparkevitune/pipeline.py` | `d22aef859e126e068af5404e35ab24f9714efca863c63abb3e1b911bd5a2c012` | `61007d55c614653220be5d7bee316bb1d4821830d2e0eb55e2ac385c9133bbef` | Not found in available Git history |
| `src/sparkevitune/registry.py` | `baae8639d70f7306c875df034b3b30e6097b2df97425209c460a0315b26a7dbe` | `834b6cf03aa46c3266030e19c01f1f9702676e36a2ba30afdbd0ab28dd19e2e7` | Not found in available Git history |

## Historical attribution

- 11/13 expected mismatched values were found in at least one reachable Git commit; 2/13 were not found.
- Matches in preparation commit `7ed7565dbf97`: `pyproject.toml`, `src/sparkevitune/__init__.py`.
- Multiple files match old contents at different commits. This alone does not establish that the manifest was assembled from a single commit or several commits.
- The historical source commit declared in the manifest (`70f0ecb1a5bd8a3620d140c729ca371b0aa3d41c`) is inaccessible in the available clone; provenance cannot be independently established against it.
- The observed discrepancies do not by themselves demonstrate corrupted released files or invalid experimental outcomes.

## Qualification and remaining limitations

- On the user-provided Windows Python 3.14.0 run: 68/68 pytest tests passed, comprising the original 61 plus seven added Round 2 tests; six nonfatal warnings were reported.
- Those checks are software behavior tests, not new multi-worker Spark experiments or evidence of universal predictive performance.
- **Status at the time of the original source-SHA reconciliation:** the primary Learning01 90-run corpus had not then been located. This historical statement is superseded by the subsequent December 8, 2026 primary-data recovery documented below. The table of source-manifest mismatches above remains a separate audit.
- This report documents the original release separately from the Round 2 corrective branch; after the corrections are committed, generate and verify a new snapshot-specific manifest.


## Subsequent original Learning01 recovery (2026-12-08)

The author subsequently located the primary Learning01 experiment directories in a historical local Windows workspace. The read-only recovery audit covered **270 training runs** and **90 comparative runs**. Checking `command.json`, `metrics.json`, and Spark event logs against their historical SHA-256 audit entries yielded **1,080/1,080** matching primary files (zero missing, zero mismatched). Error recomputed from the archived 270 out-of-fold predictions was **MAE 1.400708219 s**; the 30 comparison predictions against means from 90 measured runs yielded **MAE 8.963650250 s**. The recorded comparative choices were **4 ACT and 6 ABSTAIN**.

See [`docs/ROUND2_LEARNING01_RECOVERY.md`](docs/ROUND2_LEARNING01_RECOVERY.md) and [`scripts/audit_learning01_recovered.py`](scripts/audit_learning01_recovered.py) for the detailed scope, limitations and local reproduction command. **The complete 360-run primary corpus is not part of this public repository**, so the full byte-level verification cannot be independently repeated from a fresh GitHub clone alone. This historical audit does not authenticate prospective decision timestamps, establish infrastructure independence, or resolve Table 3, which concerns a distinct evaluation dataset. The immutable `v1.0.1` tag is unchanged.
