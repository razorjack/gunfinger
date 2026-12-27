
impl Index {
    pub fn edit_parts(&mut self) -> (&mut Vec<IndexedAsset>, &mut [u32], &mut Vec<Posting>) {
        self.set_aside = SetAside::NONE;
        (&mut self.assets, &mut self.offsets, &mut self.postings)
    }
}

impl HashedRecord {
    pub fn into_pairs(self) -> Vec<(PairHash, u32)> {
        self.pairs
    }
}

impl Posting {
    pub fn pack(asset: AssetId, frame: u32) -> Self {
        Self::new(asset, frame)
    }
}

// Observe a single hash for the duration of one synchronous query, including
// calls from its worker thread. These counters never affect returned slices.
pub mod visits {
    use super::PairHash;
    use std::sync::atomic::{AtomicU32, Ordering::Relaxed};

    static TARGET: AtomicU32 = AtomicU32::new(u32::MAX);
    static CALLS: [AtomicU32; 3] = [const { AtomicU32::new(0) }; 3];

    pub fn start(hash: PairHash) {
        TARGET.store(hash.0, Relaxed);
    }

    pub(super) fn count(hash: PairHash, method: usize) {
        if TARGET.load(Relaxed) == hash.0 {
            CALLS[method].fetch_add(1, Relaxed);
        }
    }

    pub fn finish() -> [u32; 3] {
        TARGET.store(u32::MAX, Relaxed);
        CALLS.each_ref().map(|n| n.swap(0, Relaxed))
    }
}
