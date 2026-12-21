# Preparing CLI archives

Use the [source installation](../README.md#getting-started) today.
[Cargo](https://doc.rust-lang.org/cargo/commands/cargo-install.html)
can install this checkout with its lockfile and local core dependency.
The workspace disables registry publication. Once the owner decides to
distribute binaries, offer standalone archives first. They remove Rust,
the linker and the checkout from installation. Keep FFmpeg separate.
A Homebrew tap could add FFmpeg as a dependency and manage upgrades,
but would need a maintained formula and a stable download for every
version. [Homebrew core](https://docs.brew.sh/Acceptable-Formulae)
also has source, licence and release requirements. There is no formula
or download to install here yet.

## Build and check locally

From the checkout root with Python 3.12+ and the native Rust toolchain,
choose a new output directory. For example, on x86-64 Linux run

```sh
python3 scripts/test-package-cli.py
python3 scripts/package-cli.py --target x86_64-unknown-linux-gnu work/cli-linux
cd work/cli-linux
sha256sum --check SHA256SUMS
tar -xzf gunfinger-*.tar.gz
./gunfinger --version
```

On macOS use the matching target below, set
`MACOSX_DEPLOYMENT_TARGET=11.0` for the build and use
`shasum -a 256 -c SHA256SUMS`. Each archive contains only the executable.
The script builds just the locked CLI, strips symbols, checks the
executable format and CPU, extracts it into a temporary home and tests
the version and `identify --help`. To check a set, put each target’s
output in a directory named for its target under `work/packages/` and
run from the checkout root

```sh
python3 scripts/package-cli.py --collect work/packages work/cli-release
```

This checks the file list, versioned names, contents and digests before
writing four archives and a combined `SHA256SUMS`. A checksum detects
corruption. Anyone who can replace both files can also change the checksum.

## Proposed builds

The [runner labels](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)
are native. The [Rust 1.98.0 manifest](https://static.rust-lang.org/dist/channel-rust-1.98.0.toml)
lists toolchains for all four. Check both again before release,
especially [Rust’s support tier](https://doc.rust-lang.org/rustc/platform-support.html)
for Intel Macs.

| Host | Runner | Target |
|---|---|---|
| Apple Silicon | `macos-26` | `aarch64-apple-darwin` |
| Intel Mac | `macos-26-intel` | `x86_64-apple-darwin` |
| Linux x86-64 | `ubuntu-24.04` | `x86_64-unknown-linux-gnu` |
| Linux ARM64 | `ubuntu-24.04-arm` | `aarch64-unknown-linux-gnu` |

- macOS builds target 11.0. The proposed smoke tests run on 26 only.
  No Developer ID signing or notarization is configured.
  [Gatekeeper](https://support.apple.com/en-us/102445) may block a
  downloaded executable. Keep the source route available.
- Linux builds target GNU systems. Plan for Ubuntu 24.04 or compatible
  with [glibc 2.39](https://packages.ubuntu.com/noble/libc6) and
  `libgcc_s.so.1`. No musl build. Check the actual versioned imports
  with `readelf -V gunfinger` and dependencies with `readelf -d gunfinger`
  before claiming a lower minimum. Local builds depend on the build host.
- None of the runner builds has been tried. Before publishing, verify
  the oldest supported systems with FFmpeg and a real installation
  from each downloaded archive, including first and repeated searches.

## Manual workflow

[CLI archives](../.github/workflows/release.yml) accepts only
[manual dispatch](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_dispatch).
A branch or tag push does nothing. The default `test` mode takes no
tag, runs the builds and checks with read access and uploads nothing.

After approval, `draft` requires the default branch and an existing
`vX.Y.Z` tag matching the CLI version and the dispatch commit. Before
dispatch, protect the release tag against updates and deletion. The API
check and draft creation are separate operations. `--verify-tag` checks
existence only. Lightweight tags and a single annotated tag
pointing to the commit are supported. Only draft builds transfer
artifacts between jobs. Only the final job has write permission. It
downloads the checked bundle by ID, checks the digests and tag again,
refuses existing releases and uses
[`gh release create --verify-tag --draft`](https://cli.github.com/manual/gh_release_create).
It never checks out or executes the packaged code.

A failed build or collection stops the draft. An interrupted asset upload
can leave a partial draft. Inspect the release and tag before retrying,
resolve any partial draft by hand and start a fresh run. Never publish
an incomplete set. Before publication, resolve the remote tag to a
commit again and compare it with both the workflow run’s commit and the
full SHA in the draft notes. Stop on any difference. Verify all five
assets, runtime requirements and release notes. The owner still
needs to decide licensing, signing, supported minimum versions and timing.
Check repository history and the source archives GitHub provides with
a release for private material before making anything public.
