"""Extend only the 1300 scratch observer. Export IDs in raw hit order."""
from archive import S, observer_inputs
import build
from build_gain import once


def instrument(text):
    start = text.index('    fn hits_near(')
    method = text[start:text.index('\n    }', start)+6]
    method = once(method, 'fn hits_near(\n        &self,',
                  'fn tagged(\n        &self,\n        tags: &mut Vec<[usize; 3]>,')
    marker = '        for_each_pair(&points, |hash, anchor_point| {'
    method = once(method, marker, '''
        let mut pairs = (0..points.len()).flat_map(|a|
            crate::hash::targets(&points, a).take(crate::hash::FAN_OUT).map(move |t| (a, t)));
        for_each_pair(&points, |hash, anchor_point| {
            let Some((a, t)) = pairs.next() else { panic!("pair enumeration") };
            assert_eq!(a, anchor_point);
            assert_eq!(hash, crate::hash::pair_hash(points[a], points[t]));''')
    method = once(method, '                    hits.push(Hit {', '''
                    tags.push([a, t, hash.0 as usize]);
                    hits.push(Hit {''')
    method = once(method, '        hits\n    }', '        assert!(pairs.next().is_none());\n        hits\n    }')
    before, copy = text.split('fn observed_fit(')
    copy = once(copy, 'let mut hits = candidate.hits_near(fitted,', '''let mut tags = Vec::new();
    let mut hits = candidate.tagged(&mut tags, fitted,''')
    copy = once(copy, 'pub struct Fit {', 'pub struct Fit {\n    pub tags: Vec<[usize; 3]>,')
    copy = once(copy, 'Some(Fit { span:', 'Some(Fit { tags, span:')
    return before + 'fn observed_fit(' + copy + "\nimpl Candidate<'_> {\n" + method + '\n}\n'


def generate():
    observer_inputs()
    dest = S / 'source'
    build.generate(dest)
    path = dest / build.CORE / 'search/refine.rs'
    path.write_text(instrument(path.read_text()))
    cli = dest / 'crates/gunfinger/src/main.rs'
    cli.write_text(once(cli.read_text(), '"raw":f.raw', '"tags":f.tags,"raw":f.raw'))


if __name__ == '__main__':
    generate()
