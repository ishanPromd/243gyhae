---
name: hyperreal-blender-video
description: Make hyper-realistic "shot on a phone" videos entirely in code with Blender Python (bpy, Cycles) - corridors, rooms, streets, found footage, ghost/horror clips, CCTV-style shots - with real photo-scanned surfaces, real recorded sound synced to the action, mist, practical lighting and blind realism checks by separate agents. Use whenever someone wants a Blender or code-made video that should pass as real footage, asks to make a 3D render "more realistic", "hyper realistic" or "less CG", wants mist, a ghost, better lighting or real sounds in such a video, or pastes a prompt about building a scene in Blender Python and degrading it to look like phone video. Not for AI video generators (text-to-video prompts) or for motion graphics.
---

# Hyper-real video from Blender Python

The aim is a clip a viewer accepts as phone footage. Three things decide that, in this order: **light, surfaces, camera behaviour**. Model detail comes fourth. Spend effort in that order.

`example/` is a complete working project (12 s night corridor: mist, failing lamps, a ghost, a robot vacuum). Read it before writing a new scene and reuse its helpers; its geometry is specific to that corridor.

| Read | When |
|---|---|
| `references/brief.md` | At the start. What to ask or assume, including things people forget to say |
| `references/realism.md` | Before writing the scene, and when anything looks CG |
| `references/pitfalls.md` | Before the first render. Real bugs from past jobs and their fixes |
| `references/inspector.md` | When running the blind check |
| `references/story-and-fear.md` | When there is a story, voices, music, a ghost or a scare |

## Workflow

**1. Brief.** Take what the user gave, fill gaps with the defaults in `brief.md`, and state the assumptions in a few lines. Ask only about what would force a full re-render: the story, the mood of the light, the ending, and the format.

**2. Preflight.** `python scripts/preflight.py` checks modules, cores and disk, and turns a measured frame time into a total. Check now that the texture and sound hosts are reachable, because a blocked host found late costs hours. If one is blocked, ask the user to allow that one host.

**3. One timing file.** Put step times, camera path, moving objects, lamp levels and story events in `motion.py`, as functions of time. Picture, mist and sound all import it, so sync cannot drift. Never copy times elsewhere.

**4. Build at true size, in metres.** Look up real dimensions for the place. Wrong scale is felt before it is noticed.

**5. Real materials and props.** Scan textures with `scripts/fetch_scans.py`; scanned props where a licence allows. Follow the recipe in `realism.md`: scan for fine detail, placed wear for the story of the surface.

**6. Light it as a photographer.** Decide the light before adding props. See "Light" in `realism.md`. Flat, even light is the most common complaint and the most expensive to fix late.

**7. Stills first.** Render 4-5 key frames at about half size and look at each, zoomed in. Show the user a contact sheet and get the light and mood agreed before the long render.

**8. Blind check.** Give stills and a short burst of consecutive frames to a fresh agent that is not told how they were made (`inspector.md`). Fix the top items, then use a new agent for the next round, because one that knows the fixes stops being blind. Two or three rounds is usual. Use agents only if the user is fine with that.

**9. Full render, coarse pass first.** Every 4th frame, then the rest (`render.sh` does this and resumes). Check the coarse pass with `scripts/overview.sh`; a mistake then costs a quarter of the time. Run it detached, and tell the user the real finish time.

**10. Phone look and sound.** These run after the render and take minutes, so adjust grade, grain, mist and mix here without re-rendering.

**11. Deliver.** Check duration, frame count, audio stream and loudness, send the MP4, and report the last inspector's verdict as it was given. List required credits.

## Sound

Real recordings beat synthesis. Cut individual footsteps from a long take, use each one once, and align heel strikes to `motion.py`. Put everything through one short room reverb and one phone-mic chain, so it sounds like one device in one place. Leave out music, risers and stings unless asked: they say "edited". When they are asked for, drive them from one fear curve (`story-and-fear.md`). Licensed files stay out of the repository.

## Honesty

- Say what was only measured and not heard or watched in motion.
- Do not promise that a clip will fool people. Give the inspector's numbers.
- A realistic fake of a real person, brand, crime or news event is a different matter: don't make it. If a clip could be mistaken for a real incident, suggest labelling it as CGI.
