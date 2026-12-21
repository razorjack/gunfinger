//! Local waveform agreement along a detection, for experiment 1000 only.
#![forbid(unsafe_code)]

use std::error::Error;
use std::{env, fs, io};

const RATE: usize = 4000;
const PATCH: usize = RATE / 4;
const LAG: usize = RATE / 10;

fn samples(path: &str) -> io::Result<Vec<f32>> {
    let bytes = fs::read(path)?;
    if bytes.len() % 4 != 0 {
        return Err(io::Error::other("incomplete float sample"));
    }
    Ok(bytes
        .chunks_exact(4)
        .map(|s| f32::from_le_bytes([s[0], s[1], s[2], s[3]]))
        .collect())
}

fn differences(input: &[f32]) -> Vec<f32> {
    input.windows(2).map(|p| p[1] - p[0]).collect()
}

fn energy(samples: &[f32]) -> f32 {
    samples.iter().map(|x| x * x).sum()
}

fn agreement(query: &[f32], reference: &[f32]) -> f32 {
    let q = differences(query);
    let r = differences(reference);
    let power = energy(&q);
    let mut best = 0.0_f32;
    for window in r.windows(q.len()) {
        let scale = (power * energy(window)).sqrt();
        if scale > 0.0 {
            let dot: f32 = q.iter().zip(window).map(|(x, y)| x * y).sum();
            best = best.max(dot.abs() / scale);
        }
    }
    best
}

fn measure(query: &[f32], reference: &[f32], start: f64, end: f64, track: f64, speed: f64) {
    // Each second starts afresh at the reported fit. Never follow a repeat.
    let mut t = start;
    while t + 0.25 <= end {
        let at = (t * RATE as f64).round() as usize;
        let origin = (track + (t - start) * speed) * RATE as f64 - LAG as f64 * speed;
        let length = PATCH + 2 * LAG;
        let valid = origin >= 0.0
            && origin + length as f64 * speed + 1.0 < reference.len() as f64
            && at + PATCH <= query.len();
        let mut score = 0.0;
        if valid {
            let mut aligned = Vec::with_capacity(length);
            for j in 0..length {
                let x = origin + j as f64 * speed;
                let i = x as usize;
                aligned.push(reference[i] + x.fract() as f32 * (reference[i + 1] - reference[i]));
            }
            score = agreement(&query[at..at + PATCH], &aligned);
        }
        println!("{score:.6}");
        t += 1.0;
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let args: Vec<_> = env::args().skip(1).collect();
    let [query, reference, start, end, track, speed] = &args[..] else {
        return Err("give query, reference, start, end, track start and speed".into());
    };
    measure(
        &samples(query)?,
        &samples(reference)?,
        start.parse()?,
        end.parse()?,
        track.parse()?,
        speed.parse()?,
    );
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn delay_gain_and_polarity() {
        let shifted = [0., 0., -2., 4., -1., 0., 0.];
        assert!((agreement(&[1., -2., 0.5], &shifted) - 1.).abs() < 1e-6);
    }

    #[test]
    fn silence_provides_no_support() {
        assert_eq!(agreement(&[1., -2., 3.], &[0.; 10]), 0.);
    }
}
