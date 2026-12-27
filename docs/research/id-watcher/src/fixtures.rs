use gunfinger_core::{
    library::{Asset, Timestamp},
    peaks::extract_peaks,
    profile::Profile,
    store::{PeakRecord, RecordHeader},
};

pub const RATE: usize = 8000;

pub const CASES: [&str; 11] = [
    "single", "covered", "blend", "short", "edges", "split", "copies", "version", "negative",
    "old-loop", "new-loop",
];

pub struct Fixture {
    pub mix: Vec<f32>,
    pub old: Vec<PeakRecord>,
    pub added: Vec<PeakRecord>,
}

// Independent broadband noise, with exact copies and a shared interior.
fn noise(mut state: u32, seconds: usize) -> Vec<f32> {
    (0..seconds * RATE)
        .map(|_| {
            state = state.wrapping_mul(22695477).wrapping_add(1);
            f32::from((state >> 16) as i16) / 65536.
        })
        .collect()
}

fn repeated(seed: u32) -> Vec<f32> {
    noise(seed, 4)[..25600].repeat(20)
}

fn record(key: &str, data: &[f32]) -> PeakRecord {
    let profile = Profile::CURRENT;
    PeakRecord {
        header: RecordHeader {
            profile: profile.id(),
            source: Asset {
                path: key.into(),
                size: (data.len() * 4) as u64,
                modified: Timestamp {
                    seconds: 0,
                    nanos: 0,
                },
            },
            duration_seconds: data.len() as f64 / RATE as f64,
        },
        peaks: extract_peaks(data, &profile),
    }
}

// Where two sources overlap, alternate them each second. Both retain
// uninterrupted noise bursts, with no clipping or musical material.
fn place(mix: &mut [f32], at: usize, source: &[f32], start: usize, length: usize, blend: bool) {
    for s in 0..length {
        if !blend || s % 2 == 0 {
            mix[(at + s) * RATE..(at + s + 1) * RATE]
                .copy_from_slice(&source[(start + s) * RATE..(start + s + 1) * RATE]);
        }
    }
}

pub fn make(seed: u32, case: &str) -> Fixture {
    let m = if case == "old-loop" {
        repeated(seed)
    } else {
        noise(seed, 200)
    };
    let n = noise(seed + 1, 200);
    let a = if case == "new-loop" {
        repeated(seed + 2)
    } else {
        noise(seed + 2, 100)
    };
    let mut c = noise(seed + 3, 100);
    c[20 * RATE..58 * RATE].copy_from_slice(&a[20 * RATE..58 * RATE]);
    let z = noise(seed + 4, if case == "old-loop" { 500 } else { 100 });
    let old = vec![record("m", &m), record("n", &n)];
    let added = match case {
        "single" | "covered" | "blend" | "short" | "new-loop" => vec![record("a", &a)],
        "version" => vec![record("c", &c), record("z", &z)],
        "negative" => vec![record("z", &z)],
        "old-loop" => vec![record("d", &m), record("z", &z)],
        _ => vec![
            record("a", &a),
            record("b", &a),
            record("c", &c),
            record("d", &m),
            record("z", &z),
        ],
    };
    let mut mix = noise(
        seed + 5,
        match case {
            "covered" | "blend" => 96,
            "short" => 108,
            "split" => 164,
            "old-loop" | "new-loop" => 64,
            _ => 144,
        },
    );
    match case {
        "blend" => {
            place(&mut mix, 0, &m, 0, 96, false);
            for (i, sample) in mix[20 * RATE..76 * RATE].iter_mut().enumerate() {
                let (old_gain, new_gain) = if (i / RATE).is_multiple_of(2) {
                    (0.25, 1.)
                } else {
                    (1., 0.25)
                };
                *sample = *sample * old_gain + a[8 * RATE + i] * new_gain;
            }
        }
        "covered" => {
            place(&mut mix, 0, &m, 0, 96, false);
            place(&mut mix, 20, &a, 8, 56, true);
        }
        "short" => {
            place(&mut mix, 0, &m, 0, 36, false);
            place(&mut mix, 36, &a, 8, 36, false);
            place(&mut mix, 72, &n, 0, 36, false);
        }
        "edges" => {
            place(&mut mix, 32, &a, 4, 80, false);
            place(&mut mix, 0, &m, 0, 32, false);
            place(&mut mix, 32, &m, 32, 14, true);
            place(&mut mix, 98, &n, 0, 14, true);
            place(&mut mix, 112, &n, 14, 32, false);
        }
        "split" => {
            place(&mut mix, 4, &a, 8, 52, false);
            place(&mut mix, 60, &m, 0, 44, false);
            place(&mut mix, 108, &a, 8, 52, false);
        }
        "old-loop" => mix.copy_from_slice(&m),
        "new-loop" => mix.copy_from_slice(&a),
        _ => {
            place(&mut mix, 0, &m, 0, 40, false);
            place(&mut mix, 104, &n, 0, 40, false);
            if case != "negative" {
                place(&mut mix, 44, &a, 8, 56, false);
            }
        }
    }
    Fixture { mix, old, added }
}
