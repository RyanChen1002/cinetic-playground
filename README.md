# Cinetic Playground

An independent collection of Shanghai film experiments made with [Cinetic by Leonxlnx](https://github.com/Leonxlnx/cinetic). This project has no official affiliation with the author.

| Folder | Contents |
| --- | --- |
| [agent](agent/README.md) | Cinetic at [3f7836b](https://github.com/Leonxlnx/cinetic/tree/3f7836b6b7b49f09c4b9768d8930b1ca8004164b), with its original documentation and notices |
| [tests](tests/) | Editable film projects and render instructions |
| [results](results/) | Playback files and credits. Some previews stay local. |

## Watch Updraft

![An armored pilot flies over the Shanghai skyline](results/updraft/Poster.jpg)

Open [the film](results/updraft/Updraft.mp4) or download the repository and open `results/updraft/index.html` in a browser. The 20-second film is pre-rendered at 1080p60 with sound. Playback works offline.

## Deploy on Vercel

[Import this GitHub repository](https://vercel.com/new/import?s=https%3A%2F%2Fgithub.com%2FRyanChen1002%2Fcinetic-playground) and leave the root directory at the repository root. Choose **Other** if asked for a framework. The [Vercel configuration](vercel.json) publishes only `results/updraft`. The player, film, poster, [credits](results/updraft/credits.txt) and MIT notice are ready to serve without installing any render tools.

After the initial GitHub connection, pushes to the production branch (`main`) update the site automatically with the default [Vercel GitHub integration](https://vercel.com/docs/git/vercel-for-github). To change the film, render locally and commit the updated playback files.

## Local studies

Open `results/index.html` on the production machine to compare the three films offline. The HTML plays local MP4 files. Cinetic runs during production.

- [Updraft](tests/updraft/README.md) follows an original armored pilot over Pudong. Its [standalone player](results/updraft/index.html) needs the movie and poster beside it.
- [After Rain](tests/after-rain/README.md) tests a scanned 3D character on a fictional Shanghai street.
- [Nanjing Road](tests/nanjing-road/README.md) edits real footage filmed by Walking China.

## Copyright and credits

Cinetic is **Copyright (c) 2026 Leonxlnx**. The [original MIT license](agent/LICENSE) is also preserved at the [project root](LICENSE). Include the full original notice with copies or substantial portions of the software. Preserve the bundled [Cinetic](agent/skills/cinetic/LICENSE.txt) and [Cinetic Studio](agent/skills/cinetic-studio/LICENSE.txt) licenses and [logo credits](agent/skills/cinetic/kit/public/logos/CREDITS.md).

The MIT notice above covers Cinetic. It does not grant blanket rights to the films, models, footage, sound, fonts or brand marks. See the individual film credits before sharing media. The two street study videos, their comparison player and downloaded source media stay local by default.
