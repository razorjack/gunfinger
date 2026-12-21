//! Tracklist names within one visible entry (ADR 0030). Never used to form entries.
mod grammar;
#[cfg(test)]
mod tests;

use std::cmp::Reverse;

use unicode_normalization::UnicodeNormalization;

use super::Entry;
use crate::names::TrackName;
use crate::report::{FoundPlay, Level, PlayTags, SAME_RECORDING_SECONDS, Segment};

#[derive(PartialEq, Eq)]
enum Source {
    Stored,
    Live,
    File,
}

struct Observation<'a> {
    owner: &'a FoundPlay,
    asset: &'a str,
    source: Source,
    artist: Option<String>,
    title: String,
    key: Key,
}

#[derive(PartialEq, Eq, Debug)]
struct Key {
    artist: Option<String>,
    title: String,
}

fn layout(text: &str) -> String {
    text.split([' ', '\t', '\u{a0}', '\u{202f}'])
        .filter(|s| !s.is_empty())
        .collect::<Vec<_>>()
        .join(" ")
}

fn key(text: &str) -> String {
    layout(&text.nfc().collect::<String>())
        .to_lowercase()
        .nfc()
        .collect()
}

fn disruptive(c: char) -> bool {
    c.is_control()
        || matches!(c, '\u{ad}' | '\u{61c}' | '\u{200b}' | '\u{200e}' | '\u{200f}' |
        '\u{2028}'..='\u{202e}' | '\u{2060}' | '\u{2066}'..='\u{2069}' | '\u{feff}' | '\u{fffd}')
}

fn escape(text: &str, multiple: bool) -> String {
    let mut result = String::new();
    for c in text.chars() {
        if c == '\\' {
            result.push_str("\\\\");
        } else if disruptive(c)
            || multiple
                && matches!(c, '\u{200c}' | '\u{200d}' | '\u{fe00}'..='\u{fe0f}' | '\u{e0100}'..='\u{e01ef}')
        {
            result.extend(c.escape_unicode());
        } else {
            result.push(c);
        }
    }
    result
}

fn uniform_case(text: &str) -> bool {
    let upper = text.chars().filter(|c| c.is_uppercase()).count();
    let lower = text.chars().filter(|c| c.is_lowercase()).count();
    upper + lower >= 8 && (upper == 0 || lower == 0)
}

impl<'a> Observation<'a> {
    fn new(owner: &'a FoundPlay, asset: &'a str, tags: &PlayTags, mut source: Source) -> Self {
        let mut artist = tags.artist.clone().filter(|s| !s.trim().is_empty());
        let title = tags
            .title
            .clone()
            .filter(|s| !s.trim().is_empty())
            .unwrap_or_else(|| {
                source = Source::File;
                artist = None;
                TrackName::from_file_name(asset).title
            });
        let key = Key {
            artist: artist.as_deref().map(key),
            title: key(&title),
        };
        Self {
            owner,
            asset,
            source,
            artist,
            title,
            key,
        }
    }

    fn rank(&self) -> impl Ord {
        let fields = self.artist.iter().chain([&self.title]);
        (
            Reverse(self.owner.confidence),
            fields.clone().any(|s| s.contains(disruptive)),
            fields.clone().any(|s| layout(s) != *s),
            fields.filter(|s| uniform_case(s)).count(),
        )
    }

    fn label(&self, multiple: bool) -> String {
        if self.source == Source::File && multiple {
            return format!("file={:?}", self.asset);
        }
        let title = escape(&self.title, multiple);
        let ambiguous = |s: &str| {
            multiple
                && (s.contains(" - ")
                    || s.starts_with("artist=")
                    || s.starts_with("title=")
                    || s.starts_with("file=")
                    || s.ends_with(" (live tags)"))
        };
        let mut label = match self.artist.as_deref() {
            Some(artist) if ambiguous(artist) || ambiguous(&self.title) => {
                format!("artist={artist:?} title={:?}", self.title)
            }
            Some(artist)
                if self
                    .title
                    .strip_prefix(artist)
                    .is_some_and(|s| s.starts_with(" - ")) =>
            {
                title
            }
            Some(artist) => format!("{} - {title}", escape(artist, multiple)),
            None if ambiguous(&self.title) => format!("title={:?}", self.title),
            None => title,
        };
        if self.source == Source::Live {
            label.push_str(" (live tags)");
        }
        label
    }
}

fn observations<'a>(
    entry: &Entry<'a>,
    live: &mut impl FnMut(&str) -> PlayTags,
) -> Vec<Observation<'a>> {
    let mut names = Vec::new();
    for &play in &entry.plays {
        names.push(match &play.tags {
            Some(tags) => Observation::new(play, &play.asset, tags, Source::Stored),
            None => Observation::new(play, &play.asset, &live(&play.asset), Source::Live),
        });
        for (asset, tags) in &play.same_audio_tags {
            let copy = Observation::new(play, asset, tags, Source::Stored);
            if copy.source != Source::File {
                names.push(copy);
            }
        }
    }
    names
}

fn compare(a: &Observation, b: &Observation) -> Decision {
    if a.source != Source::Stored || b.source != Source::Stored {
        return Decision::Also;
    }
    if a.key == b.key {
        return Decision::Same;
    }
    if a.owner.confidence != Level::Confident || b.owner.confidence != Level::Confident {
        return Decision::Also;
    }
    grammar::compare(&a.key, &b.key, aligned(a.owner, b.owner))
}

fn aligned(a: &FoundPlay, b: &FoundPlay) -> bool {
    a.positions_known
        && b.positions_known
        && a.track_start_seconds < a.track_end_seconds
        && b.track_start_seconds < b.track_end_seconds
        && a.same_recording(b)
        && a.segments.iter().any(|first| {
            b.segments
                .iter()
                .any(|second| aligned_segments(first, second))
        })
}

// The play origin can come from an earlier, possible segment. Check the
// lines that actually support the common interval too.
fn aligned_segments(a: &Segment, b: &Segment) -> bool {
    let origin = |s: &Segment| s.start_seconds - s.track_start_seconds / s.speed;
    a.confidence == Level::Confident
        && b.confidence == Level::Confident
        && a.track_start_seconds < a.track_end_seconds
        && b.track_start_seconds < b.track_end_seconds
        && a.start_seconds.max(b.start_seconds) < a.end_seconds.min(b.end_seconds)
        && (origin(a) - origin(b)).abs() <= SAME_RECORDING_SECONDS
}

#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Debug)]
enum Decision {
    Same,
    Also,
    Credit,
    Unspecified,
    Versions,
    Titles,
}

// Connectivity alone never licenses dropping a name. Count each member's
// direct neighbours, including exact repetitions with different owners.
fn components(names: &[Observation]) -> Vec<usize> {
    let n = names.len();
    let mut group: Vec<_> = (0..n).collect();
    let mut degree = vec![0; n];
    for i in 0..n {
        for j in 0..i {
            if compare(&names[i], &names[j]) == Decision::Same {
                degree[i] += 1;
                degree[j] += 1;
                let (from, to) = (group[i], group[j]);
                if from != to {
                    for id in &mut group {
                        if *id == from {
                            *id = to;
                        }
                    }
                }
            }
        }
    }
    let mut size = vec![0; n];
    for &id in &group {
        size[id] += 1;
    }
    let mut complete = vec![true; n];
    for (i, &id) in group.iter().enumerate() {
        complete[id] &= degree[i] + 1 == size[id];
    }
    for i in 0..n {
        if !complete[group[i]] {
            group[i] = spelling(names, i);
        }
    }
    group
}

fn spelling(names: &[Observation], i: usize) -> usize {
    if names[i].source != Source::Stored {
        return i;
    }
    names[..i]
        .iter()
        .position(|other| other.source == Source::Stored && other.key == names[i].key)
        .unwrap_or(i)
}

struct Group {
    leader: usize,
    members: Vec<usize>,
    note: Decision,
}

fn groups(names: &[Observation], ids: &[usize]) -> Vec<Group> {
    let mut groups: Vec<Group> = Vec::new();
    for (i, &id) in ids.iter().enumerate() {
        if let Some(group) = groups.iter_mut().find(|g| ids[g.leader] == id) {
            group.members.push(i);
            if names[i].rank() < names[group.leader].rank() {
                group.leader = i;
            }
        } else {
            groups.push(Group {
                leader: i,
                members: vec![i],
                note: Decision::Same,
            });
        }
    }
    groups
}

fn annotate(names: &[Observation], groups: &mut [Group]) -> bool {
    let mut hidden = false;
    for i in 0..groups.len() {
        for j in 0..i {
            let shown = compare(&names[groups[i].leader], &names[groups[j].leader]);
            let mut note = shown;
            for &a in &groups[i].members {
                for &b in &groups[j].members {
                    let decision = compare(&names[a], &names[b]);
                    if decision > Decision::Credit && shown != decision {
                        hidden = true;
                    }
                    note = note.max(decision);
                }
            }
            groups[i].note = groups[i].note.max(note);
        }
    }
    hidden
}

fn labels(names: &[Observation]) -> Vec<Group> {
    let mut shown = groups(names, &components(names));
    if annotate(names, &mut shown) {
        // A different spelling could hide the two titles behind a warning.
        // Fall back to field equality, retaining every distinct witness.
        let ids: Vec<_> = (0..names.len()).map(|i| spelling(names, i)).collect();
        shown = groups(names, &ids);
        annotate(names, &mut shown);
    }
    shown
}

pub(super) fn render(entry: &Entry, live: &mut impl FnMut(&str) -> PlayTags) -> String {
    let names = observations(entry, live);
    let shown = labels(&names);
    let mut line = names[shown[0].leader].label(shown.len() > 1);
    for group in &shown[1..] {
        let name = &names[group.leader];
        let reason = if name.owner.confidence == Level::Confident {
            match group.note {
                Decision::Titles => "titles disagree",
                Decision::Versions => "versions disagree",
                Decision::Unspecified => "version unspecified on one file",
                Decision::Same | Decision::Credit => "also credited as",
                Decision::Also => "also",
            }
        } else {
            "possible alternative"
        };
        line.push_str(&format!("  ({reason}: {})", name.label(true)));
    }
    line
}
