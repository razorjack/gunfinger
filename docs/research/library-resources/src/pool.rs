use super::{Answer, search_all, update};
use gunfinger_core::{
    control::{self, Meter, Request, Unit},
    identify::Method,
    index::Index,
    profile::Profile,
    store::PeakRecord,
};
use std::sync::{Arc, Mutex};

pub const MIB: usize = 1 << 20;
pub const INDEX: usize = 16 * MIB;
pub const BUILD: usize = 24 * MIB;
pub const OUTPUT: usize = 4 * MIB;
pub const WORKER: usize = 16 * MIB;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Error {
    Invalid,
    Busy,
    Budget,
    Cancelled,
    Spawn,
    Index,
}

#[derive(Default, Debug, Clone, Copy, PartialEq, Eq)]
pub struct Usage {
    pub slots: usize,
    pub resident: usize,
    pub temporary: usize,
    pub peak_slots: usize,
    pub peak_bytes: usize,
}

pub struct Pool {
    slots: usize,
    bytes: usize,
    usage: Mutex<Usage>,
    pub meter: Arc<Meter>,
}

struct Lease<'a> {
    pool: &'a Pool,
    slots: usize,
    resident: usize,
    temporary: usize,
}

impl Drop for Lease<'_> {
    fn drop(&mut self) {
        let mut u = self.pool.lock();
        u.slots -= self.slots;
        u.resident -= self.resident;
        u.temporary -= self.temporary;
    }
}

pub struct Held<'a, T> {
    value: T,
    lease: Lease<'a>,
}

impl<T> Held<'_, T> {
    pub fn get(&self) -> &T {
        &self.value
    }
}

type Snapshot<'a> = Held<'a, Index>;

impl Pool {
    pub fn new(slots: usize, bytes: usize) -> Self {
        Self {
            slots,
            bytes,
            usage: Mutex::default(),
            meter: Arc::default(),
        }
    }

    pub fn request(&self) -> Arc<Request> {
        Arc::new(Request::new(self.meter.clone()))
    }

    fn lock(&self) -> std::sync::MutexGuard<'_, Usage> {
        self.usage
            .lock()
            .unwrap_or_else(std::sync::PoisonError::into_inner)
    }

    pub fn usage(&self) -> Usage {
        *self.lock()
    }

    fn reserve(
        &self,
        slots: usize,
        resident: usize,
        temporary: usize,
    ) -> Result<(Lease<'_>, Lease<'_>), Error> {
        let mut u = self.lock();
        if slots == 0 || slots > self.slots - u.slots {
            return Err(Error::Busy);
        }
        let left = self.bytes - u.resident - u.temporary;
        if resident > left || temporary > left - resident {
            return Err(Error::Budget);
        }
        u.slots += slots;
        u.resident += resident;
        u.temporary += temporary;
        u.peak_slots = u.peak_slots.max(u.slots);
        u.peak_bytes = u.peak_bytes.max(u.resident + u.temporary);
        Ok((
            Lease {
                pool: self,
                slots,
                resident: 0,
                temporary,
            },
            Lease {
                pool: self,
                slots: 0,
                resident,
                temporary: 0,
            },
        ))
    }

    fn run<T>(
        &self,
        req: &Arc<Request>,
        jobs: usize,
        resident: usize,
        scratch: Option<usize>,
        operation: impl FnOnce() -> Result<T, Error>,
    ) -> Result<Held<'_, T>, Error> {
        if !Arc::ptr_eq(&self.meter, &req.meter) {
            return Err(Error::Invalid);
        }
        let (work, lease) = req.admit(
            || self.reserve(jobs, resident, scratch.ok_or(Error::Budget)?),
            Error::Cancelled,
            Error::Invalid,
        )?;
        let active = self.meter.working();
        let result = control::scoped(Some(req.clone()), || {
            if control::stopped() {
                return Err(Error::Cancelled);
            }
            let value = operation()?;
            let _publish = control::enter(Unit::Publish).ok_or(Error::Cancelled)?;
            Ok(Held { value, lease })
        });
        req.finish(result, Error::Cancelled, Error::Spawn, || {
            drop(active);
            drop(work);
        })
    }

    pub fn build(&self, req: &Arc<Request>, records: &[PeakRecord]) -> Result<Snapshot<'_>, Error> {
        self.run(req, 1, INDEX, Some(BUILD), || {
            validate(records)?;
            if records.is_empty() || records.windows(2).any(|w| key(&w[0]) >= key(&w[1])) {
                return Err(Error::Invalid);
            }
            let raw = Index::build(records).map_err(|_| Error::Index)?;
            check(Method::Fitted.matcher().index(raw))
        })
    }

    pub fn edit(
        &self,
        req: &Arc<Request>,
        old: &Snapshot,
        remove: &[&str],
        put: &[PeakRecord],
    ) -> Result<Snapshot<'_>, Error> {
        self.run(req, 1, INDEX, Some(BUILD), || {
            if !std::ptr::eq(self, old.lease.pool) {
                return Err(Error::Invalid);
            }
            validate(put)?;
            let assets = old.get().assets();
            if remove.len() > assets.len()
                || remove
                    .iter()
                    .enumerate()
                    .any(|(i, k)| remove[..i].contains(k) || !assets.iter().any(|a| a.path == *k))
                || put
                    .iter()
                    .enumerate()
                    .any(|(i, r)| put[..i].iter().any(|p| key(r) == key(p)))
                || assets.len() + put.len() > 128
                || old.get().posting_count()
                    + put
                        .iter()
                        .map(|r| r.peaks.len() * gunfinger_core::hash::FAN_OUT)
                        .sum::<usize>()
                    > 800_000
            {
                return Err(Error::Invalid);
            }
            let private = old.get().private_copy().map_err(|_| Error::Index)?;
            let (index, _) = update::apply(private, remove, put).map_err(|_| Error::Index)?;
            check(index)
        })
    }

    pub fn search(
        &self,
        req: &Arc<Request>,
        index: &Snapshot,
        samples: &[f32],
        jobs: usize,
    ) -> Result<Held<'_, Answer>, Error> {
        let scratch = jobs
            .checked_mul(WORKER)
            .and_then(|bytes| bytes.checked_add(size_of_val(samples)));
        self.run(req, jobs, OUTPUT, scratch, || {
            if !std::ptr::eq(self, index.lease.pool)
                || samples.is_empty()
                || samples.len() > 2_000_000
            {
                return Err(Error::Invalid);
            }
            search_all(index.get(), samples, jobs, |_, _| req.rung())
        })
    }
}

fn key(record: &PeakRecord) -> &str {
    &record.header.source.path
}

fn validate(records: &[PeakRecord]) -> Result<(), Error> {
    if records.len() > 128
        || records.iter().any(|r| {
            key(r).len() > 256
                || r.header.profile != Profile::CURRENT.id()
                || r.peaks.len() > 200_000
        })
        || records.iter().map(|r| r.peaks.len()).sum::<usize>() > 200_000
    {
        return Err(Error::Invalid);
    }
    for r in records {
        let mut previous = 0.;
        for peak in &r.peaks {
            if control::stopped() {
                return Err(Error::Cancelled);
            }
            // Subframe interpolation can reorder peaks within a single frame.
            let frame = peak.frame.round();
            if !frame.is_finite()
                || frame < previous
                || frame >= f64::from(gunfinger_core::index::MAX_FRAMES)
                || !peak.bin.is_finite()
                || !(0.0..512.0).contains(&peak.bin)
            {
                return Err(Error::Invalid);
            }
            previous = frame;
        }
    }
    Ok(())
}

fn check(index: Index) -> Result<Index, Error> {
    if index.assets().is_empty() {
        return Err(Error::Invalid);
    }
    if index.allocated_bytes() > INDEX {
        return Err(Error::Budget);
    }
    Ok(index)
}

#[cfg(test)]
mod tests {
    use super::*;
    use gunfinger_core::control::State;

    #[test]
    fn cancelled_before_admission_never_reserves() {
        let pool = Pool::new(1, INDEX + BUILD);
        let r = pool.request();
        assert!(r.cancel());
        assert!(matches!(pool.build(&r, &[]), Err(Error::Cancelled)));
        assert_eq!(pool.usage(), Usage::default());
        assert_eq!(pool.meter.counts(), (0, 0));
    }

    #[test]
    fn resume_can_set_the_peak_after_the_last_worker_leaves() {
        let meter = Meter::default();
        let coordinator = meter.working();
        let suspended = meter.hand_off();
        drop(meter.working());
        let peer = meter.working();
        assert_eq!(meter.counts(), (1, 1));
        drop(suspended);
        assert_eq!(meter.counts(), (2, 2));
        drop((peer, coordinator));
        assert_eq!(meter.counts(), (0, 2));
    }

    #[test]
    fn publication_cancel_holds_the_slot_through_disposal() {
        struct Probe<'a>(&'a Pool, &'a Request);
        impl Drop for Probe<'_> {
            fn drop(&mut self) {
                let u = self.0.usage();
                assert_eq!((u.slots, u.temporary, u.resident), (1, BUILD, INDEX));
                assert_eq!(self.0.meter.counts(), (1, 1));
                assert_eq!(self.1.read().state, State::Stopping);
                assert!(matches!(
                    self.0.build(&self.0.request(), &[]),
                    Err(Error::Busy)
                ));
            }
        }

        let pool = Pool::new(1, 2 * (INDEX + BUILD));
        let req = pool.request();
        req.pause(Unit::Publish, 1);
        std::thread::scope(|s| {
            let call = s.spawn(|| pool.run(&req, 1, INDEX, Some(BUILD), || Ok(Probe(&pool, &req))));
            assert!(req.wait());
            assert!(req.cancel());
            assert!(matches!(call.join().unwrap(), Err(Error::Cancelled)));
        });
        assert_eq!(req.read().state, State::Cancelled);
        let u = pool.usage();
        assert_eq!((u.slots, u.temporary, u.resident), (0, 0, 0));
        assert_eq!(pool.meter.counts(), (0, 1));
    }
}
