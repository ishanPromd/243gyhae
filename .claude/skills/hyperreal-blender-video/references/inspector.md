# Blind inspector

Put only the images and clip in a new folder with neutral names. The agent must not see scripts, earlier reports or the word "render". Use a new agent each round.

Prompt:

> You are judging whether footage is authentic. Look ONLY inside FOLDER; do not open or search anything else, and do not try to find out where the files came from. still_1..N are frames, in order, from one N-second vertical video said to be shot on a phone in PLACE. clip.mp4 is a short excerpt; use it only for movement and frame-to-frame stability. View every still at full size and zoom into what bothers you. Report: (1) a verdict per still with confidence %, separately for feed speed and paused/zoomed; (2) at most 8 giveaways ranked by strength: which still, where, what is wrong, what reality would show; (3) what already convinces and should be left alone. Be blunt.

Using the result:
- Fix by rank, not by ease. Protect everything in list 3.
- Include at least 1 s of consecutive frames: flicker does not show in stills.
- Treat it as advice. Verify a claim in the image before a costly change.
- Agents see frames, not playback, and cannot hear. Tell the user so and pass on the numbers unchanged.
- Expect "paused and zoomed" to stay high. Feed speed is the useful target.
- Stop when a round finds only small things, or the gain is not worth another render.
