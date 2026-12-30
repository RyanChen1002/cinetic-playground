# After Rain

A 10-second 1080p24 OpenGL animation. The person is a textured, rigged 3D model. His face and phone grip still look stylized. See the [asset credits](../../results/after-rain/CREDITS.md) and [background prompts](prompts.md).

The local renderer uses Python 3.12, the [same packages as Updraft](../updraft/requirements.txt), OpenGL 3.3, FFmpeg and ffprobe. The [adapted model](https://codezlet.com/models/realistic-scanner.glb) stays in `tests/out/street/realistic-scanner.glb` outside Git. Use a fresh output name for each run from the project root.

```sh
python tests/after-rain/make.py tests/out/StreetTake2.mp4
```
