# Session 226 checks

- Confirmed clean `s226-index-updates` at `ab21f06d`, primary
  `work/s226/ACTIVE` and no earlier progress. Read the filtered startup
  records. Keep ACTIVE for integration.
- Use primary `work/s226` (S) for scratch, temp files, target and logs.
  Initial `python3 -B scripts/analysis/space.py 205 work/s226` passed
  from primary master. Allow 45 GiB scratch, 14 GiB RAM, 120 GiB
  for peers and 40 GiB free. Use cached dependencies only.
- Inspect index construction, search and grouping. Determine which
  storage can survive renumbering and changes in the global cutoff.
- Review method and implementation, run scoped checks, commit 1490
  and record REGISTERED before comparisons. Repeat in locked offline
  release mode. Audit controls and evidence, obtain fresh final review,
  retest, replay and record WORK-DONE.
