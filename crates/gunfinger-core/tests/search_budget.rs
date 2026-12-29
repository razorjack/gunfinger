use std::sync::atomic::{AtomicUsize, Ordering};

use gunfinger_core::identify::{Cancellation, Method, Mode, PreparedIndex, SearchError};
use gunfinger_core::index::Index;
use gunfinger_core::library::{Asset, Timestamp};
use gunfinger_core::peaks::extract_peaks;
use gunfinger_core::profile::Profile;
use gunfinger_core::store::{PeakRecord, RecordHeader};

#[test]
fn a_long_fit_can_refuse_after_discovery_and_retry_on_the_same_index() {
    // Discovery holds one window of hits. The fitted vector spans the play.
    let profile = Profile::CURRENT;
    let mut state = 235_u32;
    let samples: Vec<_> = (0..90 * profile.sample_rate)
        .map(|_| {
            state = state.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
            (state >> 8) as f32 / 8_388_608.0 - 1.0
        })
        .collect();
    let record = PeakRecord {
        header: RecordHeader {
            profile: profile.id(),
            source: Asset {
                path: "noise".into(),
                size: 0,
                modified: Timestamp {
                    seconds: 0,
                    nanos: 0,
                },
            },
            duration_seconds: 90.,
        },
        peaks: extract_peaks(&samples, &profile),
    };
    let index = PreparedIndex::new(Index::build(&[record]).unwrap(), Method::Fitted);
    let cancel = Cancellation::default();
    let mode = Mode::Turntable;
    let parts = AtomicUsize::new(0);
    let denied =
        index.identify_with_budget(&samples, mode, 1, &cancel, 128 * 1024, |done, total| {
            assert_eq!(done, parts.fetch_add(1, Ordering::Relaxed) + 1);
            assert_eq!(total, mode.rungs().len());
        });
    assert_eq!(parts.into_inner(), mode.rungs().len());
    assert!(matches!(denied, Err(SearchError::Buffer("fitted hits"))));

    let expected = index.identify(&samples, mode, 1, |_, _| {}).unwrap();
    assert_eq!(expected.plays.len(), 1);
    let retry = index
        .identify_with_budget(&samples, mode, 1, &cancel, 1 << 20, |_, _| {})
        .unwrap();
    assert_eq!(retry.plays, expected.plays);
    assert_eq!(retry.settings, expected.settings);
    assert_eq!(retry.stretches, expected.stretches);
    assert_eq!(retry.sample_ranges, expected.sample_ranges);
}
