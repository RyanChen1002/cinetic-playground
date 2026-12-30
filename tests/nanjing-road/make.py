"""Local comparison edit. See README.md for footage attribution."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'agent/skills/cinetic-studio/scripts'))
import stage


def main():
    cache = root / 'tests/out'
    footage = cache / 'street/nanjing.webm'
    delivery = root / 'results/nanjing-road/NanjingRoad.mp4'
    delivery.parent.mkdir(exist_ok=True, parents=True)
    if delivery.exists():
        raise FileExistsError(delivery)
    # A passing umbrella, a pair walking away, the river and Pudong.
    shots = [(5.2, 90), (83.6, 105), (221.4, 105)]
    with tempfile.TemporaryDirectory(dir=cache) as temp:
        picture = Path(temp) / 'picture.mp4'
        master = Path(temp) / 'master.mp4'
        cmd = ['ffmpeg', '-loglevel', 'error', '-nostdin']
        filters = []
        for i, (start, frames) in enumerate(shots):
            cmd.extend(['-ss', str(start), '-threads', '3', '-i', str(footage)])
            filters.append(f'[{i}:v]fps=30,trim=end_frame={frames},setpts=PTS-STARTPTS[v{i}]')
        filters.append('[v0][v1][v2]concat=n=3:v=1:a=0,eq=contrast=1.045:brightness=-0.015:saturation=1.07,'
                       'scale=1920:1080:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p[v]')
        subprocess.run(cmd + ['-filter_complex', ';'.join(filters), '-map', '[v]', '-an', '-r', '30',
                              '-c:v', 'libx264', '-threads', '4', '-crf', '17', '-color_primaries', 'bt709',
                              '-colorspace', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', str(picture)], check=True)
        stage.finish(picture, master, 10, 30, (root / 'tests/after-rain/lane.wav', 0), fade=.35, lufs=-17)
        with master.open('rb') as source, delivery.open('xb') as target:
            shutil.copyfileobj(source, target)


if __name__ == '__main__':
    main()
