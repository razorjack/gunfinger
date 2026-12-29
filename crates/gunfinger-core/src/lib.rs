//! Audio fingerprinting for finding library tracks inside DJ mixes.

mod buffer;
pub mod confidence;
pub mod decode;
pub mod engine;
pub mod gap_search;
pub mod gaps;
pub mod hash;
pub mod identify;
pub mod index;
pub mod indexing;
pub mod invariant;
pub mod library;
pub mod parallel;
pub mod peaks;
pub mod plays;
pub mod profile;
pub mod repeats;
pub mod residual;
pub mod search;
pub mod spectrogram;
pub mod speed;
pub mod store;
pub mod tags;
pub mod timecode;
