# Ball videos: how the queue works

- `python3 make.py plan --taken "<ISO times, comma separated>" --count N` prints the next free slots, with the video number, posting time and caption.
- `python3 make.py render <number> <folder>` makes that video (about 1 minute), a `.check.png` strip of 10 frames, and prints a line with `"ok": true` if length, size and ball count are right.
- Slots are 13:00 and 20:00 UK time, or 09:00 and 13:00 on Sundays. Each slot always has the same video number, so nothing repeats and no record has to be kept.
- Videos 1-100 are the original set. From 101 on, each number makes a new video.
- Buffer allows 10 scheduled posts. Keep at most 8 on TikTok, so other automations always have room.
- Add `--youtube` to `plan` for YouTube Shorts: one a day at 18:00 UK, the same video as that day's first TikTok. Buffer's free plan allows 1 Short per 24 hours.
- If a press misses the balls, `render` retries by itself with a round, turning frame.

## Daily challenge series (from 24 Dec 2026)
- Each day's first TikTok slot and its YouTube Short are a numbered challenge round (`R1`, `R2`, ...): guess the number, gold ball with 5 lives, or colour battle. The second TikTok slot stays a plain video, as a comparison.
- `make.py` picks the round's format from the date and `weights.json`. `review` updates that file from view counts; new weights must start after the last day already queued, because queued videos are already made.
- Never change old entries in `weights.json`: that would change which round belongs to which day.
- `font.ttf` is Archivo Black (SIL Open Font License, see font-LICENSE.txt).
