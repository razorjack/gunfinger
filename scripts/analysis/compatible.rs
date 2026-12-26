
// Included only in the isolated 1280 copy of search::chains.
fn best_pair(lines: &[Line]) -> Option<(&Line, &Line)> {
    let rules = super::Matcher::Fitted.options().links;
    let mut best = None;
    let mut score = 0;
    for (i, a) in lines.iter().enumerate() {
        for b in &lines[i + 1..] {
            if b.window - a.window > MAX_GAP_WINDOWS + 1 {
                break;
            }
            let sum = u64::from(a.hits) + u64::from(b.hits);
            if sum > score && links(a, b, rules) {
                best = Some((a, b));
                score = sum;
            }
        }
    }
    best
}

pub(super) fn compatible(mut raw: Vec<Line>, mut kept: Vec<Line>) -> Vec<Line> {
    use std::cmp::Reverse;
    raw.sort_by_key(|l| (l.asset, l.window, Reverse(l.hits)));
    let mut groups = kept.chunk_by(|a, b| a.asset == b.asset);
    let mut additions = Vec::new();
    for lines in raw.chunk_by(|a, b| a.asset == b.asset) {
        let Some(winners) = groups.next() else {
            panic!("distinct lost an asset");
        };
        assert_eq!(lines[0].asset, winners[0].asset);
        if lines.len() == winners.len() || best_pair(winners).is_some() {
            continue;
        }
        if let Some((a, b)) = best_pair(lines) {
            for endpoint in [a, b] {
                if !winners.contains(endpoint) {
                    additions.push(endpoint.clone());
                }
            }
        }
    }
    assert!(groups.next().is_none());
    kept.extend(additions);
    // Keep winner order, even when a restored line has more hits than another winner.
    kept.sort_by_key(|l| (l.asset, l.window));
    kept
}
