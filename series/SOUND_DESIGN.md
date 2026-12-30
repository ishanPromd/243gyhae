# Sound design

## Measured reference mixes
| Reel | Integrated | Loudness range | True peak | Shape |
|---|---|---|---|---|
| 01 | -6.9 LUFS | 9.2 LU | +6.6 dBTP | Very hot; decoded peaks exceed full scale |
| 04 | -14.4 LUFS | 12.8 LU | +1.3 dBTP | Quiet scene, near-silent heartbeat, loud middle, soft end |
| 05 | -14.1 LUFS | 7.3 LU | 0.0 dBTP | Three deliberate silences between loud blocks |

Loudness does not follow views in this tiny sample. Do not copy reel 01's clipping.

## What to learn
1. **Remove the world before the event.** Reel 04 drops ambience entirely and leaves four heartbeat hits (9.49, 9.83, 10.47, 10.79 s), then 10 near-silent frames.
2. **Silence is punctuation.** Reel 05 goes quiet at f162-169, f242-257 and f266-274, each just before or after new information.
3. **Low end carries dread, midrange carries comedy.** Reel 01 is about 95% below 200 Hz from 4 to 8 s, then flips to bright voices at 9.17 s. Phones lose that low end, so always layer something audible at 400-2,500 Hz.
4. **Pulse holds a wait.** Reel 05 ticks about ten times per second from 14.8 to 17.1 s over a held pose.

## Our mix
- One ambience bed 18-24 dB below the main hit, plus one distant detail.
- Foley on every contact, transient aligned within one frame. Vary repeats by +/-1.5 dB and +/-40 cents.
- 4-10 near-silent frames before the decisive event; let the small payoff sound land alone.
- No music by default. No laugh track.
- Pan follows screen position, at most 35%. Bass mono. Check in mono.
- Target -16 to -14 LUFS, true peak at or below -1 dBTP, re-measured after AAC encoding.

## Energy map
0 = near silence, 5 = biggest hit. Example: `2 2 3 4 0 5 1`. Only one 5 per episode.

## Sources
1. **Mixkit Sound Effects Free License** (read 2026-12-30): commercial and social media use allowed inside a larger work; no redistribution alone, as stock, in a template or with source files; no claiming ownership. Hence no raw files in this public repository.
2. **Connector catalog (Epidemic Sound titles):** better umbrella and rain recordings, but commercial terms through the connector are not confirmed. Do not use until they are.
3. **Local synthesis:** always available. Mark as `synth`.
