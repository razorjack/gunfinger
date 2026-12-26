// Appended to the pinned scratch core after 1140's observed_fit and Attempt.
pub struct Measurement {
    pub candidates: Vec<Option<Detection>>,
    pub kept: Vec<usize>,
    pub elapsed: std::time::Duration,
}

pub struct Pair {
    pub attempts: Vec<(usize, Attempt)>,
    pub ordinary: Measurement,
    pub raised: Measurement,
}

pub fn compare(
    index: &Index,
    samples: &[f32],
    raised: &[f32],
    ladder: &[Rung],
    options: Options,
) -> Result<Pair, &'static str> {
    let profile = &Profile::CURRENT;
    let native = super::search_with(index, samples, profile, ladder, 1, options);
    let search = Search {
        index,
        profile,
        ladder,
        jobs: 1,
        options,
    };
    let first = search.first_pass(super::Query::Samples(Signal::Mono(samples)), |_, _| {});
    let measure = |audio: &[f32]| -> Result<_, &'static str> {
        let start = std::time::Instant::now();
        let mut attempts = Vec::new();
        let mut candidates = Vec::new();
        for (id, candidate) in first.chained.iter().enumerate() {
            let d = &candidate.detection;
            if d.evidence.hits < MIN_HITS_TO_REFINE {
                candidates.push(Some(d.clone()));
                continue;
            }
            let chain: Vec<_> = candidate.lines.iter().map(|&i| &first.lines[i]).collect();
            let mut observed = Vec::new();
            let fit = observed_fit(
                &mut observed,
                index,
                Signal::Mono(audio),
                profile,
                d,
                &chain,
                options,
            );
            let [attempt]: [Attempt; 1] = observed.try_into().map_err(|_| "missing attempt")?;
            if attempt.asset != d.asset
                || attempt.span.end > samples.len()
                || attempt.span.is_empty()
            {
                return Err("invalid attempt");
            }
            attempts.push((id, attempt));
            candidates.push(fit);
        }
        let elapsed = start.elapsed();
        // Suppression reads only the detection. Carry the original ordinal through ties.
        let mut found: Vec<_> = candidates
            .iter()
            .enumerate()
            .filter_map(|(id, d)| {
                Some(Chained {
                    detection: d.clone()?,
                    lines: vec![id],
                })
            })
            .collect();
        found.sort_by_key(|c| std::cmp::Reverse(c.detection.evidence.hits));
        let kept = super::suppressed(found, options.second_overlap)
            .into_iter()
            .map(|c| c.lines[0])
            .collect();
        Ok((
            attempts,
            Measurement {
                candidates,
                kept,
                elapsed,
            },
        ))
    };
    let (attempts, ordinary) = measure(samples)?;
    if !ordinary
        .kept
        .iter()
        .map(|&i| ordinary.candidates[i].as_ref())
        .eq(native.iter().map(Some))
    {
        return Err("native evidence differs");
    }
    let (check, raised) = measure(raised)?;
    if attempts != check {
        return Err("attempts changed");
    }
    Ok(Pair {
        attempts,
        ordinary,
        raised,
    })
}
