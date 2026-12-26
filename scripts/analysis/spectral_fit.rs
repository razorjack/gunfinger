// Appended inside search::refine only in the scratch build.
pub struct Fit {
    pub span: Range<usize>,
    pub rung: Rung,
    pub pivot: [f64; 2],
    pub raw: Vec<[f64; 2]>,
    pub winners: Vec<f64>,
}

pub fn observed(
    index: &Index,
    audio: &[f32],
    ladder: &[Rung],
) -> Result<Vec<(usize, Detection, Option<Fit>)>, &'static str> {
    let profile = &Profile::CURRENT;
    let mut options = super::Matcher::Fitted.options();
    options.window_rule = Some(WindowRule::Shifted);
    let search = Search {
        index,
        profile,
        ladder,
        jobs: 1,
        options,
    };
    let samples = Signal::Mono(audio);
    let first = search.first_pass(super::Query::Samples(samples), |_, _| {});
    let mut captures = Vec::new();
    let mut refined = Vec::new();
    for (id, candidate) in first.chained.into_iter().enumerate() {
        let d = candidate.detection;
        captures.push(None);
        let detection = if d.evidence.hits < MIN_HITS_TO_REFINE {
            d
        } else {
            let chain = candidate
                .lines
                .iter()
                .map(|&i| &first.lines[i])
                .collect::<Vec<_>>();
            let Some(result) = observed_fit(
                &mut captures[id],
                index,
                samples,
                profile,
                &d,
                &chain,
                options,
            ) else {
                continue;
            };
            result
        };
        // Suppression only consults detections. Preserve the ordinal even on exact ties.
        refined.push(Chained {
            detection,
            lines: vec![id],
        });
    }
    refined.sort_by_key(|c| std::cmp::Reverse(c.detection.evidence.hits));
    let kept = super::suppressed(refined, options.second_overlap);
    let expected = super::search_with(index, audio, profile, ladder, 1, options);
    if !kept.iter().map(|c| &c.detection).eq(expected.iter()) {
        return Err("native replay changed");
    }
    Ok(kept
        .into_iter()
        .map(|c| {
            let id = c.lines[0];
            (id, c.detection, captures[id].take())
        })
        .collect())
}
