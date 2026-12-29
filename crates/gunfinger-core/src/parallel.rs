//! One worker per item, on scoped threads.

use std::sync::OnceLock;
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::thread;
use std::{io, panic};

/// A one-way stop request. Share by reference, or via an Arc for unscoped callers.
#[derive(Default)]
pub struct Cancellation(AtomicBool);

impl Cancellation {
    pub fn cancel(&self) {
        self.0.store(true, Ordering::Release);
    }
}

#[derive(Debug, thiserror::Error)]
pub enum SearchError {
    #[error("identification cancelled")]
    Cancelled,
    #[error("could not start a search worker: {0}. Retry with fewer jobs or free system resources")]
    Start(#[source] io::Error),
}

#[cfg(test)]
type Hook<'a> = dyn Fn(&str) -> io::Result<()> + Sync + 'a;

// The first failed launch stops this call alone, even if several calls
// share the caller's cancellation flag. Only the coordinator writes it.
#[derive(Default)]
pub(crate) struct SearchControl<'a> {
    cancel: Option<&'a Cancellation>,
    failure: OnceLock<io::Error>,
    #[cfg(test)]
    pub(crate) hook: Option<&'a Hook<'a>>,
}

pub(crate) static UNINTERRUPTED: SearchControl<'static> = SearchControl {
    cancel: None,
    failure: OnceLock::new(),
    #[cfg(test)]
    hook: None,
};

impl<'a> SearchControl<'a> {
    pub(crate) fn new(cancel: &'a Cancellation) -> Self {
        Self {
            cancel: Some(cancel),
            ..Self::default()
        }
    }

    pub(crate) fn stopped(&self) -> bool {
        self.cancel
            .is_some_and(|flag| flag.0.load(Ordering::Acquire) || self.failure.get().is_some())
    }

    // Stopped loops can leave private buffers incomplete. Only this
    // decision after all joins and grouping can publish a result.
    pub(crate) fn finish<T>(self, answer: T) -> Result<T, SearchError> {
        #[cfg(test)]
        self.visit("return");
        if let Some(error) = self.failure.into_inner() {
            Err(SearchError::Start(error))
        } else if self
            .cancel
            .is_some_and(|flag| flag.0.load(Ordering::Acquire))
        {
            Err(SearchError::Cancelled)
        } else {
            Ok(answer)
        }
    }

    #[cfg(test)]
    pub(crate) fn visit(&self, point: &str) {
        if let Some(hook) = self.hook {
            hook(point).unwrap();
        }
    }
}

/// Applies `work` to every item on `jobs` threads, each thread taking the
/// next unprocessed item. Results come back in item order. A panic in `work`
/// is re-raised on the calling thread.
pub fn map_in_order<T: Sync, R: Send>(
    items: &[T],
    jobs: usize,
    work: impl Fn(&T) -> R + Sync,
) -> Vec<R> {
    map_in_order_with(items, jobs, || (), |(), item| work(item))
}

/// Like `map_in_order`, giving each thread a scratch value made once by
/// `make_scratch` and passed to `work` for every item the thread takes: a
/// buffer reused from item to item instead of allocated for each.
pub fn map_in_order_with<T: Sync, S, R: Send>(
    items: &[T],
    jobs: usize,
    make_scratch: impl Fn() -> S + Sync,
    work: impl Fn(&mut S, &T) -> R + Sync,
) -> Vec<R> {
    UNINTERRUPTED.map(items, jobs, make_scratch, work)
}

impl SearchControl<'_> {
    pub(crate) fn map<T: Sync, S, R: Send>(
        &self,
        items: &[T],
        jobs: usize,
        make_scratch: impl Fn() -> S + Sync,
        work: impl Fn(&mut S, &T) -> R + Sync,
    ) -> Vec<R> {
        let next = AtomicUsize::new(0);
        let worker = || {
            let mut done = Vec::new();
            if self.stopped() {
                return done;
            }
            let mut scratch = make_scratch();
            while !self.stopped() {
                let position = next.fetch_add(1, Ordering::Relaxed);
                let Some(item) = items.get(position) else {
                    break;
                };
                if self.stopped() {
                    break;
                }
                done.push((position, work(&mut scratch, item)));
            }
            #[cfg(test)]
            self.visit("retired");
            done
        };
        let mut results = thread::scope(|scope| {
            let mut workers = Vec::new();
            for _ in 0..jobs.clamp(1, items.len().max(1)) {
                if self.stopped() {
                    break;
                }
                let start = || {
                    #[cfg(test)]
                    if let Some(hook) = self.hook {
                        hook("start")?;
                    }
                    thread::Builder::new().spawn_scoped(scope, worker)
                };
                match start() {
                    Ok(handle) => workers.push(handle),
                    Err(error) => {
                        if self.cancel.is_some() {
                            let _ = self.failure.set(error);
                            #[cfg(test)]
                            self.visit("failed");
                        } else if workers.is_empty() {
                            // Infallible low-level callers can finish the queue
                            // here if no worker could start.
                            return worker();
                        }
                        break;
                    }
                }
            }
            let mut results = Vec::new();
            let mut panicked = None;
            for handle in workers {
                match handle.join() {
                    Ok(done) => results.extend(done),
                    Err(payload) => panicked = Some(payload),
                }
            }
            if let Some(payload) = panicked {
                panic::resume_unwind(payload);
            }
            results
        });
        if self.stopped() {
            return Vec::new();
        }
        results.sort_by_key(|(position, _)| *position);
        results.into_iter().map(|(_, result)| result).collect()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn results_keep_the_order_of_the_items() {
        let items: Vec<u64> = (0..100).collect();

        let squares = map_in_order(&items, 7, |item| item * item);

        assert_eq!(
            squares,
            items.iter().map(|item| item * item).collect::<Vec<_>>()
        );
    }

    #[test]
    fn each_thread_keeps_its_scratch_from_item_to_item() {
        let items: Vec<u64> = (0..100).collect();

        let seen = map_in_order_with(&items, 3, Vec::new, |seen: &mut Vec<u64>, item| {
            seen.push(*item);
            seen.len()
        });

        // Three threads share the items, so 100 items reach their scratch
        // values with 100 pushes in all.
        assert_eq!(seen.len(), 100);
        assert!(seen.iter().filter(|&&count| count == 1).count() <= 3);
    }

    #[test]
    fn cancellation_discards_the_private_answer_before_returning() {
        let cancel = Cancellation::default();
        let control = SearchControl::new(&cancel);
        let value = std::sync::Arc::new(());
        cancel.cancel();
        let result = control.finish(value.clone());
        assert_eq!(std::sync::Arc::strong_count(&value), 1);
        assert!(matches!(result, Err(SearchError::Cancelled)));
    }

    #[test]
    fn worker_panic_is_resumed_after_join_even_if_the_next_start_fails() {
        let cancel = Cancellation::default();
        let mut control = SearchControl::new(&cancel);
        let entered = std::sync::Barrier::new(2);
        let starts = AtomicUsize::new(0);
        let hook = |point: &str| {
            if point == "start" && starts.fetch_add(1, Ordering::SeqCst) == 1 {
                entered.wait();
                return Err(io::Error::other("no thread"));
            }
            Ok(())
        };
        control.hook = Some(&hook);
        let result = panic::catch_unwind(panic::AssertUnwindSafe(|| {
            control.map(
                &[1, 2],
                2,
                || (),
                |(), _| {
                    entered.wait();
                    panic!("worker panic");
                },
            )
        }));
        assert_eq!(
            result.unwrap_err().downcast_ref::<&str>(),
            Some(&"worker panic")
        );
    }

    #[test]
    fn no_items_need_no_work() {
        let items: [u8; 0] = [];

        assert!(map_in_order(&items, 4, |item| *item).is_empty());
    }
}
