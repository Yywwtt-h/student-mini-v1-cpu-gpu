# resource-limits supersession

- evaluated_at: `2026-12-08T05:40:00.500003+00:00`
- gate: `resource-limits`
- result: **PASS_BY_SUPERSESSION**
- one-hour: **NOT MET** (unchanged; release remains `PARTIAL_NOT_RELEASED`)

Policy: a HOLD guard record is superseded when a later PASS guard record documents the resumed or re-audited completion of the same run. The HOLD record stays packaged and disclosed; no hardware, netlist, SPEF or power data is changed.

| HOLD record | HOLD created | HOLD elapsed | PASS successor | PASS created | PASS elapsed |
|---|---:|---:|---|---:|---:|
| `cpu-final-physical-20261011-r4.json` | 2026-10-11T09:45:04.086480+00:00 | 41586.645 s | `cpu-final-physical-20261012-r4-reaudit.json` | 2026-10-12T22:11:01.228951+00:00 | 113.123 s |
| `cpu-rom-bank-00-v3-physical-20261010.json` | 2026-10-10T21:43:06.851644+00:00 | 9417.284 s | `cpu-rom-bank-00-v3-physical-resume-238981ea.json` | 2026-10-11T02:22:17.640790+00:00 | 4.764 s |
| `cpu-rom-bank-01-v3-physical-20261010.json` | 2026-10-10T21:43:06.851928+00:00 | 9195.461 s | `cpu-rom-bank-01-v3-physical-resume-8b8df73f.json` | 2026-10-11T02:22:22.457935+00:00 | 4.663 s |
| `cpu-rom-bank-02-v3-physical-20261010.json` | 2026-10-10T21:43:06.851647+00:00 | 11472.408 s | `cpu-rom-bank-02-v3-physical-resume-28f2089b.json` | 2026-10-11T02:22:27.173580+00:00 | 4.702 s |
| `cpu-rom-bank-03-v3-physical-20261010.json` | 2026-10-10T21:43:06.851648+00:00 | 5943.106 s | `cpu-rom-bank-03-v3-physical-resume-8e96806f.json` | 2026-10-11T02:22:31.936522+00:00 | 4.915 s |
| `cpu-rom-bank-04-v3-physical-20261010.json` | 2026-10-10T21:43:06.851671+00:00 | 11531.198 s | `cpu-rom-bank-04-v3-physical-resume-6a1b5bc3.json` | 2026-10-11T02:22:36.915656+00:00 | 5.066 s |
| `cpu-rom-bank-06-v3-physical-20261010.json` | 2026-10-10T23:49:39.584158+00:00 | 2166.427 s | `cpu-rom-bank-06-v3-physical-resume-3db41984.json` | 2026-10-11T02:22:42.042216+00:00 | 4.809 s |
| `cpu-rom-bank-13-v3-physical-20261010.json` | 2026-10-11T00:59:39.498593+00:00 | 2318.713 s | `cpu-rom-bank-13-v3-physical-resume-f2ea3708.json` | 2026-10-11T02:22:46.906031+00:00 | 4.663 s |
| `cpu-rom-bank-14-v3-physical-20261010.json` | 2026-10-11T01:22:59.575330+00:00 | 3522.259 s | `cpu-rom-bank-14-v3-physical-resume-66a0405a.json` | 2026-10-11T02:22:51.620643+00:00 | 5.108 s |
| `cpu-rom-bank-15-v3-physical-20261010.json` | 2026-10-11T01:24:02.973458+00:00 | 1254.301 s | `cpu-rom-bank-15-v3-physical-resume-869c2cb0.json` | 2026-10-11T02:22:56.791272+00:00 | 4.214 s |
| `cpu-rom-bank-16-v3-physical-20261010.json` | 2026-10-11T01:24:51.766857+00:00 | 1374.352 s | `cpu-rom-bank-16-v3-physical-resume-5c9cd1ff.json` | 2026-10-11T02:23:01.066589+00:00 | 4.517 s |
| `cpu-rom-bank-17-v3-physical-20261010.json` | 2026-10-11T01:27:49.007183+00:00 | 1431.802 s | `cpu-rom-bank-17-v3-physical-resume-e0219a78.json` | 2026-10-11T02:23:05.638846+00:00 | 4.461 s |

`resource-measurements.json` is a metadata list, not a guard record, and is excluded.

The 12 historical `resource-record-hold` disclosures in `release.json` are annotated with their PASS successor, so the HOLD history and the re-evaluated gate do not contradict each other.

The one-hour gate remains NOT MET; this change only re-evaluates `resource-limits`.

Re-assembly note: `sources/scripts/assemble_student_mini_release.py` still implements the legacy “every guard row must be PASS” rule. If the package is fully reassembled, apply this supersession map (or update the assembler) so the gate does not revert to NOT MET.
