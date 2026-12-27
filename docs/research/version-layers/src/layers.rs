use realfft::RealFftPlanner;
use serde::Serialize;

pub const RATE: usize = 8000;
const FRAME: usize = 512;
const BANDS: usize = 32;
const LAG: usize = 640;
type Spectrum = [f64; BANDS];

pub struct Patch {
    lag: i32,
    wave: f64,
    query: Vec<Spectrum>,
    reference: Vec<Spectrum>,
}

#[derive(Default, Serialize)]
pub struct Counts {
    pub active: usize,
    pub shared: usize,
    pub query: usize,
    pub reference: usize,
    pub query_anchored: usize,
    pub reference_anchored: usize,
    pub reference_mid: usize,
}

#[derive(Serialize)]
pub struct Block {
    lag_ms: f64,
    wave: f64,
    dynamics: f64,
    raw: Counts,
    adjusted: Counts,
}

fn cosine(dot: f64, x: f64, y: f64) -> f64 {
    dot / (x * y).sqrt().max(1e-20)
}

// Compare the first differences so a nearly sinusoidal bass line has less
// influence on the lag. Every trial sees the same query samples.
fn alignment(x: &[f32], y: &[f32], refine: bool) -> (i32, f64) {
    let offsets = if refine { 0..=2 * LAG } else { LAG..=LAG };
    let mut best = (0, 0.0);
    for offset in offsets {
        let (mut dot, mut xx, mut yy) = (0., 0., 0.);
        for i in (1..RATE - 2 * LAG).step_by(4) {
            let a = f64::from(x[LAG + i] - x[LAG + i - 1]);
            let b = f64::from(y[offset + i] - y[offset + i - 1]);
            dot += a * b;
            xx += a * a;
            yy += b * b;
        }
        let score = cosine(dot, xx, yy).abs();
        if score > best.1 {
            best = (offset as i32 - LAG as i32, score);
        }
    }
    best
}

fn spectra(samples: &[f32]) -> Result<Vec<Spectrum>, String> {
    let fft = RealFftPlanner::<f64>::new().plan_fft_forward(FRAME);
    let mut input = fft.make_input_vec();
    let mut output = fft.make_output_vec();
    let mut scratch = fft.make_scratch_vec();
    let window: Vec<_> = (0..FRAME)
        .map(|i| 0.5 - 0.5 * (std::f64::consts::TAU * i as f64 / FRAME as f64).cos())
        .collect();
    samples
        .windows(FRAME)
        .step_by(128)
        .map(|frame| {
            for i in 0..FRAME {
                input[i] = f64::from(frame[i]) * window[i];
            }
            fft.process_with_scratch(&mut input, &mut output, &mut scratch)
                .map_err(|e| e.to_string())?;
            // 7 bins per band, centres 46.875 through 3531.25 Hz.
            Ok(std::array::from_fn(|b| {
                let start = 3 + 7 * b;
                let power: f64 = output[start..start + 7].iter().map(|z| z.norm_sqr()).sum();
                10. * power.max(1e-12).log10()
            }))
        })
        .collect()
}

pub fn patch(x: &[f32], y: &[f32], refine: bool) -> Result<Patch, String> {
    if x.len() != RATE || y.len() != RATE {
        return Err("need one second on both sides".into());
    }
    let (lag, wave) = alignment(x, y, refine);
    let start = (LAG as i32 + lag) as usize;
    let query = spectra(&x[LAG..RATE - LAG])?;
    let reference = spectra(&y[start..start + RATE - 2 * LAG])?;
    Ok(Patch {
        lag,
        wave,
        query,
        reference,
    })
}

fn percentile(mut values: Vec<f64>, percent: usize) -> f64 {
    values.sort_unstable_by(f64::total_cmp);
    values[values.len() * percent / 100]
}

fn median_offset(patches: &[Patch]) -> Spectrum {
    std::array::from_fn(|b| {
        percentile(
            patches
                .iter()
                .flat_map(|p| p.query.iter().zip(&p.reference))
                .map(|(x, y)| y[b] - x[b])
                .collect(),
            50,
        )
    })
}

fn dynamics(p: &Patch) -> (f64, [bool; BANDS]) {
    let mut anchor = [false; BANDS];
    let (mut sum, mut n) = (0., 0);
    let len = p.query.len() as f64;
    for (b, ok) in anchor.iter_mut().enumerate() {
        let mx = p.query.iter().map(|x| x[b]).sum::<f64>() / len;
        let my = p.reference.iter().map(|y| y[b]).sum::<f64>() / len;
        let (mut dot, mut xx, mut yy) = (0., 0., 0.);
        for (x, y) in p.query.iter().zip(&p.reference) {
            let (dx, dy) = (x[b] - mx, y[b] - my);
            dot += dx * dy;
            xx += dx * dx;
            yy += dy * dy;
        }
        let r = cosine(dot, xx, yy);
        sum += r;
        n += 1;
        *ok = r >= 0.6 && xx.min(yy) >= 9. * len;
    }
    (sum / f64::from(n), anchor)
}

fn count(p: &Patch, offset: &Spectrum, floor: f64, anchors: &[bool; BANDS]) -> Counts {
    let mut c = Counts::default();
    for (x, y) in p.query.iter().zip(&p.reference) {
        for b in 0..BANDS {
            let adjusted = y[b] - offset[b];
            if x[b].max(adjusted) < floor {
                continue;
            }
            c.active += 1;
            let diff = adjusted - x[b];
            let anchored = (4 * (b / 4)..4 * (b / 4) + 4).any(|k| {
                k != b && anchors[k] && x[k] >= floor && (y[k] - offset[k] - x[k]).abs() <= 3.
            });
            if diff.abs() <= 3. {
                c.shared += 1;
            }
            if diff >= 10. {
                c.reference += 1;
                c.reference_anchored += usize::from(anchored);
                c.reference_mid += usize::from(anchored && (3..=26).contains(&b));
            }
            if diff <= -10. {
                c.query += 1;
                c.query_anchored += usize::from(anchored);
            }
        }
    }
    c
}

pub fn measure(patches: &[Patch]) -> Result<(Spectrum, Vec<Block>), String> {
    if patches.is_empty() {
        return Err("no comparable blocks".into());
    }
    let offset = median_offset(patches);
    let gain = percentile(offset.to_vec(), 50);
    let maximum = patches
        .iter()
        .flat_map(|p| p.query.iter())
        .map(|x| x.iter().copied().fold(f64::NEG_INFINITY, f64::max))
        .collect();
    let floor = (percentile(maximum, 95) - 35.).max(-80.);
    let blocks = patches
        .iter()
        .map(|p| {
            let (dynamics, anchors) = dynamics(p);
            Block {
                lag_ms: f64::from(p.lag) / 8.,
                wave: p.wave,
                dynamics,
                raw: count(p, &[gain; BANDS], floor, &anchors),
                adjusted: count(p, &offset, floor, &anchors),
            }
        })
        .collect();
    Ok((offset, blocks))
}

#[cfg(test)]
mod tests {
    use super::*;
    fn noise() -> Vec<f32> {
        let mut state = 17u32;
        (0..RATE)
            .map(|_| {
                state = state.wrapping_mul(1664525).wrapping_add(1013904223);
                (state as i32) as f32 / i32::MAX as f32
            })
            .collect()
    }
    #[test]
    fn polarity_and_lag() {
        let x = noise();
        let mut y: Vec<_> = x.iter().map(|v| -*v).collect();
        y.rotate_right(453);
        assert_eq!(alignment(&x, &y, true).0, 453);
        assert!(alignment(&x, &y, false).1 < 0.2);
        y.rotate_left(906);
        assert_eq!(alignment(&x, &y, true).0, -453);
    }
    #[test]
    fn gain_and_silence() {
        let x = noise();
        let y: Vec<_> = x.iter().map(|v| *v * 0.25).collect();
        let (offset, b) = measure(&[patch(&x, &y, true).unwrap()]).unwrap();
        assert!((offset[0] + 12.0412).abs() < 0.001);
        assert_eq!(b[0].adjusted.shared, b[0].adjusted.active);
        let z = vec![0.; RATE];
        let (_, b) = measure(&[patch(&z, &z, true).unwrap()]).unwrap();
        assert_eq!(b[0].adjusted.active, 0);
        assert_eq!(b[0].wave, 0.);
        assert!(patch(&z[..33], &z, true).is_err());
    }
    #[test]
    fn extra_needs_local_support() {
        let mut p = Patch {
            lag: 0,
            wave: 0.,
            query: vec![[0.; BANDS]; 10],
            reference: vec![[0.; BANDS]; 10],
        };
        p.reference[0][2] = 15.;
        p.query[0][5] = 14.;
        let c = count(&p, &[0.; BANDS], -35., &[false; BANDS]);
        assert_eq!((c.reference, c.query, c.reference_anchored), (1, 1, 0));
        for i in 0..10 {
            p.query[i][3] = i as f64 * 2.;
            p.reference[i][3] = p.query[i][3];
        }
        let (_, b) = measure(&[p]).unwrap();
        assert_eq!(b[0].adjusted.reference_anchored, 1);
        assert_eq!(b[0].adjusted.query_anchored, 0);
    }
}
