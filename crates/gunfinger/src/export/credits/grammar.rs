//! Paired readings of field keys. No parsed fragment is printed on its own.

use super::{Decision, Key, disruptive};

pub(super) fn compare(a: &Key, b: &Key, aligned: bool) -> Decision {
    let same_title = a.title == b.title;
    let left = version(&a.title);
    let right = version(&b.title);
    let difference = match (left, right) {
        _ if same_title => Decision::Credit,
        (Some((x, v)), Some((y, w))) if x == y && v != w => Decision::Versions,
        (Some((x, _)), None) if x == b.title => Decision::Unspecified,
        (None, Some((y, _))) if y == a.title => Decision::Unspecified,
        _ => Decision::Titles,
    };
    let (Some(artist), Some(other)) = (&a.artist, &b.artist) else {
        return difference;
    };
    if !aligned
        || [artist, other, &a.title, &b.title]
            .iter()
            .any(|s| s.contains(disruptive))
    {
        return difference;
    }
    let same_version = left.is_some() && left == right;
    let first = guest(artist, &a.title);
    let second = guest(other, &b.title);
    match (first, second) {
        (Some((main, base, who)), Some((m, t, w)))
            if base == t && phrase(main, m) && phrase(who, w) =>
        {
            Decision::Same
        }
        (None, None)
            if (same_title || same_version)
                && !has_role(artist)
                && !has_role(other)
                && phrase(artist, other) =>
        {
            Decision::Same
        }
        _ if same_version => Decision::Credit,
        _ => difference,
    }
}

fn phrase(a: &str, b: &str) -> bool {
    a == b || join(a).is_some_and(|pair| Some(pair) == join(b))
}

fn join(text: &str) -> Option<(&str, &str)> {
    if text.contains(['/', '\\', ',', ';', '(', ')', '[', ']', '+'])
        || text.split(' ').any(|word| {
            matches!(
                word,
                "x" | "vs"
                    | "vs."
                    | "versus"
                    | "with"
                    | "meets"
                    | "presents"
                    | "pres."
                    | "alongside"
            )
        })
    {
        return None;
    }
    let (left, right) = text.split_once('&').or_else(|| text.split_once(" and "))?;
    let parts = (left.trim_end_matches(' '), right.trim_start_matches(' '));
    for part in [parts.0, parts.1] {
        if part.contains('&')
            || words(part).any(|word| word == "and")
            || part.chars().filter(|c| c.is_alphabetic()).count() < 3
        {
            return None;
        }
    }
    Some(parts)
}

fn words(text: &str) -> impl Iterator<Item = &str> {
    text.split(|c: char| !c.is_alphanumeric() && c != '_')
}

fn enclosure(text: &str) -> Option<(&str, &str)> {
    let (base, content) = if let Some(inner) = text.strip_suffix(')') {
        inner.split_once(" (")?
    } else {
        text.strip_suffix(']')?.split_once(" [")?
    };
    if [base, content]
        .iter()
        .any(|s| s.is_empty() || s.contains(['(', ')', '[', ']']))
    {
        return None;
    }
    Some((base, content))
}

fn role(word: &str) -> bool {
    matches!(
        word,
        "feat" | "feat." | "feat:" | "ft" | "ft." | "featuring"
    )
}

fn has_role(text: &str) -> bool {
    text.split(' ').any(role)
}

fn featured(content: &str) -> Option<&str> {
    let (word, name) = content.split_once(' ')?;
    role(word).then_some(name.trim_matches(' '))
}

fn guest<'a>(artist: &'a str, title: &'a str) -> Option<(&'a str, &'a str, &'a str)> {
    let parts = if let Some((base, who)) =
        enclosure(title).and_then(|(base, s)| Some((base, featured(s)?)))
    {
        (artist, base, who)
    } else if let Some((main, s)) = enclosure(artist) {
        (main, title, featured(s)?)
    } else {
        let (space, who) = artist
            .match_indices(' ')
            .find_map(|(i, _)| Some((i, featured(&artist[i + 1..])?)))?;
        (&artist[..space], title, who)
    };
    for part in [parts.0, parts.1, parts.2] {
        if part.is_empty() || has_role(part) || part.contains(['(', ')', '[', ']']) {
            return None;
        }
    }
    Some(parts)
}

#[derive(PartialEq, Eq, Clone, Copy)]
enum Version<'a> {
    Literal(&'a str),
    Remix(Option<&'a str>),
}

fn version(title: &str) -> Option<(&str, Version<'_>)> {
    let (base, suffix) = if title.contains(['(', ')', '[', ']']) {
        enclosure(title)?
    } else {
        title.split_once(" - ")?
    };
    if base.is_empty()
        || base.contains(" - ")
        || suffix.contains(" - ")
        || suffix.trim() != suffix
        || has_role(suffix)
    {
        return None;
    }
    let kind = match suffix {
        "original mix"
        | "original"
        | "extended mix"
        | "radio edit"
        | "club mix"
        | "instrumental"
        | "vocal mix"
        | "dub"
        | "dub mix"
        | "rework"
        | "edit"
        | "vip"
        | "vip mix"
        | "bootleg"
        | "mashup"
        | "remaster"
        | "re-recording"
        | "live"
        | "demo"
        | "dubplate"
        | "alternate take"
        | "anniversary edition" => Version::Literal(suffix),
        "remix" | "rmx" => Version::Remix(None),
        _ => {
            let name = if let Some(name) = suffix.strip_prefix("remixed by ") {
                name
            } else {
                let name = suffix
                    .strip_suffix(" remix")
                    .or_else(|| suffix.strip_suffix(" rmx"))?;
                // A year or edition number need not be a remixer.
                if name.chars().all(char::is_numeric) {
                    return None;
                }
                name
            };
            if !name.contains(char::is_alphanumeric)
                || words(name).any(|word| {
                    matches!(
                        word,
                        "remix"
                            | "rmx"
                            | "remixed"
                            | "vip"
                            | "edit"
                            | "dub"
                            | "mix"
                            | "remaster"
                            | "live"
                            | "bootleg"
                            | "rework"
                            | "by"
                    )
                })
            {
                return None;
            }
            Version::Remix(Some(name))
        }
    };
    Some((base, kind))
}
