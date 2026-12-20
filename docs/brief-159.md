# Session 159 brief: the website's design

2026-12-20, branch `s159-website-design` from master at `8477cd43`.
Session 158 built the site. Its interactive explanation is the part a
listener or a programmer should want to read in one sitting and pass
on. Keep the structure, the hand, the working figures, the measured
values and the credits. Keep the articles, the personal account,
publication and deployment outside this session.

## First stage

Look at the built home page and guide on a desktop and a phone, in both
colour modes. Assess the writing, typography, spacing, figures and
controls. Try one direction in the real site. Take the same pictures
before and after, from the top and through the whole page, and include
readable views of the figures. Check the interactions. Stop with the
work uncommitted for the user to judge the design.

The home page gave the terminal and the timeline much the same weight.
The phone navigation could take three lines. In the guide a reader met
technical notes before hearing the music, and the long captions made
it hard to find what to try in each figure. The first pass led with
the timeline and put the terminal in a disclosure. It opened the guide
on a match in the set and brought the sound controls forward.

## Second stage

The user approved that direction with two changes.

1. Put the command and its full output first on the home page. Show
   them without a click. Keep the timeline in the guide.
2. Reduce the headings throughout, especially the two opening titles.

Read through the guide, shorten the captions and finish the phone
layouts. Inspect every page and figure state at both widths in both
modes, including the mix, blend, speed ladder, starts and phone text
left to check after session 158. Check the keyboard, reduced motion,
drafts, attribution and privacy. Build, run the site checks, take a
read-only review and address the findings before committing locally.
Keep the first two sets of pictures and take a third set on the final
build. The main session runs the repository checks and merges.

## Decisions

- The command is selectable text. Its output comes from the same
  tracklist as in session 158. Long lines wrap on phones. The timeline
  follows on the home page and introduces the mix in the guide.
- The guide starts at 33:20 with the hits for Kontempt. The picture
  uses the first pass at +2.8%. The opening rounds the fitted
  speed of +2.93% to about 2.9% faster than usual.
- The narrow column is for reading. Plots use the wider page. On a
  phone the navigation scrolls away with the page. The contents list
  opens on request.
- The waveform and spectrogram share a time control. The frequency
  control lets a keyboard user inspect the same levels as a pointer
  user. Moving either control takes over from the pointer.
- Use only the existing approved material. No new audio, measurements,
  experiments, Rust or changes to the publication sources. The rules
  in `docs/website.md` still apply.
