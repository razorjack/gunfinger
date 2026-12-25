use super::*;
use crate::export::{entries, tracklist};
use crate::output::{ReportFormat, render as output};
use crate::report::{Report, SharedWith};
use crate::style::{ColorChoice, Style};
use crate::table::tests::report;

fn tags(artist: &str, title: &str) -> PlayTags {
    PlayTags {
        artist: Some(artist.into()),
        title: Some(title.into()),
        album: None,
    }
}

fn pair(first: PlayTags, second: PlayTags) -> Report {
    let mut r = report();
    r.plays.truncate(1);
    r.query.duration_seconds = 41.0;
    let a = &mut r.plays[0];
    a.same_audio.clear();
    a.track_start_seconds = 0.0;
    a.segments[0].track_start_seconds = 0.0;
    a.tags = Some(first);
    let mut b = a.clone();
    b.asset = "b.wav".into();
    b.hits -= 1;
    b.tags = Some(second);
    r.plays.push(b);
    r
}

fn copy(r: &mut Report, asset: &str, tags: PlayTags) {
    r.plays[0].same_audio.push(asset.into());
    r.plays[0].same_audio_tags.insert(asset.into(), tags);
}

fn text(r: &Report) -> String {
    tracklist(r, |_| panic!("unexpected live probe"))
}

fn saved(json: &serde_json::Value, name: &str) -> Report {
    let path = std::env::temp_dir().join(format!("gunfinger-{name}-{}.json", std::process::id()));
    std::fs::write(&path, json.to_string()).unwrap();
    let r = Report::read(&path).unwrap();
    std::fs::remove_file(path).unwrap();
    r
}

fn context(mut r: Report, relation: &str) -> Report {
    let b = &mut r.plays[1];
    match relation {
        "aligned" => (),
        "family" | "verified" => {
            let other = r.plays.pop().unwrap();
            copy(&mut r, &other.asset, other.tags.unwrap());
        }
        "offset_group" | "offset_separate" | "overlap_only" => b.track_start_seconds += 32.0,
        "bridge" => {
            b.track_start_seconds += 8.0;
            let mut middle = r.plays[0].clone();
            middle.asset = "middle.wav".into();
            middle.track_start_seconds += 4.0;
            middle.confidence = Level::Possible;
            r.plays.push(middle);
        }
        "possible_joined" => b.confidence = Level::Possible,
        "contained_hidden" => {
            b.confidence = Level::Possible;
            b.track_start_seconds += 32.0;
            return saved(&serde_json::to_value(r).unwrap(), "contained");
        }
        "disjoint" => {
            b.start_seconds += 41.0;
            b.end_seconds += 41.0;
            b.segments[0].start_seconds += 41.0;
            b.segments[0].end_seconds += 41.0;
            r.query.duration_seconds = 82.0;
        }
        "different_layer" => {
            b.under = Some(SharedWith {
                play: 1,
                asset: "a.wav".into(),
            });
            r.under = Some(r.plays.split_off(1));
        }
        _ => panic!("unknown relationship {relation}"),
    }
    r
}

#[test]
fn synthetic_display_cases() {
    check_display_cases(
        r#"["GF001","aligned","join",false,"Alpha & Beta","Tune","Alpha and Beta","Tune"]
["GF002","family","keep",true,"Alpha","Tune","Alpha","Other"]
["GF003","disjoint","keep",false,"Alpha","Tune","Beta","Other"]"#,
        3,
    );
}

// Gunfinger-cases.jsonl, supplied metadata study, revision 1. Each row has
// ID, assumed context, proposed rule or keep, original warning, then two
// artist/title pairs. Both kinds of keep must remain visible. Verified audio
// has no separate representation, so use a saved copy. Optional plus and
// glyph changes stay visible, including any differing title.
#[cfg(feature = "private-tests")]
#[test]
fn private_authored_display_cases() {
    let path =
        std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("src/export/credits/cases.jsonl");
    let cases = std::fs::read_to_string(path)
        .expect("authored cases.jsonl required. For fixtures run scripts/check-public.sh");
    check_display_cases(&cases, 310);
}

fn check_display_cases(cases: &str, count: usize) {
    type Case<'a> = (
        &'a str,
        &'a str,
        &'a str,
        bool,
        Option<String>,
        Option<String>,
        Option<String>,
        Option<String>,
    );
    assert_eq!(cases.lines().count(), count);
    for (n, line) in cases.lines().enumerate() {
        let (id, relation, rule, warn, a, t, b, u): Case = serde_json::from_str(line).unwrap();
        assert_eq!(id, format!("GF{:03}", n + 1));
        for field in [&a, &b, &t, &u].into_iter().flatten() {
            assert_eq!(key(field), key(&key(field)), "{id}");
        }
        let first = PlayTags {
            artist: a,
            title: t,
            album: None,
        };
        let second = PlayTags {
            artist: b,
            title: u,
            album: None,
        };
        let separate = matches!(
            relation,
            "disjoint" | "different_layer" | "overlap_only" | "offset_separate"
        );
        let omitted = relation == "contained_hidden";
        let collapse = match rule {
            "surface" | "join" | "feature" | "version" => true,
            "keep" | "uncertain" | "defer-plus" | "defer-glyph" => false,
            _ => panic!("{id} {rule}"),
        };
        let warning = warn || rule.starts_with("defer-") && first.title != second.title;
        for (x, y) in [(&first, &second), (&second, &first)] {
            if omitted && x != &first {
                continue;
            }
            let r = context(pair(x.clone(), y.clone()), relation);
            let line = text(&r);
            assert_eq!(
                line.lines().count(),
                if separate { 2 } else { 1 },
                "{id} {line}"
            );
            assert_eq!(
                line.contains("  ("),
                !collapse && !separate && !omitted,
                "{id} {line}"
            );
            assert_eq!(
                line.contains("disagree:") || line.contains("version unspecified"),
                warning,
                "{id} {line}"
            );
            assert_eq!(
                line.contains("possible alternative:"),
                relation == "possible_joined" && !collapse,
                "{id} {line}"
            );
            assert_eq!(
                line.contains("(under 1.)"),
                relation == "different_layer",
                "{id} {line}"
            );
            assert_eq!(line, text(&r), "{id}");
        }
    }
}

#[test]
fn a_single_credit_can_use_the_full_title_when_it_already_includes_the_artist() {
    let credit = tags("Kraken", "Kraken - Side Effects (Teebee Remix)");
    let mut r = pair(credit.clone(), credit);
    let expected = " 1.    0:00  Kraken - Side Effects (Teebee Remix)\n";
    assert_eq!(text(&r), expected);
    r.plays.truncate(1);
    assert_eq!(text(&r), expected);
}

#[test]
fn flattened_fields_and_repeated_prefixes_cannot_hide_a_title() {
    let r = pair(tags("Alpha - Beta", "Song"), tags("Alpha", "Beta - Song"));
    assert_eq!(
        text(&r),
        " 1.    0:00  artist=\"Alpha - Beta\" title=\"Song\"  (titles disagree: artist=\"Alpha\" title=\"Beta - Song\")\n"
    );
    let r = context(
        pair(
            tags("Kraken", "Kraken - Dominion"),
            tags("Kraken", "Dominion"),
        ),
        "family",
    );
    assert_eq!(
        text(&r),
        " 1.    0:00  artist=\"Kraken\" title=\"Kraken - Dominion\"  (titles disagree: Kraken - Dominion)\n"
    );
}

#[test]
fn a_preferred_spelling_is_a_whole_observation_at_the_highest_tier() {
    let mut r = pair(
        tags("STAKKA & SKYNET", "Clockwork"),
        tags("Stakka and Skynet", "CLOCKWORK"),
    );
    copy(&mut r, "nice.wav", tags("Stakka and Skynet", "Clockwork"));
    assert_eq!(text(&r), " 1.    0:00  Stakka and Skynet - Clockwork\n");
    r.plays[0].same_audio_tags.clear();
    r.plays[1].confidence = Level::Possible;
    r.plays[1].tags = Some(tags("Stakka & Skynet", "Clockwork"));
    assert_eq!(text(&r), " 1.    0:00  STAKKA & SKYNET - Clockwork\n");
    r.plays[1].tags = Some(tags("Stakka & Skynet", "Clockwork (VIP)"));
    assert_eq!(
        text(&r),
        " 1.    0:00  STAKKA & SKYNET - Clockwork  (possible alternative: Stakka & Skynet - Clockwork (VIP))\n"
    );
}

#[test]
fn multiple_copies_can_disagree_without_a_primary_title() {
    let mut r = pair(tags("Artist", " \t"), tags("Beta", "Other"));
    r.plays[1].confidence = Level::Weak;
    copy(&mut r, "z", tags("Artist", "Tune (VIP)"));
    copy(&mut r, "a", tags("Artist", "Tune (Remix)"));
    copy(&mut r, "b", tags("Artist", "Tune [Remix]"));
    copy(&mut r, "c", tags("Other", ""));
    assert_eq!(
        text(&r),
        " 1.    0:00  file=\"a.wav\"  (also: Artist - Tune (Remix))  (versions disagree: Artist - Tune (VIP))  (possible alternative: Beta - Other)\n"
    );
}

#[test]
fn live_and_file_names_never_resolve_or_create_a_conflict() {
    let mut r = pair(PlayTags::default(), tags("Artist", "Tune"));
    r.plays[0].tags = None;
    assert_eq!(
        tracklist(&r, |_| tags("Artist", "Artist - Other")),
        " 1.    0:00  artist=\"Artist\" title=\"Artist - Other\" (live tags)  (also: Artist - Tune)\n"
    );
    r.plays[1].tags = Some(PlayTags::default());
    r.plays[1].asset = "other/a.wav".into();
    assert_eq!(
        tracklist(&r, |_| PlayTags::default()),
        " 1.    0:00  file=\"a.wav\"  (also: file=\"other/a.wav\")\n"
    );
}

#[test]
fn a_chain_is_not_direct_support_in_any_order() {
    let mut r = pair(tags("Alpha & Beta", "Tune"), tags("Alpha and Beta", "Tune"));
    r.plays[1].track_start_seconds = 4.0;
    let mut third = r.plays[1].clone();
    third.asset = "c.wav".into();
    third.tags = Some(tags("Alpha&Beta", "Tune"));
    third.track_start_seconds = 8.0;
    third.hits -= 1;
    r.plays.push(third);
    for _ in 0..3 {
        for _ in 0..2 {
            assert_eq!(entries(&r).len(), 1);
            assert_eq!(
                text(&r),
                " 1.    0:00  Alpha & Beta - Tune  (also credited as: Alpha and Beta - Tune)  (also credited as: Alpha&Beta - Tune)\n"
            );
            r.plays.swap(0, 1);
        }
        r.plays.rotate_left(1);
    }
}

#[test]
fn the_overlap_must_include_confident_segments() {
    let mut r = pair(tags("Alpha & Beta", "Tune"), tags("Alpha and Beta", "Tune"));
    let mut end = r.plays[0].segments[0].clone();
    end.start_seconds = 30.0;
    end.track_start_seconds = 30.0 * end.speed;
    r.plays[0].segments[0].end_seconds = 10.0;
    r.plays[0].segments.push(end);
    r.plays[1].segments[0].start_seconds = 10.0;
    r.plays[1].segments[0].track_start_seconds = 10.0 * r.plays[1].speed;
    r.plays[1].segments[0].end_seconds = 30.0;
    assert!(text(&r).contains("also credited as"));
    r.plays[1].segments[0].end_seconds += 1.0;
    assert!(!text(&r).contains("also"));
    r.plays[1].segments[0].confidence = Level::Possible;
    assert!(text(&r).contains("also credited as"));
}

#[test]
fn legacy_positions_default_to_zero_only_for_the_old_formats() {
    let r = pair(tags("Alpha & Beta", "Tune"), tags("Alpha and Beta", "Tune"));
    let show = |report: &Report, format| {
        output(report, format, Style::for_stdout(ColorChoice::Never)).unwrap()
    };
    for version in [2, 3] {
        let mut json = serde_json::to_value(&r).unwrap();
        json["schema_version"] = version.into();
        let full = saved(&json, "positions");
        assert_eq!(text(&full), text(&r));
        assert_eq!(text(&full), " 1.    0:00  Alpha & Beta - Tune\n");
        for segment in [false, true] {
            let mut missing = json.clone();
            let play = &mut missing["plays"][0];
            let item = if segment {
                &mut play["segments"][0]
            } else {
                play
            };
            item.as_object_mut().unwrap().remove("track_start_seconds");
            let legacy = saved(&missing, "positions");
            assert!(text(&legacy).contains("also credited as"));
            for format in [
                ReportFormat::Json,
                ReportFormat::Csv,
                ReportFormat::Cue,
                ReportFormat::Human,
                ReportFormat::Timeline,
            ] {
                assert_eq!(show(&full, format), show(&legacy, format));
            }
        }
    }
}

#[test]
fn a_warning_survives_when_the_representatives_would_agree() {
    // The aligned copies put the guest in different fields. The third play
    // has another artist and agrees only with the first title.
    let mut r = pair(tags("Alpha feat. Solo", "Tune"), tags("Other", "Tune"));
    copy(&mut r, "copy.wav", tags("Alpha", "Tune (ft Solo)"));
    let line = text(&r);
    assert!(line.contains("Alpha feat. Solo - Tune"), "{line}");
    assert!(line.contains("Alpha - Tune (ft Solo)"), "{line}");
    assert!(line.contains("titles disagree: Other - Tune"), "{line}");
}

#[test]
fn escaped_controls_and_literal_escapes_remain_distinct() {
    let r = pair(
        tags("A\r\nB", "x\u{1b}\u{202e}"),
        tags("A\r\nB", r"x\u{1b}\u{202e}"),
    );
    let line = text(&r);
    assert_eq!(line.lines().count(), 1);
    assert!(line.contains(r"A\u{d}\u{a}B - x\u{1b}\u{202e}"), "{line}");
    assert!(line.contains(r"x\\u{1b}\\u{202e}"), "{line}");
    let r = pair(PlayTags::default(), tags("", r#"file="a.wav""#));
    assert_eq!(
        text(&r),
        " 1.    0:00  file=\"a.wav\"  (also: title=\"file=\\\"a.wav\\\"\")\n"
    );
}

#[test]
fn an_under_entry_only_compares_its_own_plays_and_keeps_its_parent() {
    let mut r = pair(tags("Alpha & Beta", "Tune"), tags("Alpha and Beta", "Tune"));
    let mut later = r.plays[0].clone();
    later.asset = "third.wav".into();
    later.start_seconds = 22.0;
    later.end_seconds = 63.0;
    r.plays.push(later);
    let mut under = r.plays[..2].to_vec();
    for p in &mut under {
        p.under = Some(SharedWith {
            play: 3,
            asset: "third.wav".into(),
        });
    }
    r.under = Some(under);
    assert_eq!(
        text(&r),
        " 1.    0:00  Alpha & Beta - Tune\n 2.    0:00  Alpha & Beta - Tune (under 3.)\n 3.    0:22  Alpha & Beta - Tune\n"
    );
}

#[test]
fn direct_alignment_uses_the_same_origin_limit_for_both_speeds() {
    let mut r = pair(tags("Alpha & Beta", "Tune"), tags("Alpha and Beta", "Tune"));
    r.plays[1].speed = 0.95;
    r.plays[1].track_start_seconds = 4.75;
    assert!(!text(&r).contains("also"));
    r.plays[1].track_start_seconds += 0.001;
    assert_eq!(entries(&r).len(), 2);
    r.plays[1].track_start_seconds = 0.0;
    r.plays[1].track_end_seconds = 0.0;
    assert!(text(&r).contains("also credited as"));
}

#[test]
fn the_earlier_possible_play_still_sets_the_cue_time() {
    let mut r = pair(tags("Artist", "Track \"One\""), tags("Artist", "Other"));
    r.plays[0].start_seconds = 10.0;
    r.plays[0].segments[0].start_seconds = 10.0;
    r.plays[0].track_start_seconds = 10.3;
    r.plays[1].confidence = Level::Possible;
    copy(&mut r, "copy.wav", tags("Artist", "Third"));
    let show = |format| output(&r, format, Style::for_stdout(ColorChoice::Never)).unwrap();
    assert_eq!(
        text(&r),
        " 1.    0:00  Artist - Track \"One\"  (titles disagree: Artist - Third)  (possible alternative: Artist - Other)\n"
    );
    assert_eq!(
        show(ReportFormat::Cue),
        "REM COMMENT \"gunfinger identify\"\nFILE \"mix.wav\" WAVE\n  TRACK 01 AUDIO\n    TITLE \"Track 'One'\"\n    PERFORMER \"Artist\"\n    INDEX 01 00:00:00\n"
    );
    assert_eq!(show(ReportFormat::Csv).lines().count(), 3);
    let json: serde_json::Value = serde_json::from_str(&show(ReportFormat::Json)).unwrap();
    assert_eq!(
        json["plays"][0]["same_audio_tags"]["copy.wav"]["title"],
        "Third"
    );
    assert_eq!(json["plays"][1]["confidence"], "possible");
}

#[test]
fn credits_keep_their_own_owner_even_when_the_path_recurs() {
    let mut r = pair(tags("Axis", "First"), tags("Axis", "Second"));
    r.plays[1].asset = r.plays[0].asset.clone();
    assert_eq!(
        output(
            &r,
            ReportFormat::Tracklist,
            Style::for_stdout(ColorChoice::Never)
        )
        .unwrap(),
        " 1.    0:00  Axis - First  (titles disagree: Axis - Second)\n"
    );
}

#[test]
fn an_aligned_possible_intro_cannot_support_a_later_credit() {
    let mut r = pair(tags("Alpha & Beta", "Tune"), tags("Alpha and Beta", "Tune"));
    for (play, position) in r.plays.iter_mut().zip([40.0, 70.0]) {
        play.speed = 1.0;
        play.end_seconds = 60.0;
        play.track_end_seconds = position + 20.0;
        let intro = &mut play.segments[0];
        intro.speed = 1.0;
        intro.end_seconds = 20.0;
        intro.track_end_seconds = 20.0;
        intro.confidence = Level::Possible;
        let mut later = intro.clone();
        later.confidence = Level::Confident;
        later.start_seconds = 40.0;
        later.end_seconds = 60.0;
        later.track_start_seconds = position;
        later.track_end_seconds = position + 20.0;
        play.segments.push(later);
    }
    assert_eq!(entries(&r).len(), 1);
    assert!(text(&r).contains("also credited as"));
    r.plays[1].segments[1].track_start_seconds = 45.0;
    assert!(!text(&r).contains("also"));
}

#[test]
fn a_year_does_not_confirm_a_remixer_in_either_order() {
    let a = "Tune (2020 Remix)";
    let b = "Tune (Remixed by 2020)";
    for (first, second) in [(a, b), (b, a)] {
        let r = context(pair(tags("Axis", first), tags("Axis", second)), "family");
        let line = text(&r);
        assert!(
            line.contains(a) && line.contains(b) && line.contains("titles disagree"),
            "{line}"
        );
    }
}

#[test]
fn the_soft_hyphen_in_a_competing_title_is_visible() {
    let r = context(
        pair(tags("Kraken", "Dominion"), tags("Kraken", "Do\u{ad}minion")),
        "family",
    );
    assert_eq!(
        text(&r),
        " 1.    0:00  Kraken - Dominion  (titles disagree: Kraken - Do\\u{ad}minion)\n"
    );
}

#[test]
fn blank_unicode_fields_are_absent_but_embedded_spaces_stay_distinct() {
    let mut r = context(
        pair(tags("\u{2003}", "First Tune"), tags("Artist", "\u{2003}")),
        "family",
    );
    assert_eq!(text(&r), " 1.    0:00  First Tune\n");
    copy(&mut r, "third.wav", tags("", "First\u{2003}Tune"));
    assert!(text(&r).contains("titles disagree"));
}
