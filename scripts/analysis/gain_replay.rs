// Appended inside search::refine only in the scratch build.
#[derive(Debug, PartialEq)]
pub struct Attempt {
    pub asset: crate::index::AssetId,
    pub span: Range<usize>,
    pub rung: Rung,
    pub pivot: [f64; 2],
}

#[derive(Default)]
pub struct Refinements {
    pub fits: Vec<Detection>,
    pub kept: Vec<Detection>,
    pub elapsed: std::time::Duration,
}

pub fn replay(
    index: &Index,
    samples: &[f32],
    ladder: &[Rung],
    options: Options,
    gain: Option<&[f32]>,
) -> Result<(Vec<Attempt>, Refinements, Refinements), &'static str> {
    let profile = &Profile::CURRENT;
    let search = Search {
        index,
        profile,
        ladder,
        jobs: 1,
        options,
    };
    let native = super::search_with(index, samples, profile, ladder, 1, options);
    let first = search.first_pass(super::Query::Samples(Signal::Mono(samples)), |_, _| {});
    let measure_all = |audio: &[f32]| {
        let start = std::time::Instant::now();
        let mut attempts = Vec::new();
        let mut found = Vec::new();
        for candidate in &first.chained {
            let d = &candidate.detection;
            if d.evidence.hits < MIN_HITS_TO_REFINE {
                found.push(d.clone());
                continue;
            }
            let chain: Vec<_> = candidate.lines.iter().map(|&i| &first.lines[i]).collect();
            if let Some(result) = observed_fit(
                &mut attempts,
                index,
                Signal::Mono(audio),
                profile,
                d,
                &chain,
                options,
            ) {
                found.push(result);
            }
        }
        let elapsed = start.elapsed();
        let fits = found
            .iter()
            .filter(|d| d.evidence.pass == Pass::Fitted)
            .cloned()
            .collect();
        (
            attempts,
            Refinements {
                fits,
                kept: super::joined(found, options),
                elapsed,
            },
        )
    };
    let (attempts, base) = measure_all(samples);
    let expected = first
        .chained
        .iter()
        .filter(|c| c.detection.evidence.hits >= MIN_HITS_TO_REFINE)
        .count();
    if base.kept != native || attempts.len() != expected {
        return Err("ordinary replay differs from native search");
    }
    let Some(audio) = gain else {
        return Ok((attempts, base, Refinements::default()));
    };
    let (check, raised) = measure_all(audio);
    if audio.len() != samples.len() || check != attempts {
        return Err("refinement changed alignment or sample range");
    }
    Ok((attempts, base, raised))
}
