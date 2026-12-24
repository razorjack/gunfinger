//! Free space on the volume receiving a render batch, store or saved index.

use std::io;
use std::path::Path;

pub const GIB: u64 = 1 << 30;

pub fn require(destination: &Path, bytes: u64) -> Result<(), String> {
    let free = available(destination).map_err(|error| {
        format!(
            "cannot check free space for {}: {error}",
            destination.display()
        )
    })?;
    if free < bytes {
        return Err(format!(
            "{} has {free} bytes free, need at least {bytes}. Choose a larger volume or review scripts/session-storage.py cleanup --dry-run",
            destination.display()
        ));
    }
    Ok(())
}

fn available(destination: &Path) -> io::Result<u64> {
    let absolute = std::path::absolute(destination)?;
    for directory in absolute.ancestors() {
        match rustix::fs::statvfs(directory) {
            Ok(stats) => return Ok(stats.f_bavail.saturating_mul(stats.f_frsize)),
            Err(rustix::io::Errno::NOENT) => continue,
            Err(error) => return Err(error.into()),
        }
    }
    Err(io::ErrorKind::NotFound.into())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn checks_the_existing_parent_without_creating_output() {
        let path = Path::new("new-session-storage-fixture/subdir");
        require(path, 0).unwrap();
        let error = require(path, u64::MAX).unwrap_err();
        assert!(error.contains("bytes free"));
        assert!(!path.exists());
    }
}
