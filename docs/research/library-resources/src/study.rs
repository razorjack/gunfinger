use super::{
    details,
    pool::{BUILD, Error, INDEX, MIB, OUTPUT, Pool, WORKER},
    previous, write,
};
use gunfinger_core::control::{Progress, Request, State, Unit};
use std::{io, sync::Arc, thread, time::Instant};

fn released(pool: &Pool, resident: usize) {
    let u = pool.usage();
    assert_eq!((u.slots, u.temporary, u.resident), (0, 0, resident));
    assert_eq!(pool.meter.counts().0, 0);
}

fn terminal(r: &Request, state: State) -> Progress {
    let p = r.read();
    assert_eq!(p.state, state);
    assert_eq!(p.started, p.finished);
    assert_eq!(p.after_stop, p.draining);
    assert!(!r.cancel());
    assert_eq!(p, r.read());
    p
}

fn interrupt<T: Send>(
    r: &Arc<Request>,
    unit: Unit,
    nth: usize,
    work: impl FnOnce() -> Result<T, Error> + Send,
) {
    r.pause(unit, nth);
    let initial = r.read();
    thread::scope(|s| {
        let handle = s.spawn(work);
        assert!(r.wait(), "did not reach {unit:?}");
        let active = r.read();
        assert_eq!(active.state, State::Running);
        assert!(active.started[unit as usize] >= nth);
        assert!(monotone(initial, active));
        let start = Instant::now();
        assert!(r.cancel());
        let stop = r.read();
        assert!(matches!(handle.join().unwrap(), Err(Error::Cancelled)));
        let elapsed = start.elapsed().as_micros();
        let end = terminal(r, State::Cancelled);
        assert!(monotone(active, stop) && monotone(stop, end));
        assert_eq!(end.started, stop.started);
        assert_eq!(end.after_stop, end.draining);
        assert_eq!(end.rungs, stop.rungs);
        assert!(end.draining[unit as usize] >= 1);
        assert!(end.draining.iter().all(|&count| count <= 3));
        eprintln!(
            "cancel {unit:?} at={nth} draining={:?} us={elapsed}",
            end.draining
        );
    });
}

fn monotone(a: Progress, b: Progress) -> bool {
    a.rungs <= b.rungs
        && (0..a.started.len()).all(|i| {
            a.started[i] <= b.started[i]
                && a.finished[i] <= b.finished[i]
                && b.finished[i] <= b.started[i]
        })
}

fn parity(jobs: usize) -> io::Result<()> {
    let cap = 96 * MIB;
    let pool = Pool::new(jobs, cap);
    for i in 0..4 {
        let f = previous::fixture(i);
        let old = pool.build(&pool.request(), &f.old).unwrap();
        let remove = if i == 3 {
            vec![f.old[0].header.source.path.as_str()]
        } else {
            Vec::new()
        };
        let updated = pool.edit(&pool.request(), &old, &remove, &f.added).unwrap();
        released(&pool, 2 * INDEX);
        for snapshot in [&old, &updated] {
            let r = pool.request();
            let a = pool.search(&r, snapshot, &f.mix, jobs).unwrap();
            let p = terminal(&r, State::Complete);
            let windows = f.mix.len() / (8000 * 10) + 1;
            assert_eq!(
                p.rungs,
                windows.div_ceil(12) * gunfinger_core::identify::Mode::Both.rungs().len()
            );
            assert!(
                p.window_bytes > 0
                    && p.window_bytes <= WORKER
                    && p.finished[Unit::Frame as usize] > 0
            );
            released(&pool, 2 * INDEX + OUTPUT);
            assert!(p.buffers.iter().all(|&b| b <= WORKER));
            if i == 3 {
                assert!(a.get().groups.iter().any(|g| g.also.len() >= 9));
                assert!(p.buffers.iter().all(|&b| b > 0));
            }
            write(snapshot.get(), a.get())?;
            let index = snapshot.get();
            eprintln!(
                "state {i} jobs={jobs} postings={} logical={} allocated={} output={} window={} buffers={:?} rungs={} units={:?}",
                index.posting_count(),
                index.size_bytes(),
                index.allocated_bytes(),
                a.get().allocated_bytes(),
                p.window_bytes,
                p.buffers,
                p.rungs,
                p.finished
            );
        }
    }
    released(&pool, 0);
    let peak = pool.meter.counts().1;
    let u = pool.usage();
    assert_eq!(peak, jobs);
    assert_eq!(u.peak_slots, jobs);
    assert!(u.peak_bytes <= cap);
    eprintln!("peak={peak} bytes={}", u.peak_bytes);
    Ok(())
}

fn stress() -> io::Result<()> {
    let f = previous::fixture(0);
    let cap = 128 * MIB;
    let pool = Pool::new(3, cap);
    for (unit, n) in [
        (Unit::Prefix, 2),
        (Unit::Count, 128),
        (Unit::Fill, 128),
        (Unit::Rank, 8192),
    ] {
        let r = pool.request();
        interrupt(&r, unit, n, || pool.build(&r, &f.old));
        released(&pool, 0);
    }
    let old = pool.build(&pool.request(), &f.old).unwrap();
    let before = pool.search(&pool.request(), &old, &f.mix, 1).unwrap();
    let saved = details(before.get());
    drop(before);
    for (unit, n) in [
        (Unit::Copy, 2),
        (Unit::Compact, 8192),
        (Unit::Merge, 8192),
        (Unit::Rank, 8192),
        (Unit::Publish, 1),
    ] {
        let r = pool.request();
        interrupt(&r, unit, n, || pool.edit(&r, &old, &[], &f.added));
        released(&pool, INDEX);
    }
    let mut broken = f.added[..1].to_vec();
    broken[0].peaks[0].frame = 100_000.;
    broken[0].peaks[1].frame = 100_001.;
    let r = pool.request();
    assert!(matches!(
        pool.edit(&r, &old, &[], &broken),
        Err(Error::Invalid)
    ));
    terminal(&r, State::Failed);
    released(&pool, INDEX);

    // Every request is paused inside real work. The fourth must fail immediately.
    let a = pool.request();
    let b = pool.request();
    let edit = pool.request();
    a.pause(Unit::Frame, 3);
    b.pause(Unit::Anchor, 3);
    edit.pause(Unit::Merge, 8192);
    let (answer, updated) = thread::scope(|s| {
        let left = s.spawn(|| pool.search(&a, &old, &f.mix, 1));
        let right = s.spawn(|| pool.search(&b, &old, &f.mix, 1));
        let change = s.spawn(|| pool.edit(&edit, &old, &[], &f.added));
        assert!(a.wait() && b.wait() && edit.wait());
        let u = pool.usage();
        let temporary = BUILD + 2 * (WORKER + size_of_val(f.mix.as_slice()));
        assert_eq!(
            (u.slots, u.temporary, u.resident),
            (3, temporary, 2 * (INDEX + OUTPUT))
        );
        assert_eq!(pool.meter.counts(), (3, 3));
        let extra = pool.request();
        assert!(matches!(pool.build(&extra, &f.old), Err(Error::Busy)));
        terminal(&extra, State::Failed);
        assert!(b.cancel());
        assert!(matches!(right.join().unwrap(), Err(Error::Cancelled)));
        terminal(&b, State::Cancelled);
        assert_eq!(pool.usage().slots, 2);
        assert_eq!(pool.meter.counts().0, 2);
        a.release();
        edit.release();
        (
            left.join().unwrap().unwrap(),
            change.join().unwrap().unwrap(),
        )
    });
    terminal(&a, State::Complete);
    terminal(&edit, State::Complete);
    released(&pool, 2 * INDEX + OUTPUT);
    assert!(details(answer.get()) == saved);
    write(old.get(), answer.get())?;
    drop(answer);
    drop(old);

    for (unit, n) in [
        (Unit::Frame, 64),
        (Unit::Anchor, 512),
        (Unit::Posting, 128),
        (Unit::Chain, 2),
        (Unit::Refine, 1),
        (Unit::FitPosting, 8),
        (Unit::Group, 2),
        (Unit::Compare, 1),
        (Unit::Publish, 1),
    ] {
        let r = pool.request();
        interrupt(&r, unit, n, || pool.search(&r, &updated, &f.mix, 3));
        released(&pool, INDEX);
    }
    let mut fault = Request::new(pool.meter.clone());
    fault.fail_spawn_at = Some(1);
    let fault = Arc::new(fault);
    assert!(matches!(
        pool.search(&fault, &updated, &f.mix, 3),
        Err(Error::Spawn)
    ));
    terminal(&fault, State::Failed);
    released(&pool, INDEX);

    let r = pool.request();
    let retry = pool.search(&r, &updated, &f.mix, 3).unwrap();
    terminal(&r, State::Complete);
    write(updated.get(), retry.get())?;
    drop(updated);
    released(&pool, OUTPUT);
    assert!(!retry.get().groups.is_empty());
    drop(retry);
    released(&pool, 0);
    let u = pool.usage();
    assert_eq!((u.peak_slots, pool.meter.counts().1), (3, 3));
    assert_eq!(
        u.peak_bytes,
        2 * (INDEX + OUTPUT) + BUILD + 2 * (WORKER + size_of_val(f.mix.as_slice()))
    );
    assert!(u.peak_bytes <= cap);
    eprintln!("concurrent peak=3 bytes={} retry=ok", u.peak_bytes);
    Ok(())
}

pub fn run() -> io::Result<()> {
    match std::env::args().nth(1).as_deref() {
        Some("one") => parity(1),
        Some("three") => parity(3),
        Some("stress") => stress(),
        _ => Err(io::Error::other("expected one, three or stress")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn pre_cancel_and_late_cancel() {
        let pool = Pool::new(1, 0);
        let r = pool.request();
        assert!(r.cancel());
        assert!(matches!(pool.build(&r, &[]), Err(Error::Cancelled)));
        let p = terminal(&r, State::Cancelled);
        assert_eq!(p.started.iter().sum::<usize>(), 0);
        released(&pool, 0);
    }

    #[test]
    fn admission_is_all_or_nothing() {
        for (slots, bytes, error) in [
            (0, usize::MAX, Error::Busy),
            (1, 1, Error::Budget),
            (1, INDEX + BUILD - 1, Error::Budget),
        ] {
            let pool = Pool::new(slots, bytes);
            let r = pool.request();
            assert!(matches!(pool.build(&r,&[]),Err(e) if e==error));
            terminal(&r, State::Failed);
            released(&pool, 0);
        }
    }

    #[test]
    fn two_snapshots_must_fit_together() {
        let f = previous::fixture(0);
        let pool = Pool::new(1, 2 * INDEX + BUILD - 1);
        let old = pool.build(&pool.request(), &f.old).unwrap();
        let r = pool.request();
        assert!(matches!(
            pool.edit(&r, &old, &[], &f.added),
            Err(Error::Budget)
        ));
        terminal(&r, State::Failed);
        released(&pool, INDEX);
        assert!(old.get().assets().len() == f.old.len());
        assert!(matches!(
            pool.search(&pool.request(), &old, &[], usize::MAX),
            Err(Error::Budget)
        ));
        assert!(matches!(
            pool.search(&pool.request(), &old, &[], 0),
            Err(Error::Busy)
        ));
        drop(old);
        released(&pool, 0);
    }

    #[test]
    fn malformed_edits_do_not_publish() {
        let f = previous::fixture(0);
        let pool = Pool::new(1, 64 * MIB);
        let old = pool.build(&pool.request(), &f.old).unwrap();
        for remove in [vec!["absent"], vec!["m", "m"]] {
            assert!(matches!(
                pool.edit(&pool.request(), &old, &remove, &[]),
                Err(Error::Invalid)
            ));
        }
        for frame in [100_000., f64::NAN, -2., 500.] {
            let mut bad = f.added[..1].to_vec();
            bad[0].peaks[0].frame = frame;
            assert!(matches!(
                pool.edit(&pool.request(), &old, &[], &bad),
                Err(Error::Invalid)
            ));
            assert!(matches!(
                pool.build(&pool.request(), &bad),
                Err(Error::Invalid)
            ));
        }
        let dup = vec![f.added[0].clone(); 2];
        assert!(matches!(
            pool.edit(&pool.request(), &old, &[], &dup),
            Err(Error::Invalid)
        ));
        let other = Pool::new(1, 64 * MIB);
        assert!(matches!(
            other.search(&other.request(), &old, &f.mix, 1),
            Err(Error::Invalid)
        ));
        released(&pool, INDEX);
        released(&other, 0);
    }

    #[test]
    fn progress_negative_control() {
        let mut a = Progress::default();
        a.started[0] = 1;
        a.finished[0] = 1;
        let mut b = a;
        b.finished[0] = 0;
        assert!(!monotone(a, b));
        b.finished[0] = 2;
        assert!(!monotone(a, b));
    }
}
