# Story, voices, human reactions and adaptive sound

Read when the clip has a story, voices, music or a scare. A full working project that does all of this is `blender/vacuum-3am/` in this repository (it follows the same file layout as `example/`).

## Story
- The first frame carries the hook as a readable line and shows the strange thing already happening.
- Give the person filming a reason to talk. A phone call works: the other voice asks the viewer's questions, hears what he cannot see, and ends in silence.
- One rule per beat: something is wrong, then worse, then silence. Put the quietest moment right before and right after the loudest.
- Let the picture contradict the words ("That's not me." - lights fail). Do not explain the threat.
- Write lines people say when scared: short, repeated, unfinished. A person in shock stops answering.

## A real fright, in order (what the camera does)
1. **0.15-0.25 s: nothing, then a flinch.** Phone snatched up and towards the chest, tilted 6-8 degrees. A reaction at 0.0 s looks animated.
2. **0.3-1.4 s: stumbling back.** 3-4 uneven steps of 0.25-0.35 m, each with its own jolt. The aim is lost: floor, wall, sky. Losing the subject from the frame is what makes it real.
3. **A hard stop** against something with its own sound (railing, wall).
4. **1.8-2.5 s: finds it again**, overshoots, corrects. Then freeze: 6-10 Hz tremor (about 0.3 degrees), breath held, then shaky breathing that moves the phone.
5. Later shocks get smaller, faster flinches and less room to retreat.

Build it from a list of aims with `settle()` (overshooting spring) plus one step list. Keep everything before the scare numerically identical if those frames are already rendered, and check that with a script.

## One fear curve
Put `fear(t)` (0..1) in `motion.py`. Everything follows it:
- **Heart:** a list of beats. At the shock it misses a beat, one heavy thud, then races from 120 to about 165 per minute. The same list shakes the picture slightly and triggers the sound. In a blackout let it be the only sound.
- **Hands and breath:** tremor size and breath times.
- **Music as layers**, each with the fear level where it enters: low bed (always, opens up in tone), metal groans from .4, sub pulse from .5, strings and circling whispers from .66. Cut to near silence where the light dies.
- **Haunting sounds have a place** in the scene (humming from the dark end, breathing behind the shoulder), not just volume.

Then print a table per second (total, music, heart) and speech-over-rest per line. Aim for 6 dB or more on lines that carry the story, 3 dB in a panic. If music hides words, lower only its 300-4000 Hz range while someone speaks.

## Voices
- Generate 4-6 takes a line, more expressive settings for fear. Check each with speech recognition, compare length and pitch, and check the final mix again, line by line.
- After the shock add an irregular 5-7 Hz tremble (small time warp, no vocoder) and more whisper.
- Lines may overlap a little, as on a real call, but not on the key words.

## Reading the figure
- Ask the inspector what the figure could be mistaken for. A flat dark shape can read as religious dress; show hair, arms, fabric. Check that no post or pipe lines up above a head (reads as a hanging) and that no reflection looks like a blade or a body.
- When a head tilts, long hair must still hang straight down (shape key).
