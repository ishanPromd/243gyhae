# STILL ON DUTY — sound direction and sources

Mixed in code by `film/audio.py`: 48 kHz, 24-bit, stereo, about −14 LUFS, peak −1.4 dBFS. No AI-made sound.

## The idea

We hear the world through the body of a girl who is about to die. Rain on her hood, her breath, her heart.

- **World** sounds are laid out in story time and read back through the time controller. When time brakes, the horn, her
  scream and the wheels slow down, sink in pitch and stop. When time restarts they go on from the same instant.
- **Her heart** runs on screen time. It is the only clock left. Every beat is also an animation event: the train jumps
  about 9 cm closer, metal groans, the edges of sight close in, the lens pulses. The beats are the lists `BEATS_FEAR`,
  `BEATS_HELD` and `BEATS_BULLET` in `film/config.py`, so picture and sound cannot drift apart.
- **Loud needs quiet.** The frozen world is about 10 dB under the horn, so each beat is an event. In the last 0.7 s before the
  train reaches her everything drops out except the heart. Then the train hits like a wall.
- No bells, no chimes, no glass sounds.

## Cue sheet

| Time s | What you hear |
|---|---|
| 0.0 | Heavy rain, drops on the hood, tyres on wet road |
| 0.9 | Low drone; the heart starts; a lantern creaks somewhere behind |
| 2.3 – 3.5 | Running boots in water, closer and closer |
| 3.02 | He is right behind her: string scare, sub impact, his breath, her gasp |
| 3.75 – 7.5 | Flight: panicked breath, bicycle at full speed, heart 120 → 150 bpm, strings tighten |
| 6.2 | The ground begins to rumble; crows |
| 6.75 – 7.6 | Skid, wood cracks, the front wheel slams into the hole |
| 8.12, 8.62 | Two yanks: frame rattle, metal, wood. The wheel does not move |
| 8.50 | Train horn, with true Doppler shift, and all brakes screaming |
| 9.3 – 10.15 | Her scream is seized half-way by the freeze; sub impact |
| 10.2 – 21.9 | Ear ringing, near silence, 13 heavy heartbeats; the train groans closer on each one |
| 11.0 | Breath of air as she leaves her body |
| 16.65 | A hand on the rack |
| 17.7 – 20.9 | The keeper: low cello, his lantern |
| 21.9 | Slammed back into her lungs; stretched train, horn and brakes |
| 23.05 | The wheel is torn out of the wood |
| 23.3 – 24.0 | Everything drops away. Only her heart |
| 24.04 | The train |
| 24.1 – 27.0 | Full pass, wheels hammering at the real bogie distances |
| 25.4 – 32 | Gasping, sobbing, the heart slows down |
| 29.07 | The barrier slams down, far too late |
| 30.4 – 31.6 | Four wet steps |
| 32.75 | The lamp goes out and the world with it |
| 33.4 | One last heartbeat in the dark |

## Recordings

Professional recordings from the **Epidemic Sound** effects library, licensed through the producer's own subscription for this
film. The finished mix may be published with the film. **The single recordings may not be passed on**, so they are not in
git and not in the project package; `make_audio.py` looks for them as MP3 files in `output/sfx/` under the names below.
If one is missing the code synthesises a stand-in and says so in the log, so the project always builds, but the result is
weaker than the delivered `still_on_duty.wav`.

| File in `output/sfx/` | Library title | Library id |
|---|---|---|
| `bike_hit.mp3` | Vehicles, Bicycle, Crash, Impact, Hit Wall | 04dc8ade-5878-4a02-94d1-ded771dca277 |
| `bike_rattle.mp3` | Vehicles, Bicycle, Slight Rattle, Handle, Movement, Close | c3734c3a-15f9-4e84-97fb-2ea1a4e53ef3 |
| `bike_ride.mp3` | Vehicles, Bicycle, Pedalling, Road, Fast, Onboard, POV, Looped | 3baf7aa2-f4aa-47c5-897d-efd536428be6 |
| `boom_dark.mp3` | Designed, Boom, Impact, Dark, Cinematic, Low HIt | d106e784-e06e-4673-ae48-a36e145a715d |
| `boom_sub.mp3` | Designed, Boom, Cinematic Booms, Clean Impact, Sub Bass 01 | 95c4ca16-841c-4030-ac26-5893e8a5ba76 |
| `breath_panic.mp3` | Human, Breath, Female, Panicked Breathing | 9ecea716-ac5e-4fe1-9d3e-c7c5e6a69cf8 |
| `cello.mp3` | Musical, Stringed, String Ensemble, Cello, Creepy, Horror 01 | 86209276-8c2c-4d63-b52e-c539694e93ca |
| `crows.mp3` | Birds, Crow, Flock Of Crows, Angry, Cawing | 2a31b297-3fb3-40dc-9ec7-9d83058cb067 |
| `drone.mp3` | Designed, Drone, Deep, Dark, Scary, Horror, Suspense | 806254fa-1e99-4d70-8ddd-05c5c0d33b13 |
| `gasp.mp3` | Voices, Reaction, Female, Gasp 01 | 91eafea5-4043-45ea-a631-57b5c24bd13a |
| `gasp_air.mp3` | Human, Breath, Female, Gasping For Air 01 | 99168a7e-d328-4e06-8647-19d3143a5b5a |
| `gate.mp3` | Doors, Gate, Metal, Yard, Aggressive, Slam | aa7397bd-96d2-4df2-b309-10495870fc9a |
| `ghost_breath.mp3` | Creatures, Ethereal, Ghost, Breath, Reverb 07 | fdb1a443-6e97-49fa-ab2e-22407f3a9396 |
| `heart_fat.mp3` | Human, Heartbeat, Designed, Evil Heartbeat, Fat Bass | 44f4869f-f2d2-4666-b2f5-4c639c60ae91 |
| `horn_freight.mp3` | Trains, Horn, Freight, Horn, Close & Distant, Reverberant | be29879d-3836-4fd8-bbf3-a8a0850ac1e3 |
| `horn_long.mp3` | Trains, Horn, Honk, Burst, Long, Indian 01 | 96f3dc6f-907c-49c0-a624-6561307379a6 |
| `lantern.mp3` | Metal, Handle, Lantern, Squeaks, Moves | c3542b7c-c562-4a45-9023-7a8f6febf49e |
| `metal_groan.mp3` | Metal, Friction, Container, Massive, Creaking, Growling, Spring, Stress, Resonating | 63839014-e1e4-4822-8b33-5ec889b5b92b |
| `rain.mp3` | Rain, General, Heavy Rain, Suburb Driveway, Side Street, Distant Traffic 07 | 6ec2446b-5a2e-4385-ae53-e9bf5b98a4fe |
| `rain_hood.mp3` | Rain, Cloth, Light, Under Umbrella, Close | 6bd4b75b-fb17-4cba-80dd-bcf3c02faca5 |
| `ringing.mp3` | Designed, Tonal, Ear Ringing, High Tone 02 | b5f83a59-9666-4a54-a9ee-f1c4e27306ce |
| `riser_strings.mp3` | Musical, Experimental, Horror, Strings Build Up, Screeching, Dark, Scary, Transition | 06b34f70-1e96-45db-b068-a0859c3d0fd4 |
| `rumble.mp3` | Natural Disaster, Earthquake, Metal Rattle, Resonation, Low Bass, Deep, Vibration, Rumble 02 | e4f37dcb-3b89-4124-91f9-c1f1783ae839 |
| `scream.mp3` | Voices, Scream, Female, Horror 01 | d543f483-0a97-4119-b7d7-d893ac7c26cb |
| `skid.mp3` | Vehicles, Bicycle, BMX, Indoor, Brake Squeak with Skid | bbe3fa7b-13b3-4f45-8fa3-776df4bad59e |
| `sob.mp3` | Voices, Crying, Female, Type 04, Sobbing, Sad 01 | 266cca64-e6b1-4004-9ecf-040085200d3c |
| `steps.mp3` | Footsteps, Human, Layer, Water Puddles, Walk, Close | cf3ec56d-c56d-45fd-9e33-8efc8cc7a63e |
| `stinger.mp3` | Designed, Stinger, String Scare, Impact, Jumpscare, Horror, Variations | 7dc242cb-f2e5-46e0-b983-1b5c33c53e2b |
| `stinger_horn.mp3` | Designed, Stinger, Jump Scare, Horror, Cinematic, Suspenseful Horn, Metallic Impact | 7502244d-41dc-466c-ab23-e64976c393f0 |
| `suck.mp3` | Swooshes, Whoosh, Transitions, Reversed, Low Swoop 01 | f2ad2b05-b6c5-46a9-bfac-cbc22a04ff3c |
| `train_brake.mp3` | Trains, Brake, Brake Squeaks, Screech, High Pitch, Long | e4f32b7d-0f8d-4365-9023-e8bd0f838a4f |
| `train_pass.mp3` | Trains, High Speed, Exterior, Pass By, Intercity Passenger, Fast, Close Distance 02 | d2c9ea1c-c661-4bc9-bd04-63cc691a8b81 |
| `whoosh_big.mp3` | Designed, Whoosh, Massive, Deep, Boom, Pass By 01 | e08613a4-8438-41ef-b013-1986052d4374 |
| `wood.mp3` | Wood, Break, Cracking Wood 01 | 45fb42fa-1ca2-4840-b9f4-990b0b60e518 |
