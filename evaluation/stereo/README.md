# Stereo notes

Can a listener time an appearance in the master and later distinguish
the recording? Try the workflow on one ordinary take. Even a take with
no brief appearances is useful. This is a feasibility check only.
Keep all material local, outside the indexed collection, Git and synced
folders. Agree on access and retention before sharing a take locally.

## DJ checklist

1. **Check the recording first.** For example, connect the DDJ-400 and
   use local tracks in rekordbox Performance mode with internal mixing.
   Disable automatic splitting and normalisation. Open REC, select
   Master Out and start recording. Play each side, mix
   both, then keep one playing and cue something distinct on the other
   in headphones with its channel fader down. Stop and play back the
   saved WAV **in Stereo notes** using step 1 on the listener card.
   For this check alone use temporary codes, Exercise and DJ. Check that
   the original opens, plays and seeks. The page accepts RIFF stereo
   integer PCM (format 1), 16 or 24 bit, 8 to 192 kHz. Check the beginning,
   both channels, the blend, headroom and the absence of the cue. Close
   without saving any marks. Fix clipping, gaps or cue bleed before
   proceeding. If the recorder cannot produce a clean compatible WAV,
   stop here.
2. **Mix as usual for about 15 minutes.** Start a fresh WAV before the
   music. Use normal selections, tempo, Master Tempo, EQ and effects.
   No target lengths or logging at the decks. Stop after the tail.
   Keep the first complete take even if nothing went as expected.
   Note technical failures and any advance knowledge of the exercise.
3. **Write private notes after stopping.** For each load you remember,
   record take, deck, exact local file including edit or version, and
   what happened (played, returned, cue only, unsure). Give each file
   a short code. Include the rekordbox version and Master Tempo setting
   if known. History may help but can miss a brief appearance. Keep the
   code-to-path list with the DJ. Keep the original stereo WAV intact,
   including silence. Do not trim, re-encode or move its origin.
4. **Optional exercise, about five minutes.** Only after the ordinary
   take, start another recording and another note sheet. Over a bed,
   cut one tune in clearly for eight bars and leave it out afterwards.
   Try another for sixteen bars in an EQ blend, pull it out, then bring
   it back for longer. Cue a third in headphones only. At 174 BPM in
   4/4 those phrases last roughly 11 and 22 seconds. The listener times
   what came through. Keep this instructed take out of ordinary counts.

See the [DDJ-400 manual, p. 18](https://downloads.support.alphatheta.com/manuals/dj-controllers/DDJ-400/DDJ-400_DRI1551B_manual.pdf#page=18)
and [rekordbox 7 manual, pp. 173–174](https://cdn.rekordbox.com/files/20260409151936/rekordbox7.214_manual_EN.pdf#page=173).
Use the existing setup. The page needs no subscription, installation,
server or build.

## Listener card

Give each listener this section, a neutrally named byte copy of the WAV,
the four page assets (HTML, CSS and both JS files), take code and type,
and their own listener code. Keep the exercise instructions, history,
file list, other marks and search output out of sight. A DJ testing their own take chooses **DJ**. Anyone already
shown the notes chooses **Already informed**. Neither counts as independent.

1. Open [index.html](index.html) directly in a current desktop Chrome
   or Chromium on macOS or Linux (File → Open File, or Ctrl+O / Cmd+O).
   Choose the stereo PCM WAV, enter both codes and roles, leave JSON
   empty and click **Open take**. Use one tab per listener and take.
2. Listen through the **whole** master at normal speed and a comfortable
   fixed level. **K** toggles playback. Click or drag the overview to seek.
   Use **← →** for five seconds and **Shift+← →** for 0.1 second.
   Press **I** for each new audible layer, even an unidentified or quiet
   one. Press **O** when the selected layer disappears. For a blend,
   start the second before ending the first. Click a row or use **[ ]**
   to select the one ending. Stripes indicate an open interval.
   For a return select the closed interval, press **R** at re-entry,
   then **O** at exit. Keep real gaps separate. Returns on the same
   layer must have disjoint best times. Use a new layer if unsure.
3. **A** or **B** replays 2.5 seconds either side of the entrance or
   exit, clipped to the file. Pause, nudge and use **Set in here** or
   **Set out here**. **E** edits the best time and plausible limits
   for each edge. Use broad limits for fades. Record partial elements,
   masking, holes or a boundary cut by the file in notes. Choose
   **Possible** or **Disputed** when support is unclear. **Z** undoes a
   change in this pass. Use **Keys** to view or disable single-character
   shortcuts. Tab and native button activation still work. Use only
   codes in notes. Everything typed goes into the file.
4. **Save copy** often. Click **Download JSON**, then select that download
   in the same dialog to verify it. Choose a private destination and keep
   earlier copies. A download request alone does not establish a save.
   **Resume** by opening the page afresh, choosing the same WAV, codes and
   roles, and selecting the latest verified JSON before **Open take**.
   Drafts resume with open intervals intact. There is no browser storage,
   crash recovery or saved undo history.
5. After full coverage, end all open intervals and choose **Seal first pass**.
   Download and verify as above. Hand off that sealed file unchanged.
   Verification or reopening it starts a separate aided copy. Stop here
   until all listeners have sealed their passes. Log time spent, missing
   stretches and failures separately. If coverage is incomplete, hand off
   a draft with the gaps listed instead of sealing it.
6. **Optional aided pass.** Only now compare with coded DJ notes and
   authorised local source copies. Replay in context. Record the reference
   code, identity status and evidence in **Edit bounds & notes**. For
   example, note paired mix and source landmarks if clear. A known load
   does not establish that it was heard. A shared excerpt may identify
   only a family. Reserve **Exact recording** for independently supported
   versions. Keep headphones-only loads in the DJ notes. Mark an original
   interval **Not heard on review** or **Disputed** if needed. Add missed
   intervals separately. Verify a new **Save copy** for handoff.

## Comparing listeners and handing off

Use a second listener who did not play the set. For two independent
accounts both listeners must be independent of the performance and each
other. Keep separate folders. Before revealing file notes, have a
coordinator revisit one-listener marks, uncertain splits, mismatched
edges and a few randomly chosen blank stretches with context. Preserve
each sealed file. Record any follow-up separately. After individual aided
passes, record linked listener and interval codes, proposed bounds,
identity evidence, disagreements and reasons in a separate reconciliation
sheet. Ask another listener to check difficult cases without suggestions,
or retain them as unresolved. Never average conflicting versions or
resolve the timing from a title.

Keep the master, take and listener roles, coverage, review minutes,
sealed and aided JSONs and reconciliation together privately. Restrict
the separate load and path key to the DJ or authorised custodian. Check
whether the effort, agreement and ability to distinguish versions justify
a longer take. Stereo alone cannot establish fader state, every masked
layer, exact absence or the version behind identical material. Limit the
result to timing if identity remains uncertain.

No search or scoring is part of this pilot. Before any future comparison,
settle roles and permissions, freeze truth, index, rules and comparison,
and meet the [evaluation requirements](../../docs/evaluation.md)
and [D1, D5 and D6](../../docs/decisions-queue.md). Keep this pilot
separate from confirmation. Compare default and shifted on the same
unedited master. Account separately for the following outcomes.

- For each 10–25 s episode, check local supporting evidence, uncertain
  bounds, returns, eligibility and misses by both rules. A name elsewhere
  in the set cannot locate a teaser. A duration crossing a cutoff remains
  uncertain.
- Over the entire ordinary take, count added and lost correct names,
  added and removed wrong names and unresolved changes per ordinary hour.
  A later return can erase a gain. A wrong version alongside a correct
  name still counts. An unmarked layer alone cannot prove a wrong name.

See the [format and checks](format.md) and the [research question](../../docs/publication/paper/open-questions.md).
