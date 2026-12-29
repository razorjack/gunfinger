//! Instrument only the disposable core. One request per prepared call.
use std::cell::RefCell;
use std::ops::{Deref, DerefMut};
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering::SeqCst};
use std::sync::{Arc, Mutex, MutexGuard, PoisonError};

type Event = (usize, &'static str, usize, usize, usize, usize);
#[derive(Default)]
struct State {
    events: Vec<Event>,
    live: usize,
    charged: usize,
    attempts: usize,
    evidence: Option<Vec<crate::search::Detection>>,
}

pub struct Request {
    state: Mutex<State>,
    next: AtomicUsize,
    refused: AtomicBool,
    limit: Option<usize>,
    capture: bool,
}

impl Request {
    pub fn new(limit: Option<usize>, capture: bool) -> Arc<Self> {
        Arc::new(Self {
            state: Mutex::default(),
            next: AtomicUsize::new(1),
            refused: AtomicBool::new(false),
            limit,
            capture,
        })
    }

    fn lock(&self) -> MutexGuard<'_, State> {
        self.state.lock().unwrap_or_else(PoisonError::into_inner)
    }

    pub fn run<R>(self: &Arc<Self>, f: impl FnOnce() -> R) -> R {
        let result = scoped(Some(self.clone()), 0, f);
        let s = self.lock();
        assert_eq!((s.live, s.charged), (0, 0));
        result
    }

    pub fn evidence(&self) -> Option<Vec<crate::search::Detection>> {
        self.lock().evidence.take()
    }

    pub fn report(&self, case: &str) {
        let s = self.lock();
        eprintln!(
            "begin {case} {} {}",
            self.limit.unwrap_or_default(),
            s.attempts
        );
        for (role, name, old, new, live, charge) in &s.events {
            eprintln!("{role} {name} {old} {new} {live} {charge}");
        }
        eprintln!("end {case}");
    }
}

thread_local! {
    static HERE: RefCell<Option<(Arc<Request>,usize)>> = const { RefCell::new(None) };
}

fn scoped<R>(request: Option<Arc<Request>>, role: usize, f: impl FnOnce() -> R) -> R {
    let old = HERE.replace(request.map(|r| (r, role)));
    let result = f();
    HERE.replace(old);
    result
}

pub(crate) fn current() -> Option<Arc<Request>> {
    HERE.with_borrow(|slot| slot.as_ref().map(|(r, _)| r.clone()))
}

pub(crate) fn worker<R>(request: Option<&Arc<Request>>, f: impl FnOnce() -> R) -> R {
    let role = request.map_or(0, |r| r.next.fetch_add(1, SeqCst));
    scoped(request.cloned(), role, || {
        mark("start", 0, 0);
        let done = f();
        mark("retire", 0, 0);
        done
    })
}

pub(crate) fn refused() -> bool {
    HERE.with_borrow(|s| s.as_ref().is_some_and(|(r, _)| r.refused.load(SeqCst)))
}

pub(crate) fn capture(detections: &[crate::search::Detection]) {
    if let Some(r) = current().filter(|r| r.capture) {
        r.lock().evidence = Some(detections.to_vec());
    }
}

impl State {
    fn record(&mut self, role: usize, name: &'static str, a: usize, b: usize) {
        assert!(self.events.len() < 200_000);
        self.events
            .push((role, name, a, b, self.live, self.charged));
    }
}

pub(crate) fn mark(name: &'static str, a: usize, b: usize) {
    HERE.with_borrow(|s| {
        if let Some((r, role)) = s {
            r.lock().record(*role, name, a, b);
        }
    });
}

pub(crate) fn bytes<T>(v: &Vec<T>) -> usize {
    v.capacity() * size_of::<T>()
}

pub(crate) struct Gauge {
    owner: Option<(Arc<Request>, usize)>,
    name: &'static str,
    bytes: usize,
}

impl Gauge {
    pub(crate) fn new(name: &'static str, bytes: usize) -> Self {
        let mut g = Self {
            owner: HERE.with_borrow(Clone::clone),
            name,
            bytes: 0,
        };
        g.set(bytes);
        g
    }

    pub(crate) fn set(&mut self, new: usize) {
        if new == self.bytes {
            return;
        }
        if let Some((r, id)) = &self.owner {
            let mut s = r.lock();
            s.live = s.live - self.bytes + new;
            s.record(*id, self.name, self.bytes, new);
        }
        self.bytes = new;
    }
}

impl Drop for Gauge {
    fn drop(&mut self) {
        self.set(0);
    }
}

fn growth<T>(len: usize, cap: usize, more: usize) -> Option<(usize, usize)> {
    let needed = len.checked_add(more)?;
    let target = needed.max(cap.checked_mul(2)?).max(4);
    let bytes = target.checked_mul(size_of::<T>())?;
    (bytes <= isize::MAX as usize).then_some((target, bytes))
}

// Declared after storage, so destruction frees the vector before its lease.
struct Lease {
    owner: Arc<Request>,
    role: usize,
    bytes: usize,
}

impl Lease {
    fn acquire(owner: &Arc<Request>, role: usize, bytes: usize) -> Option<Self> {
        let mut s = owner.lock();
        let total = s.charged.checked_add(bytes);
        if owner.refused.load(SeqCst) || total.zip(owner.limit).is_none_or(|(n, max)| n > max) {
            owner.refused.store(true, SeqCst);
            let attempts = s.attempts;
            s.record(role, "deny", bytes, attempts);
            return None;
        }
        s.charged += bytes;
        s.record(role, "admit", 0, bytes);
        Some(Self {
            owner: owner.clone(),
            role,
            bytes,
        })
    }
}
impl Drop for Lease {
    fn drop(&mut self) {
        let mut s = self.owner.lock();
        s.charged -= self.bytes;
        s.record(self.role, "release", self.bytes, 0);
    }
}

pub(crate) struct Buffer<T> {
    data: Vec<T>,
    live: Gauge,
    lease: Option<Lease>,
}

impl<T> Deref for Buffer<T> {
    type Target = [T];
    fn deref(&self) -> &[T] {
        &self.data
    }
}
impl<T> DerefMut for Buffer<T> {
    fn deref_mut(&mut self) -> &mut [T] {
        &mut self.data
    }
}

impl<T> Buffer<T> {
    pub(crate) fn new(name: &'static str) -> Self {
        Self {
            data: Vec::new(),
            live: Gauge::new(name, 0),
            lease: None,
        }
    }

    pub(crate) fn clear(&mut self) {
        self.data.clear();
    }
    pub(crate) fn capacity_bytes(&self) -> usize {
        let n = bytes(&self.data);
        assert_eq!(n, self.live.bytes);
        if let Some(lease) = &self.lease {
            assert_eq!(lease.bytes, n);
        }
        n
    }

    fn replace(&mut self, more: usize, allocate: impl FnOnce(usize) -> Option<Vec<T>>) -> bool {
        let Some((r, role)) = &self.live.owner else {
            return true;
        };
        if r.limit.is_none() {
            return true;
        }
        let Some((cap, n)) = growth::<T>(self.len(), self.data.capacity(), more) else {
            r.refused.store(true, SeqCst);
            return false;
        };
        let Some(lease) = Lease::acquire(r, *role, n) else {
            return false;
        };
        r.lock().attempts += 1;
        let Some(mut new) = allocate(cap) else {
            r.refused.store(true, SeqCst);
            return false;
        };
        let mut replacement = Gauge::new("replacement", bytes(&new));
        if new.capacity() != cap {
            r.refused.store(true, SeqCst);
            drop(new);
            return false;
        }
        new.append(&mut self.data);
        self.data = new;
        replacement.set(0);
        self.live.set(n);
        self.lease = Some(lease);
        true
    }

    pub(crate) fn add(&mut self, more: usize, write: impl FnOnce(&mut Vec<T>)) -> bool {
        if more > self.data.capacity() - self.len()
            && !self.replace(more, |cap| {
                let mut new = Vec::new();
                new.try_reserve_exact(cap).ok()?;
                Some(new)
            })
        {
            return false;
        }
        let before = self.len();
        write(&mut self.data);
        assert_eq!(self.len() - before, more);
        self.live.set(bytes(&self.data));
        self.capacity_bytes();
        true
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::Barrier;

    #[test]
    fn growth_and_admission_are_checked() {
        assert!(growth::<u64>(usize::MAX, 0, 1).is_none());
        assert!(growth::<u64>(0, usize::MAX, 1).is_none());
        assert!(growth::<u64>(0, 0, usize::MAX / 4).is_none());
        let r = Request::new(Some(usize::MAX), false);
        let _full = Lease::acquire(&r, 0, usize::MAX).unwrap();
        assert!(Lease::acquire(&r, 1, 1).is_none());
    }

    #[test]
    fn old_and_new_overlap_and_denial_skips_allocation() {
        for limit in [47, 48] {
            let r = Request::new(Some(limit), false);
            r.run(|| {
                let mut v = Buffer::new("part");
                assert!(v.add(4, |b| b.extend([1u32; 4])));
                let ok = v.replace(1, |cap| {
                    assert_eq!(limit, 48);
                    assert_eq!(r.lock().charged, 48);
                    Some(Vec::with_capacity(cap))
                });
                assert_eq!(ok, limit == 48);
                assert_eq!(&*v, &[1; 4]);
                assert_eq!(r.lock().charged, v.capacity_bytes());
                assert_eq!(r.lock().attempts, if ok { 2 } else { 1 });
            });
        }
    }

    #[test]
    fn allocator_failure_and_excess_keep_the_old_vector() {
        for excess in [false, true] {
            let r = Request::new(Some(48), false);
            r.run(|| {
                let mut v = Buffer::new("aligned");
                assert!(v.add(4, |b| b.extend([7u32; 4])));
                assert!(!v.replace(1, |cap| excess.then(|| Vec::with_capacity(cap + 1))));
                assert!(refused());
                assert_eq!(v.capacity_bytes(), 16);
                assert_eq!(r.lock().charged, 16);
                assert_eq!(&*v, &[7; 4]);
            });
        }
    }

    #[test]
    fn simultaneous_growth_fails_while_dropping_the_last_element() {
        struct Held<'a>(&'a Barrier, &'a Barrier);
        impl Drop for Held<'_> {
            fn drop(&mut self) {
                self.0.wait();
                self.1.wait();
            }
        }
        let r = Request::new(Some(4 * size_of::<Held>()), false);
        let entered = Barrier::new(2);
        let resume = Barrier::new(2);
        r.run(|| {
            std::thread::scope(|s| {
                s.spawn(|| {
                    worker(Some(&r), || {
                        let mut v = Buffer::new("part");
                        assert!(v.add(1, |b| b.push(Held(&entered, &resume))));
                    })
                });
                entered.wait();
                let mut other = Buffer::<u64>::new("fit");
                let ok = other.replace(1, |_| panic!("allocation after refusal"));
                resume.wait();
                assert!(!ok && refused());
            })
        });
    }
}
