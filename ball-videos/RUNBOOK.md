# Ball videos: how the queue works

- `python3 make.py plan --taken "<ISO times, comma separated>" --count N` prints the next free slots, with the video number, posting time and caption.
- `python3 make.py render <number> <folder>` makes that video (about 1 minute), a `.check.png` strip of 10 frames, and prints a line with `"ok": true` if length, size and ball count are right.
- Slots are 13:00 and 20:00 UK time, or 09:00 and 13:00 on Sundays. Each slot always has the same video number, so nothing repeats and no record has to be kept.
- Videos 1-100 are the original set. From 101 on, each number makes a new video.
- Buffer allows 10 scheduled posts. Keep at most 8 on TikTok, so other automations always have room.
