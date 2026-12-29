use std::cell::RefCell;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Condvar, Mutex, MutexGuard};
use std::time::Duration;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Unit {
    Copy,
    Prefix,
    Count,
    Fill,
    Rank,
    Compact,
    Merge,
    Dispatch,
    Frame,
    Anchor,
    Posting,
    Chain,
    Refine,
    FitPosting,
    Group,
    Compare,
    Publish,
}

const N: usize = Unit::Publish as usize + 1;

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum State {
    #[default]
    Ready,
    Running,
    Stopping,
    Cancelled,
    Failed,
    Complete,
}

#[derive(Default, Debug, Clone, Copy, PartialEq, Eq)]
pub struct Progress {
    pub state: State,
    pub started: [usize; N],
    pub after_stop: [usize; N],
    pub finished: [usize; N],
    pub draining: [usize; N],
    pub rungs: usize,
    pub window_bytes: usize,
    pub buffers: [usize; 4],
    pub unavailable: bool,
}

#[derive(Default)]
pub struct Meter {
    counts: Mutex<(usize, usize)>,
}

fn lock<T>(m: &Mutex<T>) -> MutexGuard<'_, T> {
    m.lock().unwrap_or_else(std::sync::PoisonError::into_inner)
}

impl Meter {
    pub fn counts(&self) -> (usize, usize) {
        *lock(&self.counts)
    }

    pub fn hand_off(&self) -> Suspended<'_> {
        lock(&self.counts).0 -= 1;
        Suspended(self)
    }

    fn start(&self) {
        let mut counts = lock(&self.counts);
        counts.0 += 1;
        counts.1 = counts.1.max(counts.0);
    }

    pub fn working(&self) -> Active<'_> {
        self.start();
        Active(self)
    }
}

pub struct Suspended<'a>(&'a Meter);

impl Drop for Suspended<'_> {
    fn drop(&mut self) {
        self.0.start();
    }
}

pub struct Active<'a>(&'a Meter);

impl Drop for Active<'_> {
    fn drop(&mut self) {
        lock(&self.0.counts).0 -= 1;
    }
}

#[derive(Default)]
struct Status {
    progress: Progress,
    pause: Option<(Unit, usize)>,
    paused: bool,
}

pub struct Request {
    pub meter: Arc<Meter>,
    status: Mutex<Status>,
    changed: Condvar,
    stop: AtomicBool,
    pub fail_spawn_at: Option<usize>,
}

impl Request {
    pub fn new(meter: Arc<Meter>) -> Self {
        Self {
            meter,
            status: Mutex::default(),
            changed: Condvar::new(),
            stop: AtomicBool::new(false),
            fail_spawn_at: None,
        }
    }

    pub fn read(&self) -> Progress {
        lock(&self.status).progress
    }

    pub fn admit<T, E>(
        &self,
        reserve: impl FnOnce() -> Result<T, E>,
        cancelled: E,
        invalid: E,
    ) -> Result<T, E> {
        let mut s = lock(&self.status);
        match s.progress.state {
            State::Ready => {}
            State::Cancelled => return Err(cancelled),
            _ => return Err(invalid),
        }
        let result = reserve();
        s.progress.state = if result.is_ok() {
            State::Running
        } else {
            State::Failed
        };
        self.changed.notify_all();
        result
    }

    pub fn cancel(&self) -> bool {
        let mut s = lock(&self.status);
        s.progress.state = match s.progress.state {
            State::Ready => State::Cancelled,
            State::Running => {
                for i in 0..N {
                    s.progress.draining[i] = s.progress.started[i] - s.progress.finished[i];
                }
                State::Stopping
            }
            _ => return false,
        };
        self.stop.store(true, Ordering::Release);
        self.changed.notify_all();
        true
    }

    pub fn unavailable(&self) {
        let mut s = lock(&self.status);
        s.progress.unavailable = true;
        self.stop.store(true, Ordering::Release);
        self.changed.notify_all();
    }

    pub fn window(&self, bytes: usize) {
        let mut s = lock(&self.status);
        s.progress.window_bytes = s.progress.window_bytes.max(bytes);
    }

    pub fn observe<T>(&self, slot: usize, v: &Vec<T>) {
        let mut s = lock(&self.status);
        let b = &mut s.progress.buffers[slot];
        *b = (*b).max(v.capacity() * size_of::<T>());
    }

    pub fn rung(&self) {
        let mut s = lock(&self.status);
        if s.progress.state == State::Running && !s.progress.unavailable {
            s.progress.rungs += 1;
        }
    }

    // Decide under the request lock. Dispose of the rejected value outside
    // that lock while its worker and scratch are still charged.
    pub fn finish<T, E>(
        &self,
        result: Result<T, E>,
        cancelled: E,
        unavailable: E,
        release: impl FnOnce(),
    ) -> Result<T, E> {
        let mut s = lock(&self.status);
        let discard = if s.progress.state == State::Stopping {
            Some((State::Cancelled, cancelled))
        } else if s.progress.unavailable {
            Some((State::Failed, unavailable))
        } else {
            None
        };
        let (state, result) = if let Some((state, error)) = discard {
            s.progress.state = State::Stopping;
            drop(s);
            drop(result);
            s = lock(&self.status);
            (state, Err(error))
        } else if result.is_err() {
            (State::Failed, result)
        } else {
            (State::Complete, result)
        };
        release();
        s.progress.state = state;
        self.changed.notify_all();
        result
    }

    // Test interlock. Hold an admitted unit while another thread inspects or cancels.
    pub fn pause(&self, unit: Unit, nth: usize) {
        lock(&self.status).pause = Some((unit, nth));
    }

    pub fn wait(&self) -> bool {
        let s = lock(&self.status);
        let (s, _) = self
            .changed
            .wait_timeout_while(s, Duration::from_secs(30), |s| {
                matches!(s.progress.state, State::Ready | State::Running)
                    && !s.paused
                    && !s.progress.unavailable
            })
            .unwrap_or_else(std::sync::PoisonError::into_inner);
        s.paused
    }

    pub fn release(&self) {
        lock(&self.status).pause = None;
        self.changed.notify_all();
    }
}

// The pinned signatures cannot carry a context. Install one on each scoped worker.
thread_local! {
    static CURRENT: RefCell<Option<Arc<Request>>> = const { RefCell::new(None) };
}

pub fn current() -> Option<Arc<Request>> {
    CURRENT.with_borrow(Clone::clone)
}

pub fn scoped<T>(request: Option<Arc<Request>>, f: impl FnOnce() -> T) -> T {
    struct Restore(Option<Arc<Request>>);
    impl Drop for Restore {
        fn drop(&mut self) {
            CURRENT.replace(self.0.take());
        }
    }
    let _reset = Restore(CURRENT.replace(request));
    f()
}

pub fn stopped() -> bool {
    CURRENT.with_borrow(|r| r.as_ref().is_some_and(|r| r.stop.load(Ordering::Acquire)))
}

pub struct InFlight(Option<Arc<Request>>, usize);

impl Drop for InFlight {
    fn drop(&mut self) {
        if let Some(r) = &self.0 {
            let mut s = lock(&r.status);
            s.progress.finished[self.1] += 1;
            if s.progress.state == State::Stopping {
                s.progress.after_stop[self.1] += 1;
            }
        }
    }
}

pub fn enter(unit: Unit) -> Option<InFlight> {
    let i = unit as usize;
    let request = current();
    if let Some(r) = &request {
        let mut s = lock(&r.status);
        if s.progress.state != State::Running || s.progress.unavailable {
            return None;
        }
        s.progress.started[i] += 1;
        if s.pause == Some((unit, s.progress.started[i])) {
            s.paused = true;
            r.changed.notify_all();
            let (after, timeout) = r
                .changed
                .wait_timeout_while(s, Duration::from_secs(30), |s| {
                    s.pause.is_some()
                        && s.progress.state == State::Running
                        && !s.progress.unavailable
                })
                .unwrap_or_else(std::sync::PoisonError::into_inner);
            if timeout.timed_out() {
                drop(after);
                r.unavailable();
            }
        }
    }
    Some(InFlight(request, i))
}
