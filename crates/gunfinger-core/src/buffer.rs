//! Reservations for the largest hit and cluster vectors in a prepared search.

use std::ops::{Deref, DerefMut};
use std::sync::OnceLock;
use std::sync::atomic::{AtomicUsize, Ordering};

pub(crate) struct Budget {
    remaining: AtomicUsize,
    refused: OnceLock<&'static str>,
}

impl Budget {
    pub(crate) fn new(bytes: usize) -> Self {
        Self {
            remaining: AtomicUsize::new(bytes),
            refused: OnceLock::new(),
        }
    }

    pub(crate) fn refusal(&self) -> Option<&'static str> {
        self.refused.get().copied()
    }

    fn reserve(&self, bytes: usize) -> Option<Charge<'_>> {
        let mut free = self.remaining.load(Ordering::Acquire);
        loop {
            let left = free.checked_sub(bytes)?;
            match self.remaining.compare_exchange_weak(
                free,
                left,
                Ordering::AcqRel,
                Ordering::Acquire,
            ) {
                Ok(_) => break,
                Err(current) => free = current,
            }
        }
        Some(Charge {
            budget: self,
            bytes,
        })
    }
}

struct Charge<'a> {
    budget: &'a Budget,
    bytes: usize,
}

impl Drop for Charge<'_> {
    fn drop(&mut self) {
        self.budget
            .remaining
            .fetch_add(self.bytes, Ordering::Release);
    }
}

pub(crate) struct Buffer<'a, T> {
    // Drop fields in this order, including when replacing the whole buffer.
    data: Vec<T>,
    charge: Option<Charge<'a>>,
    name: &'static str,
}

impl<T> Deref for Buffer<'_, T> {
    type Target = [T];

    fn deref(&self) -> &[T] {
        &self.data
    }
}

impl<T> DerefMut for Buffer<'_, T> {
    fn deref_mut(&mut self) -> &mut [T] {
        &mut self.data
    }
}

impl<'a, T> Buffer<'a, T> {
    pub(crate) fn new(budget: Option<&'a Budget>, name: &'static str) -> Self {
        Self {
            data: Vec::new(),
            charge: budget.map(|budget| Charge { budget, bytes: 0 }),
            name,
        }
    }

    pub(crate) fn clear(&mut self) {
        self.data.clear();
    }

    pub(crate) fn push(&mut self, item: T) -> bool {
        if !self.room_for(1) {
            return false;
        }
        self.data.push(item);
        true
    }

    pub(crate) fn extend_mapped<U>(&mut self, items: &[U], map: impl FnMut(&U) -> T) -> bool {
        if !self.room_for(items.len()) {
            return false;
        }
        let values = items.iter().map(map);
        // Only push guarantees no reallocation when capacity suffices.
        if self.charge.is_some() {
            for value in values {
                self.data.push(value);
            }
        } else {
            self.data.extend(values);
        }
        true
    }

    pub(crate) fn resize(&mut self, len: usize, value: T) -> bool
    where
        T: Copy,
    {
        if !self.room_for(len.saturating_sub(self.len())) {
            return false;
        }
        if self.charge.is_some() {
            self.data.truncate(len);
            while self.len() < len {
                self.data.push(value);
            }
        } else {
            self.data.resize(len, value);
        }
        true
    }

    fn room_for(&mut self, more: usize) -> bool {
        if self.charge.is_none() || more <= self.data.capacity() - self.len() {
            return true;
        }
        self.grow(more, |capacity| {
            let mut data = Vec::new();
            data.try_reserve_exact(capacity).ok()?;
            Some(data)
        })
    }

    #[cold]
    fn grow(&mut self, more: usize, allocate: impl FnOnce(usize) -> Option<Vec<T>>) -> bool {
        let Some(Charge { budget, .. }) = self.charge else {
            return true;
        };
        if budget.refusal().is_some() {
            return false;
        }
        let replacement = || {
            let needed = self.len().checked_add(more)?;
            let capacity = needed.max(self.data.capacity().checked_mul(2)?).max(4);
            let bytes = std::alloc::Layout::array::<T>(capacity).ok()?.size();
            let charge = budget.reserve(bytes)?;
            let data = allocate(capacity)?;
            // Reject allocator excess before storing any hits.
            if data.capacity() != capacity {
                return None;
            }
            Some(Self {
                data,
                charge: Some(charge),
                name: self.name,
            })
        };
        let Some(mut next) = replacement() else {
            let _ = budget.refused.set(self.name);
            return false;
        };
        for value in self.data.drain(..) {
            next.data.push(value);
        }
        *self = next;
        true
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::Barrier;
    use std::thread;

    #[test]
    fn growth_needs_both_vectors_and_clear_keeps_the_charge() {
        for limit in [47, 48] {
            let budget = Budget::new(limit);
            let mut hits = Buffer::new(Some(&budget), "hits");
            assert!(hits.extend_mapped(&[1_u32, 2, 3, 4], |&n| n));
            let grew = hits.grow(1, |capacity| {
                assert_eq!(limit, 48);
                assert_eq!(capacity, 8);
                assert_eq!(budget.remaining.load(Ordering::Acquire), 0);
                Some(Vec::with_capacity(capacity))
            });
            assert_eq!(grew, limit == 48);
            assert_eq!(&*hits, &[1, 2, 3, 4]);
            hits.clear();
            let free = if grew { 16 } else { 31 };
            assert_eq!(budget.remaining.load(Ordering::Acquire), free);
            assert!(hits.resize(4, 5));
            assert_eq!(budget.remaining.load(Ordering::Acquire), free);
            drop(hits);
            assert_eq!(budget.remaining.load(Ordering::Acquire), limit);
        }
    }

    #[test]
    fn allocation_errors_discard_the_replacement_alone() {
        for excess in [false, true] {
            let budget = Budget::new(48);
            let mut hits = Buffer::new(Some(&budget), "hits");
            assert!(hits.resize(4, 7_u32));
            assert!(!hits.grow(1, |capacity| {
                excess.then(|| Vec::with_capacity(capacity + 1))
            }));
            assert_eq!(budget.refusal(), Some("hits"));
            assert_eq!(&*hits, &[7; 4]);
            assert_eq!(budget.remaining.load(Ordering::Acquire), 32);
            drop(hits);
            assert_eq!(budget.remaining.load(Ordering::Acquire), 48);
        }
    }

    #[test]
    fn length_and_byte_overflow_stop_before_allocation() {
        for more in [usize::MAX, usize::MAX / 2, isize::MAX as usize / 4] {
            let budget = Budget::new(usize::MAX);
            let mut hits = Buffer::new(Some(&budget), "hits");
            assert!(hits.push(1_u32));
            assert!(!hits.grow(more, |_| panic!("invalid allocation")));
            assert_eq!(budget.refusal(), Some("hits"));
            assert_eq!(budget.remaining.load(Ordering::Acquire), usize::MAX - 16);
        }
    }

    #[test]
    fn a_competitor_cannot_reuse_bytes_during_disposal() {
        struct Pause<'a>(&'a Barrier);
        impl Drop for Pause<'_> {
            fn drop(&mut self) {
                self.0.wait();
                self.0.wait();
            }
        }

        let barrier = Barrier::new(2);
        let bytes = 4 * size_of::<Pause>();
        let budget = Budget::new(bytes);
        thread::scope(|scope| {
            scope.spawn(|| {
                let mut hits = Buffer::new(Some(&budget), "first");
                assert!(hits.push(Pause(&barrier)));
            });
            barrier.wait();
            let mut other = Buffer::new(Some(&budget), "second");
            let accepted = other.push(1_u32);
            barrier.wait();
            assert!(!accepted);
        });
        assert_eq!(budget.refusal(), Some("second"));
        assert_eq!(budget.remaining.load(Ordering::Acquire), bytes);
    }
}
