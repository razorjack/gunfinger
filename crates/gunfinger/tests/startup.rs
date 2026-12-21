#![allow(clippy::unwrap_used)]

use std::fs;
use std::path::Path;
use std::process::Command;

fn cli(home: &Path) -> Command {
    let mut command = Command::new(env!("CARGO_BIN_EXE_gunfinger"));
    command
        .current_dir(home)
        .env_clear()
        .env("HOME", home)
        .env("XDG_CONFIG_HOME", home.join("my settings"))
        .env("PATH", home.join("no tools"));
    command
}

#[test]
fn missing_library_help_matches_the_command_and_the_selected_file() {
    let home = Path::new(env!("CARGO_TARGET_TMPDIR")).join("missing library");
    fs::create_dir_all(&home).unwrap();
    fs::write(home.join("other.toml"), "").unwrap();
    for (command, usage) in [
        ("index", "gunfinger index <LIBRARY>"),
        ("prune", "gunfinger prune --library <LIBRARY>"),
    ] {
        let output = cli(&home)
            .args(["--config", "other.toml", command])
            .output()
            .unwrap();
        assert!(!output.status.success());
        let error = String::from_utf8_lossy(&output.stderr);
        assert!(error.contains(usage), "{error}");
        assert!(error.contains("other.toml"), "{error}");
    }
}

#[test]
fn doctor_shows_where_it_looked_in_a_fresh_shell() {
    let home = Path::new(env!("CARGO_TARGET_TMPDIR")).join("fresh shell");
    fs::create_dir_all(&home).unwrap();
    let output = cli(&home).arg("doctor").output().unwrap();
    assert!(!output.status.success());
    let report = String::from_utf8_lossy(&output.stdout);
    for expected in [
        "my settings/gunfinger/config.toml",
        "fresh shell/work/peaks",
        "ffmpeg not found",
        "ffprobe not found",
        "brew install ffmpeg",
        "sudo apt install ffmpeg",
    ] {
        assert!(report.contains(expected), "{report}");
    }
}

#[test]
fn indexing_advice_keeps_the_selected_store_and_mentions_overrides() {
    let home = Path::new(env!("CARGO_TARGET_TMPDIR")).join("custom settings");
    fs::create_dir_all(&home).unwrap();
    fs::write(home.join("second.toml"), "max_track = \"15:00\"").unwrap();
    let output = cli(&home)
        .args([
            "--config",
            "second.toml",
            "stats",
            "--peaks-dir",
            "My Peaks",
        ])
        .output()
        .unwrap();
    assert!(!output.status.success());
    let error = String::from_utf8_lossy(&output.stderr)
        .split_whitespace()
        .collect::<Vec<_>>()
        .join(" ");
    for expected in [
        "--config, --min-track and --max-track",
        "gunfinger doctor --peaks-dir 'My Peaks'",
        "gunfinger index --peaks-dir 'My Peaks' -- <LIBRARY>",
    ] {
        assert!(error.contains(expected), "{error}");
    }
}
