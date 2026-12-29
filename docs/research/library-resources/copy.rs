impl Index {
    pub fn private_copy(&self) -> Result<Self, IndexError> {
        use crate::control::{Unit, enter};
        let mut offsets = Vec::with_capacity(self.offsets.len());
        let mut postings = Vec::with_capacity(self.postings.len());
        for chunk in self.offsets.chunks(4096) {
            let _unit = enter(Unit::Copy).ok_or(IndexError::Changed)?;
            offsets.extend_from_slice(chunk);
        }
        for chunk in self.postings.chunks(4096) {
            let _unit = enter(Unit::Copy).ok_or(IndexError::Changed)?;
            postings.extend_from_slice(chunk);
        }
        Ok(Self {
            assets: self.assets.clone(),
            offsets,
            postings,
            set_aside: SetAside::NONE,
        })
    }

    pub fn allocated_bytes(&self) -> usize {
        self.offsets.capacity() * size_of::<u32>()
            + self.postings.capacity() * size_of::<Posting>()
            + self.assets.capacity() * size_of::<IndexedAsset>()
            + self.assets.iter().map(|a| a.path.capacity()).sum::<usize>()
    }
}
