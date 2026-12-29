"""Insert early exits only in the disposable trial tree. Pin each insertion."""
def instrument(files, src, update):
    def edit(path, old, new):
        key = update if path == "update" else src + path + ".rs"
        if files[key].count(old) != 1:
            raise ValueError(f"anchor drift: {path} {old[:40]}")
        files[key] = files[key].replace(old, new)

    def after(path, old, code):
        edit(path, old, old + "\n" + code)

    def guard(path, anchor, unit, action="return Vec::new()"):
        prefix = "gunfinger_core" if path == "update" else "crate"
        after(path, anchor, f"let Some(_unit) = {prefix}::control::enter("
              f"{prefix}::control::Unit::{unit}) else {{ {action}; }};")

    # Retain ordered collection and scoped joins. A failed spawn stops siblings.
    edit("parallel", "let workers: Vec<_> = (0..jobs.clamp(1, items.len().max(1)))\n"
         "            .map(|_| {\n                scope.spawn(|| {", """
        let mut workers = Vec::new();
        for n in 0..jobs.clamp(1, items.len().max(1)) {
            if crate::control::stopped() { break; }
            let run = || crate::control::scoped(request.clone(), || {
                    let _worker = request.as_ref().map(|r| r.meter.working());""")
    # Keep the borrowed context alive until scope exit.
    edit("parallel", "let next = AtomicUsize::new(0);",
         "let request = crate::control::current();\n    let next = AtomicUsize::new(0);")
    after("parallel", "loop {", "if crate::control::stopped() { break; }")
    guard("parallel", "                            break;\n                        };", "Dispatch", "break")
    edit("parallel", "done\n                })\n            })\n            .collect();", """done
            });
            let spawned = if request.as_ref().is_some_and(|r| r.fail_spawn_at == Some(n)) {
                Err(std::io::Error::other("injected spawn failure"))
            } else {
                thread::Builder::new().spawn_scoped(scope, run)
            };
            match spawned {
                Ok(worker) => workers.push(worker),
                Err(_) => {
                    if let Some(r) = &request { r.unavailable(); }
                    break;
                }
            }
        }""")

    guard("spectrogram", "while start + size <= signal.len() {", "Frame", "return")
    guard("hash", "for anchor in 0..points.len() {", "Anchor", "return")
    after("hash", "(anchor + 1..points.len())", ".take_while(|_| !crate::control::stopped())")
    lines = "search/lines"
    after(lines, "self.lists.clear();", """
        if let Some(r) = crate::control::current() {
            r.window(self.lists.capacity() * size_of::<(&[Posting], u32)>()
                + (self.part.capacity() + self.grouped.capacity()) * size_of::<Hit>()
                + self.aligned.capacity() * size_of::<AlignedHit>()
                + self.ends.capacity() * size_of::<u32>());
        }""")
    after(lines, "for rung in rungs.clone() {", "if crate::control::stopped() { return; }")
    after(lines, "let complete = {", "if crate::control::stopped() { return; }")
    guard(lines, "for anchor in first..points.len() {", "Anchor", "return")
    edit(lines, """self.part.extend(
                part.iter()
                    .map(|&posting| Hit::taken(posting, *anchor, phase)),
            );""", """for chunk in part.chunks(256) {
                let Some(_unit) = crate::control::enter(crate::control::Unit::Posting) else { return; };
                self.part.extend(chunk.iter().map(|&p| Hit::taken(p, *anchor, phase)));
            }""")
    for anchor in ["self.take_part(end);", "self.group_part(first);", "for asset in first..end {",
                   "for line in lines {", "for start in 0..hits.len() {"]:
        after(lines, anchor, "if crate::control::stopped() { return Vec::new(); }")
    for anchor in ["for hit in &self.part {", "for &hit in &self.part {"]:
        after(lines, anchor, "if crate::control::stopped() { return; }")
    after(lines, "if !hits.lists.is_empty() {", "if crate::control::stopped() { return Vec::new(); }")
    guard("search/chains", "for current in 0..lines.len() {", "Chain", "break")
    after("search/chains", "let (score, previous) = best_chains(same_asset, rules);",
          "if crate::control::stopped() { return Vec::new(); }")
    guard("search/refine", "let playback = detection.playback;", "Refine", "return None")
    guard("search/refine", "for posting in postings {", "FitPosting", "return")
    after("search/refine", "let mut hits = candidate.hits_near(fitted, candidate.span.clone(), .., SEARCH_FRAMES);",
          "if crate::control::stopped() { return None; }")
    after("plays", "impl Play {", """
        pub fn segment_capacity(&self) -> usize { self.segments.capacity() }""")
    guard("plays", "for segment in segments {", "Group")
    guard("plays", "for play in plays {", "Group")
    edit("plays", """match merged
            .iter_mut()
            .find(|kept| same_segments(&kept.play, &play))""", """let mut matching = None;
        for kept in &mut merged {
            let Some(_comparison) = crate::control::enter(crate::control::Unit::Compare)
                else { return Vec::new(); };
            if same_segments(&kept.play, &play) {
                matching = Some(kept);
                break;
            }
        }
        match matching""")
    after("plays", "a.segments.iter().zip(&b.segments).all(|(a, b)| {",
          "if crate::control::stopped() { return false; }")

    for anchor, name in [("for &(hash, _) in &record.pairs {", "Count"),
                         ("for &(hash, frame) in &record.pairs {", "Fill")]:
        guard("index", anchor, name, "return Err(IndexError::Changed)")
    # On a stop the caller immediately discards the incomplete filling.
    edit("index", "for hash in 1..offsets.len() {", """
        let mut chunk = None;
        for hash in 1..offsets.len() {
            if (hash - 1).is_multiple_of(4096) {
                drop(chunk.take());
                chunk = crate::control::enter(crate::control::Unit::Prefix);
                if chunk.is_none() { break; }
            }""")
    edit("index", "let next_slot = offsets[..offsets.len() - 1].to_vec();", """
        drop(chunk);
        if crate::control::stopped() {
            return Filling { assets, offsets, next_slot: vec![], postings: vec![], filled: 0 };
        }
        let next_slot = offsets[..offsets.len() - 1].to_vec();""")
    after("index", "counting.count(record)?;\n        }\n        let mut filling = counting.into_filling();",
          "if crate::control::stopped() { return Err(IndexError::Changed); }")
    edit("index", "self.offsets.windows(2).map(|pair| pair[1] - pair[0])",
         """self.offsets.windows(2).map_while(|pair| {
             let _unit = crate::control::enter(crate::control::Unit::Rank)?;
             Some(pair[1] - pair[0])
         })""")
    after("index", "let mut values: Vec<u32> = values.filter(|&value| value > 0).collect();",
          "if crate::control::stopped() { return None; }")

    guard("update", "for end in &mut offsets[1..] {", "Compact", "return")
    after("update", "for i in start..limit {", "if gunfinger_core::control::stopped() { return; }")
    after("update", "compact(offsets, postings, &destinations, &mut work);",
          "if gunfinger_core::control::stopped() { return Err(IndexError::Changed); }")
    guard("update", "for h in (0..offsets.len() - 1).rev() {", "Merge", "return Err(IndexError::Changed)")
    after("update", "while new > 0 && incoming[new - 1].0.0 as usize == h {",
          "if gunfinger_core::control::stopped() { return Err(IndexError::Changed); }")
    after("update", "let pairs = HashedRecord::new(record)?.into_pairs();",
          "if gunfinger_core::control::stopped() { return Err(IndexError::Changed); }")

    # The coordinator lends its slot to the scoped group until every join completes.
    after("parallel", "let request = crate::control::current();",
          "let suspended = request.as_ref().map(|r| r.meter.hand_off());")
    edit("parallel", "results.sort_by_key(|(position, _)| *position);", """
        drop(suspended);
        if crate::control::stopped() { return Vec::new(); }
        results.sort_by_key(|(position, _)| *position);""")
    edit(lines, "let mut lines = merged.into_inner().unwrap_or_else(PoisonError::into_inner);",
         """if crate::control::stopped() { return Vec::new(); }
         let mut lines = merged.into_inner().unwrap_or_else(PoisonError::into_inner);""")
    after(lines, "for rung in rungs.into_iter().flatten() {",
          "if crate::control::stopped() { return; }")
    after(lines, "let kept = distinct(lines);", "if crate::control::stopped() { return; }")
    after("search/chains", "for earlier in (0..current).rev() {",
          "if crate::control::stopped() { return (score, previous); }")
    after("search/chains", "for end in ends {",
          "if crate::control::stopped() { return Vec::new(); }")
    after("search/chains", "while let Some(line) = next.filter(|&line| !taken[line]) {",
          "if crate::control::stopped() { return Vec::new(); }")
    empty = "if crate::control::stopped() { return Searched { lines: vec![], chained: vec![] }; }"
    for phase in ["        let mut chained = chains::detections(", "        chained.sort_by_key(|chained|",
                  "refined.sort_by_key(|chained|", "let chained = suppressed(refined,"]:
        edit("search", phase, empty + "\n" + phase)
    after("search", "let first = self.first_pass(Query::Samples(samples), progress);", empty)
    after("search", "fn strongest_per_moment(detections: Vec<Chained>, speed_share: Option<f64>) -> Vec<Chained> {",
          "if crate::control::stopped() { return Vec::new(); }")
    edit("search", "let overlaps_stronger = kept.iter().any(|stronger| {",
         "if crate::control::stopped() { return Vec::new(); }\nlet overlaps_stronger = kept.iter().any(|stronger| {")
    after("search", "let overlaps_stronger = kept.iter().any(|stronger| {",
          "if crate::control::stopped() { return true; }")
    after("search", "let Searched { lines, chained } = search.samples(Signal::Mono(samples), progress);",
          """if crate::control::stopped() {
              return Trace { lines: vec![], detections: vec![], chains: vec![] };
          }""")
    edit("search", ".map(|chained| (chained.detection, chained.lines))",
         ".take_while(|_| !crate::control::stopped()).map(|chained| (chained.detection, chained.lines))")
    edit("search", ".map(|line| WindowLine {",
         ".take_while(|_| !crate::control::stopped()).map(|line| WindowLine {")

    # These vectors grow monotonically over one sample. Observe before drop or transfer.
    def sample(slot, name):
        return f"if let Some(r) = crate::control::current() {{ r.observe({slot}, &{name}); }}"
    edit("peaks", "        self.peaks\n    }", sample(0, "self.peaks") + "\n        self.peaks\n    }")
    after(lines, "\n    hits.phases.find(&points);", sample(1, "points"))
    after("search/refine", ".signal_points(samples.slice(span.clone()), profile);", sample(1, "points"))
    edit("search/refine", "        hits\n    }", sample(2, "hits") + "\n        hits\n    }")
    edit(lines, "lines.sort_by_key(|line| (line.asset, line.window));",
         sample(3, "lines") + "\n        lines.sort_by_key(|line| (line.asset, line.window));")
