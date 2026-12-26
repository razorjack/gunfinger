//! 1300. Export unchanged post-suppression detections and fitted hit coordinates.
#![forbid(unsafe_code)]
use gunfinger_core::confidence::{Evidence, Pass};
use gunfinger_core::decode::{Excerpt, decode};
use gunfinger_core::index::Index;
use gunfinger_core::library::Library;
use gunfinger_core::parallel::map_in_order;
use gunfinger_core::peaks::extract_peaks;
use gunfinger_core::profile::Profile;
use gunfinger_core::search::{Matcher, observed};
use gunfinger_core::speed::{Playback, key_lock_ladder, ladder};
use gunfinger_core::store::{PeakRecord, RecordHeader};
use serde_json::{Value, json};
use std::error::Error;
use std::path::Path;

type Result<T> = std::result::Result<T, Box<dyn Error + Send + Sync>>;
const P: Profile = Profile::CURRENT;

fn run(index: &Index, path: &Path) -> Result<Value> {
    let audio = decode(path, P.sample_rate, Excerpt::default())?.samples;
    let mut rungs = ladder();
    rungs.extend(key_lock_ladder());
    if !audio.iter().all(|v| v.is_finite()) || rungs.len() != 82 {
        return Err("invalid samples or ladder".into());
    }
    let mut rows = Vec::new();
    for (id, d, fit) in observed(index, &audio, &rungs)? {
        let e = d.evidence;
        let plain = Evidence {
            overlapping: None,
            ..e
        };
        if (e.pass == Pass::Fitted) != fit.is_some() || e.overlapping.is_some() != fit.is_some() {
            return Err("missing measurement".into());
        }
        let mut row = json!({"id":id, "file":d.asset.0, "span":[d.start_seconds,d.end_seconds],
            "track":[d.track_start_seconds,d.track_end_seconds],
            "speed":d.speed.0, "locked":d.playback==Playback::KeyLocked,
            "native":[e.hits,e.windows], "L":plain.is_confident(), "B":e.is_confident(),
            "shift":e.overlapping.map_or([0,0],|o|[o.shifted_hits,o.shifted_windows]),
            "union":e.overlapping.map_or([0,0],|o|[o.hits,o.windows])});
        if let Some(f) = fit {
            row["fit"] = json!({"slice":[f.span.start,f.span.end],"pivot":f.pivot,
                "hop":f.rung.hop(&P),"raw":f.raw,"first":f.winners});
        }
        rows.push(row);
    }
    Ok(json!({"n":audio.len(),"detections":rows}))
}
