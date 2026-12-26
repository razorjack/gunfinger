
#[cfg(test)]
mod compatible_tests {
    use super::super::chains::compatible;
    use super::{AssetId, Line, Playback, distinct, tests::line};

    fn select(raw: &[Line]) -> Vec<Line> {
        compatible(raw.to_vec(), distinct(raw.to_vec()))
    }

    fn at(window: u32, speed: f64, hits: u32) -> Line {
        let centre = 625.0 * f64::from(window) + 300.0;
        line(window, speed, (1.04 - speed) * centre, hits)
    }

    #[test]
    fn illustration_1272() {
        let mut b = line(1, 1.004, -3.6, 11);
        b.first = 700.0;
        b.last = 1100.0;
        let mut other = b.clone();
        other.offset = 0.0;
        other.speed = 1.0;
        other.hits = 10;
        let a = line(0, 0.996, 1.2, 11);
        let raw = [a.clone(), line(0, 1.0, 0.0, 10), b.clone(), other.clone()];
        assert_eq!(select(&raw), [a, b, other]);
    }

    #[test]
    fn both_ends_and_ladder_order() {
        let a = at(0, 1.028, 15);
        let b = at(1, 1.052, 17);
        let c = at(0, 1.04, 11);
        let d = at(1, 1.04, 10);
        let mut tied = c.clone();
        tied.playback = Playback::KeyLocked;
        let raw = [c.clone(), a.clone(), b.clone(), tied, d.clone()];
        for _ in 0..10 {
            assert_eq!(select(&raw), [a.clone(), c.clone(), b.clone(), d.clone()]);
        }
    }

    #[test]
    fn strongest_pair_and_stable_winners() {
        let a = at(0, 1.032, 20);
        let b = at(1, 1.048, 17);
        let c = at(0, 1.048, 16);
        let d = at(1, 1.032, 9);
        let mut other = at(0, 1.04, 4);
        other.offset += 100.0;
        assert_eq!(
            select(&[a.clone(), b.clone(), c.clone(), d, other.clone()]),
            [a, other, c, b]
        );
    }

    #[test]
    fn any_existing_link_protects_the_file() {
        let raw = [
            at(0, 1.028, 20),
            at(0, 1.04, 14),
            at(1, 1.04, 18),
            at(2, 1.04, 5),
        ];
        assert_eq!(select(&raw), distinct(raw.to_vec()));
    }

    #[test]
    fn rejected_pairs() {
        let mut late = at(1, 1.04, 10);
        late.offset += 8.0;
        let mut other = at(1, 1.04, 10);
        other.asset = AssetId(1);
        for b in [
            at(0, 1.04, 10),
            at(1, 1.048, 10),
            at(2, 1.04, 9),
            at(4, 1.04, 10),
            late,
            other,
        ] {
            let raw = [at(0, 1.028, 20), at(0, 1.04, 10), b];
            assert_eq!(select(&raw), distinct(raw.to_vec()));
        }
        assert!(select(&[]).is_empty());
    }

    #[test]
    fn gap_at_limit_and_mixed_playback() {
        let mut b = at(3, 1.044, 10);
        b.playback = Playback::KeyLocked;
        assert_eq!(select(&[at(0, 1.028, 20), at(0, 1.04, 10), b]).len(), 3);
    }
}
