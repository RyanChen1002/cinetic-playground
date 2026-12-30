# Updraft · 上海

An original 20-second animated short. An armored pilot skims the Huangpu, banks past the Oriental Pearl Tower and hangs above the observation deck for a beat before climbing out over Pudong.

## Watch

In `results/updraft/`, open **Updraft.mp4** in a video player. To use the offline browser player, open **index.html** and press Play. Keep **Poster.jpg** and the movie beside the HTML file. Neither option needs a development server.

The movie is 1920 × 1080, 60 fps, 1,200 frames, H.264 Rec.709 with stereo AAC at 48 kHz. The soundtrack is instrumental, with no speech.

## How the film works

The film uses [Cinetic Studio](https://github.com/Leonxlnx/cinetic/tree/3f7836b6b7b49f09c4b9768d8930b1ca8004164b/skills/cinetic-studio) from this checkout. Its `stage.py` runs the timeline, interpolates the flight paths, encodes the picture, places and pans the engine cues, normalizes the mix and muxes the MP4. Its `motion.py` aligns the end title. The Python and GLSL files in this folder build and light the 3D scene in an offscreen OpenGL context. HTML only plays the finished file.

| Time | Camera and action |
| --- | --- |
| 0–2.5 s | Start alongside the pilot and pull away into a dive. |
| 2.5–5.5 s | Chase the jet wake just above the water. |
| 5.5–8 s | Track the helmet as the observation decks go by. |
| 8–10.5 s | Orbit the pilot as the music drops and the engines idle. |
| 10.5–13.25 s | Look down past the pilot toward the Pearl and the river. |
| 13.25–16.5 s | Follow the bank into the sunset and the final acceleration. |
| 16.5–20 s | Trace an arc over Pudong and hold on the title. |

Edit the camera and poses in `flight.py`, the pilot and skyline in `pilot.py` and `pudong.py`, the exhaust in `exhaust.py`, the wordmark in `titles.py` and the audio cues in `mix.py`. The skyline compresses distances for the edit. All imagery is modeled or generated in code, with no location photography or character assets.

## Render

From the project root on this Windows machine, the helper uses the project-local tools in `tests/out` and writes a new time-stamped MP4.

```powershell
./tests/updraft/render.ps1
```

For another machine, keep the project layout with `agent`, `tests` and `results` side by side. Use Python 3.12 with the packages below, FFmpeg with libx264 and ffprobe on PATH, and a GPU supporting desktop OpenGL 3.3. The location line uses the system Microsoft YaHei Bold font. Set `UPDRAFT_FONT` to an available Chinese sans-serif font file if needed. The font is not bundled.

```sh
python -m pip install -r tests/updraft/requirements.txt
python tests/updraft/make.py Preview.png --width 640 --stills 0 3.6 7.4 9.2 11.2 14.5 18.2 19
python tests/updraft/make.py MyCut.mp4
```

Use a new output stem for each render. Cinetic saves its picture and cue log in `tests/out/<stem>/` and protects existing files. Add `--width 768 --fps 30` for a quicker proof. A source-only copy can play the new render by naming it `results/updraft/Updraft.mp4`.

## Review and credits

In the full checkout, run the following commands on the delivery.

```sh
python agent/skills/cinetic-studio/scripts/tempo.py results/updraft/Updraft.mp4 --tail 1 --out tests/out/pace-final.json
python agent/skills/cinetic-studio/scripts/review.py results/updraft/Updraft.mp4 --fps 60 --seconds 20 --size 1920x1080 --web --strict-cadence --max-peak -1 --auto --out tests/out/verification
```

The pace review identified a quiet stretch just after 16.5 seconds. The revised flight path carries the exhaust across darker clouds so the pilot stays visible. The last second holds on the title intentionally.

- Original 3D design, animation and lettering for *Updraft*.
- Original instrumental score and jet recordings generated with OpenAI Sound for this short. The mix uses two passes from the effects recording at different speeds, gains and stereo positions.
- Cinetic Studio by Leonxlnx, MIT license. See [LICENSE](../../LICENSE) in the project root.
