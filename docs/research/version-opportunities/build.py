"""Compile the same client with and without observations in disposable copies."""
from pathlib import Path
import shutil
import subprocess
import sys


def observe(src):
    refine = src / 'search/refine.rs'
    code = refine.read_text()
    for before, after in [
        ('struct Measured {', 'struct Measured {\n    anchors: Vec<f64>,'),
        ('window: line[0].window,', '''window: line[0].window,
                anchors: line.iter().map(|h| h.query_frame).collect(),'''),
        ('    Some(Detection {', '    let result = Detection {'),
        ('''    })
}

/// A candidate being measured''', '''    };
    let windows: Vec<_> = measured.iter().map(|w| (w.window, &w.anchors)).collect();
    println!("F_samples {:?} | {:?} | {:?}", result, fitted.at(0.0) * profile.hop as f64, windows);
    Some(result)
}

/// A candidate being measured'''),
    ]:
        if code.count(before) != 1:
            raise ValueError('refinement changed')
        code = code.replace(before, after)
    refine.write_text(code)
    index = src / 'index.rs'
    code = index.read_text()
    start = code.index('pub fn skipping_fullest(')
    at = code.index('match self.longest_kept(share)', start)
    index.write_text(code[:at] + 'println!("K {:?}", self.longest_kept(share));\n        ' + code[at:])


def build(root):
    root.mkdir()
    core = root / 'crates/gunfinger-core'
    shutil.copytree('crates/gunfinger-core/src', core / 'src')
    shutil.copy('crates/gunfinger-core/Cargo.toml', core)
    shutil.copy('Cargo.lock', root)
    manifest = Path('Cargo.toml').read_text()
    (root / 'Cargo.toml').write_text(manifest.replace(', "crates/gunfinger", "crates/gunfinger-eval"', ''))
    for binary in ('clean', 'trace'):
        if binary == 'trace':
            observe(core / 'src')
        subprocess.run(['cargo', 'build', '--offline', '--release', '--lib',
                        '--target-dir', root / 'target'], cwd=root, check=True)
        lib = root / 'target/release'
        subprocess.run(['rustc', '--edition=2024', '-O', '-Dwarnings',
                        Path(__file__).with_name('probe.rs'), '--extern',
                        f'gunfinger_core={lib}/libgunfinger_core.rlib',
                        '-L', f'dependency={lib}/deps', '-o', root / binary], check=True)


if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve())
