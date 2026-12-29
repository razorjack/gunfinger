"""Insert probes at unique anchors of the pinned ordinary fitted path."""


def instrument(files, src):
    def edit(path, old, new, count=1):
        key = src + path + ".rs"
        body, sep, tests = files[key].partition("#[cfg(test)]\nmod tests {")
        if path == "search/lines":
            body, sep, tests = files[key].partition("#[cfg(test)]\npub(super) mod tests {")
        if body.count(old) != count:
            raise ValueError(f"anchor drift: {path} {body.count(old)} {old[:50]}")
        files[key] = body.replace(old, new) + sep + tests

    def after(path, old, new, count=1):
        edit(path, old, old + "\n" + new, count)

    def before(path, old, new, count=1):
        edit(path, old, new + "\n" + old, count)

    for path in ["parallel", "search", "search/lines", "search/refine", "search/chains",
                 "peaks", "spectrogram", "speed", "identify", "plays"]:
        files[src + path + ".rs"] += "\nuse crate::meter::{Gauge, bytes};\n"

    p = "parallel"
    after(p, "pub enum SearchError {", '#[error("temporary capacity refused")] Capacity,')
    after(p, "pub(crate) fn stopped(&self) -> bool {", "if crate::meter::refused() {return true;}")
    after(p, "Err(SearchError::Start(error))", """} else if crate::meter::refused() {
        Err(SearchError::Capacity)""")
    before(p, "let worker = || {", "let request=crate::meter::current();")
    after(p, "let mut done = Vec::new();", 'let mut pending=Gauge::new("pending",0);')
    edit(p, "return done;", "return (done,pending);")
    after(p, "done.push((position, work(&mut scratch, item)));", "pending.set(bytes(&done));")
    edit(p, "done\n        };", "(done,pending)\n        };")
    edit(p, "spawn_scoped(scope, worker)", "spawn_scoped(scope, ||crate::meter::worker(request.as_ref(),worker))")
    after(p, "let mut results = Vec::new();", 'let mut joined=Gauge::new("joined",0);')
    edit(p, "Ok(done) => results.extend(done),", """Ok((done,mut pending)) => {
        results.extend(done);
        pending.set(0);
        joined.set(bytes(&results));
    },""")
    edit(p, "results\n        });", "(results,joined)\n        });")
    edit(p, "let mut results = thread::scope", "let (mut results,_joined) = thread::scope")
    f = "search/lines"
    after(f, "struct WindowHits<'i> {", "fixed:Gauge, lists_size:Gauge, phase_size:Gauge,")
    for name, kind in [("part", "Hit"), ("grouped", "Hit"), ("aligned", "AlignedHit")]:
        edit(f, f"{name}: Vec<{kind}>,", f"{name}: crate::meter::Buffer<{kind}>,")
        edit(f, f"{name}: Vec::new(),", f'{name}: crate::meter::Buffer::new("{name}"),')
    edit(f, "WindowHits {\n            control,", """let ends=vec![0u32; ASSETS_PER_PART + 1];
        WindowHits {
            fixed:Gauge::new("ends",bytes(&ends)+OFFSET_SLOTS+1),
            lists_size:Gauge::new("lists",0), phase_size:Gauge::new("phases",0),
            control,""")
    edit(f, "ends: vec![0; ASSETS_PER_PART + 1],", "ends,")
    edit(f, "fixed:Gauge", "_fixed:Gauge", 2)
    after(f, "self.lists.push((postings, anchor));", "self.lists_size.set(bytes(&self.lists));")
    before(f, "self.part.extend(", """assert!(self.part.len()+chunk.len()<=5_000_000);
        if !self.part.add(chunk.len(), |v| {""")
    edit(f, "self.part.extend(", "v.extend(")
    edit(f, "                );\n            }\n            *postings = rest;",
         "                );}) {return;}\n            }\n            *postings = rest;")
    edit(f, "if self.grouped.len() < self.part.len() {\n            self.grouped.resize(self.part.len(), self.part[0]);",
         """if self.grouped.len()<self.part.len() && !self.grouped.add(self.part.len()-self.grouped.len(),|v| {v.resize(self.part.len(),self.part[0]);}) {return;""")
    after(f, "self.group_part(first);", 'crate::meter::mark("batch",self.part.len(),self.grouped.len());')
    edit(f, "self.aligned.extend(same_asset.iter().map", "if !self.aligned.add(same_asset.len(),|v| {v.extend(same_asset.iter().map")
    edit(f, "}));\n                self.aligned", """}));}) {return Vec::new();}
        crate::meter::mark("asset",asset,self.aligned.len());
        self.aligned""")
    after(f, "self.lists.clear();", """let sample=bytes(&self.lists)+bytes(&self.ends)+self.part.capacity_bytes()
        +self.grouped.capacity_bytes()+self.aligned.capacity_bytes();
        crate::meter::mark("window",sample,bytes(&lines));""")
    edit(f, "let mut candidates = Vec::new();", 'let mut candidates=crate::meter::Buffer::new("candidates");')
    edit(f, "if end - start >= MIN_LINE_HITS {\n            candidates.push(start..end);", "if end-start>=MIN_LINE_HITS && !candidates.add(1,|v|v.push(start..end)) {return Vec::new();")
    before(f, "candidates.sort_by(", 'crate::meter::mark("cluster",hits.len(),candidates.len());')
    edit(f, "for candidate in candidates {", "for candidate in candidates.iter().cloned() {")
    after(f, "hits.phases.find(&points);", """hits.phase_size.set(bytes(&hits.phases.of_points));
    let _points=Gauge::new("points",bytes(&points));""")
    before(f, "let lines = in_windows(", 'crate::meter::mark("rung",*block as usize,rung);')
    after("search", "struct KeyLockPeaks {", "    payload:Option<Gauge>,")
    after("search", "                            frames.clone(),\n                        );",
          'cached.payload=Some(Gauge::new("cache",bytes(&cached.peaks)));')
    # Keep each completed rung payload live until that rung is consumed.
    edit(f, "rungs: Vec<Option<Vec<Line>>>", "rungs: Vec<Option<(Vec<Line>,Gauge)>>")
    edit(f, "vec![None; ladder.len()]", "(0..ladder.len()).map(|_|None).collect()")
    edit(f, "block.rungs[rung] = Some(lines);", """let payload=Gauge::new("rungs",bytes(&lines));
        block.rungs[rung] = Some((lines,payload));""")
    edit(f, "rungs.iter().flatten().map(Vec::len)", "rungs.iter().flatten().map(|(v,_)|v.len())")
    edit(f, "for rung in rungs.into_iter().flatten() {", """let combine=Gauge::new("combine",bytes(&lines));
        for (rung,_payload) in rungs.into_iter().flatten() {""")
    edit(f, "let kept = distinct(control, lines);\n                    lock(&merged).extend(kept);",
         """let kept = distinct(control, lines);
         drop(combine);
         let _kept=Gauge::new("kept",bytes(&kept));
         let mut dest=lock(&merged);
         dest.0.extend(kept);
         let n=bytes(&dest.0);
         dest.1.set(n);""")
    edit(f, "let merged = Mutex::new(Vec::new());", """let merged = Mutex::new((Vec::new(),Gauge::new("merged",0)));
        let _schedule=Gauge::new("schedule",bytes(&work)+bytes(&groups)+bytes(&unmerged)
            +unmerged.iter().map(|m| bytes(&lock(m).rungs)).sum::<usize>());""")
    edit(f, "let mut lines = merged.into_inner()", "let (mut lines,_merged) = merged.into_inner()")
    after(f, "let mut kept: Vec<Line> = Vec::new();", 'let mut output=Gauge::new("distinct",0);')
    after(f, "kept.push(line);", "output.set(bytes(&kept));")
    after(f, "let mut lines = Vec::new();\n    let mut window = windows.start;", 'let mut current=Gauge::new("building",0);')
    after(f, "lines.extend(hits.lines(window, rung, &points));", "current.set(bytes(&lines));", 2)
    before(f, "for first in (0..self.assets).step_by(ASSETS_PER_PART) {", 'let mut local=Gauge::new("local",0);')
    after(f, "                        rung,\n                    ));", "local.set(bytes(&lines));")
    f = "search/refine"
    edit(f, ") -> Vec<Hit> {\n        let Candidate", ") -> crate::meter::Buffer<Hit> {\n        let Candidate")
    edit("search/refine/fit", "hits: Vec<Hit>,", "hits: crate::meter::Buffer<Hit>,")
    edit(f, "let mut hits = Vec::new();", """let _points=Gauge::new("fit_points",bytes(&points));
    let mut hits=crate::meter::Buffer::new("fit");
    let mut visits=0usize;""")
    edit(f, "return Vec::new();", "return crate::meter::Buffer::new(\"fit\");", 2)
    after(f, "for posting in postings {", "visits+=1; assert!(visits<=20_000_000);")
    edit(f, "hits.push(Hit {", "assert!(hits.len()<5_000_000); if !hits.add(1,|v| {v.push(Hit {")
    edit(f, "                            query_frame,\n                        });",
         """query_frame, });}) {return crate::meter::Buffer::new("fit");}""")
    before(f, "        hits\n    }\n}", """crate::meter::mark("visits",detection.asset.0 as usize,visits);
        crate::meter::mark("accepted",detection.asset.0 as usize,hits.len());""")
    after(f, "let measured = measure(&mut hits, fitted);",
          'let _measured=Gauge::new("measures",bytes(&measured)+bytes(&near));')
    after(f, "let chain: Vec<&Line> = chained.lines.iter().map(|&line| &lines[line]).collect();",
          'let _chain=Gauge::new("references",bytes(&chain));')
    before(f, "let refined = search.control.map(", """let _first=Gauge::new("chains",bytes(&chained)+chained.iter().map(|c|bytes(&c.lines)).sum::<usize>());""")
    before(f, "    chained\n        .into_iter()", 'let _refined=Gauge::new("refined",bytes(&refined));')
    f = "search/chains"
    after(f, "let mut taken = vec![false; same_asset.len()];", """
        let _link=Gauge::new("links",bytes(&score)+bytes(&previous)+bytes(&taken)+bytes(&ends));""")
    after(f, "let mut first_of_asset = 0;", 'let mut out=Gauge::new("link_output",0); let mut indexes_bytes=0;')
    before(f, "detections.push(Chained {", """indexes_bytes+=bytes(&indexes);
        crate::meter::mark("chain",same_asset[0].asset.0 as usize,indexes.len());""")
    after(f, "lines: indexes,\n                });", "out.set(bytes(&detections)+indexes_bytes);")
    after("search", "let lines = lines::on_ladder(self, query, progress);",
          'let _lines=Gauge::new("lines",bytes(&lines));')
    after("search", "let first = self.first_pass(Query::Samples(samples), progress);",
          'let _lines=Gauge::new("lines",bytes(&first.lines));')
    after("search", "let mut kept: Vec<Chained> = Vec::new();", """
    let _input=Gauge::new("suppress_in",bytes(&detections)+detections.iter().map(|c|bytes(&c.lines)).sum::<usize>());
    let mut output=Gauge::new("suppress_out",0);""")
    after("search", "if !overlaps_stronger {\n            kept.push(chained);", "output.set(bytes(&kept));")
    edit("speed", "extract_until(control, signal, &scaled, frames)\n        .iter()", """
    let peaks=extract_until(control,signal,&scaled,frames);
    let _peaks=Gauge::new("peaks",bytes(&peaks));
    let points:Vec<Point>=peaks.iter()""",2)
    edit("speed","        .collect()\n}", """        .collect();
    let _points=Gauge::new("converting",bytes(&points));
    points
}""",2)
    after("peaks", "let mut picker = PeakPicker::new(profile, first, frames);",
          """let _ring=Gauge::new("ring",bytes(&picker.rows)+picker.rows.iter().map(bytes).sum::<usize>()
          +bytes(&picker.candidates)+bytes(&picker.silence)+bytes(&picker.passes));""")
    after("peaks","    peaks: Vec<Peak>,", "    growing:Gauge,")
    after("peaks","            peaks: Vec::new(),", '            growing:Gauge::new("extract",0),')
    after("peaks","                magnitude: quantise(level, MAGNITUDE_STEPS_PER_DB),\n            });",
          "self.growing.set(bytes(&self.peaks));")
    after("spectrogram","let mut powers = vec![0.0; spectrum.len()];",
          """let _fft=Gauge::new("fft",bytes(&window)+bytes(&frame)+bytes(&spectrum)+bytes(&scratch)+bytes(&powers));""")
    files[src+"index.rs"] += "\nuse crate::meter::bytes;\n"
    after("index","impl Index {", """pub fn resident_capacity(&self)->usize {
        bytes(&self.assets)+bytes(&self.offsets)+bytes(&self.postings)+self.assets.iter().map(|a|a.path.capacity()).sum::<usize>()
    }""")
    after("plays","impl Play {", "pub(crate) fn payload(&self)->usize {bytes(&self.segments)}")
    before("plays","segments.sort_by(|a, b| {", 'let _refs=Gauge::new("segment_refs",bytes(&segments));')
    before("plays","plays.sort_by(|a, b|", 'let _groups=Gauge::new("groups",bytes(&plays)+plays.iter().map(Play::payload).sum::<usize>());')
    before("plays","let mut merged: Vec<SameAudio> = Vec::new();", """
        let _plays=Gauge::new("plays",bytes(&plays));
        let mut segments=Gauge::new("segments",plays.iter().map(Play::payload).sum());
        let mut groups=Gauge::new("grouped_plays",0);
        let mut remaining=plays.iter().map(Play::payload).sum::<usize>();""")
    edit("plays","Some(kept) => kept.also.push(play.asset),", """Some(kept) => {
        kept.also.push(play.asset);
        remaining-=play.payload();
    },""")
    after("plays","                also: Vec::new(),\n            }),\n        }",
          """segments.set(remaining);
        groups.set(bytes(&merged)+merged.iter().map(|g| bytes(&g.also)).sum::<usize>());""")
    after("identify", "let first = search.mono(samples, progress);",
          'crate::meter::mark("first",first.len(),bytes(&first));')
    before("identify","let search = Search {", """let _rungs=Gauge::new("ladder",bytes(&rungs));
        crate::meter::mark("index",self.index.resident_capacity(),size_of_val(samples));""")
    before("identify", "recovery.mono(&samples[range], |_, _| {})", 'crate::meter::mark("recovery",range.start,range.end);')
    before("identify","let plays = plays::group_with(&control, &detections);", """
        crate::meter::capture(&detections);
        let _detections=Gauge::new("detections",bytes(&detections));""")
    edit("identify","control.finish(Identification {","let answer=Identification {")
    edit("identify","settings: self.method.settings(mode),\n        })", """settings: self.method.settings(mode),
        };
        let s=&answer.settings;
        let _answer=Gauge::new("answer",bytes(&answer.plays)+bytes(&answer.stretches)+bytes(&answer.sample_ranges)
            +answer.plays.iter().map(|p| p.play.payload()+bytes(&p.also)).sum::<usize>()
            +s.profile.capacity()+s.hashes.capacity()+s.matching.capacity()+s.confidence.capacity()
            +s.key_lock_over_gaps.as_ref().map_or(0,String::capacity));
        control.finish(answer)""")
    files[src+"parallel.rs"] += """
#[cfg(test)]
mod refusal_tests {
    use super::*;
    use crate::meter::{Request,Buffer};
    #[test]
    fn joined_failures_take_precedence_over_a_racing_stop() {
        for failed in [false,true] {
            let r=Request::new(Some(0),false);
            r.run(|| {
                let cancel=Cancellation::default();
                let control=SearchControl::new(&cancel);
                thread::scope(|s| {
                    s.spawn(||crate::meter::worker(Some(&r),||{
                        let mut v=Buffer::<u64>::new("part");
                        assert!(!v.add(1,|b|b.push(1)));
                    }));
                    cancel.cancel();
                    if failed {assert!(control.failure.set(io::Error::other("start")).is_ok());}
                });
                let answer=control.finish(42);
                if failed {assert!(matches!(answer,Err(SearchError::Start(_))));}
                else {assert!(matches!(answer,Err(SearchError::Capacity)));}
            });
        }
    }
}
"""
