#!/usr/bin/env python3
"""Convert the original Statwin art into the Statwin_SDL folder the game reads.

  convert_statwin_assets.py SOURCE [OUTPUT]

SOURCE is an installation's "Statwin" folder; OUTPUT defaults to "Statwin_SDL"
beside it. Pictures become PNG, animations become animated WebP, and their
sound tracks become WAV. Mtgend.avi and statscrn.wav are taken from the folder
SOURCE is in, where the original keeps them.

Needs ffmpeg and ffprobe. An ffmpeg without libwebp (Homebrew's, for one)
cannot write WebP; Pillow does that step then: python3 -m pip install Pillow
"""
import argparse
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

GREEN_KEYED = re.compile(r"-(sprt|mask)\.bmp$", re.I)
BLACK_KEYED = re.compile(r"skulls\.bmp$|^s-.*wiz[ry]\.bmp$", re.I)
BLACK_KEYED_VIDEO = re.compile(r"-hit\.avi$|^(b|w|u|g|r|m|dg)_.+\.avi$", re.I)
QUALITY = 90
METHOD = 4  # libwebp's compression_level


class Converter:
    def __init__(self, ffmpeg, ffprobe):
        self.ffmpeg = ffmpeg
        self.ffprobe = ffprobe
        encoders = subprocess.run([ffmpeg, "-hide_banner", "-encoders"], check=True,
                                  capture_output=True, text=True).stdout
        self.writes_webp = "libwebp_anim" in encoders
        if not self.writes_webp:
            try:
                from PIL import Image
            except ImportError:
                sys.exit("This ffmpeg cannot write WebP. Install Pillow "
                         "(python3 -m pip install Pillow) or an ffmpeg with libwebp.")
            self.image = Image

    def run(self, *arguments):
        subprocess.run([self.ffmpeg, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
                        *map(str, arguments)], check=True)

    def probe(self, file, stream, entries):
        return subprocess.run(
            [self.ffprobe, "-v", "error", "-select_streams", stream, "-show_entries",
             f"stream={entries}", "-of", "csv=p=0", str(file)],
            check=True, capture_output=True, text=True).stdout.strip()

    def picture(self, source, destination):
        key = None
        if GREEN_KEYED.search(source.name):
            key = "0x00ff00"
        elif BLACK_KEYED.search(source.name):
            key = "0x000000"
        filters = ["-vf", f"colorkey={key}:0.001:0.0,format=rgba"] if key else []
        self.run("-i", source, *filters, "-frames:v", "1", destination)

    def animation(self, source, destination):
        filters = "colorkey=0x000000:0.01:0.0," if BLACK_KEYED_VIDEO.search(source.name) else ""
        if self.writes_webp:
            self.run("-i", source, "-vf", filters + "format=bgra", "-c:v", "libwebp_anim",
                     "-lossless", "0", "-quality", QUALITY, "-compression_level", METHOD,
                     "-loop", "1", "-an", destination)
            return
        width, height, rate = self.probe(source, "v:0", "width,height,r_frame_rate").split(",")[:3]
        size = (int(width), int(height))
        data = subprocess.run(
            [self.ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-i", str(source),
             # A frame the video leaves out repeats the one before, to keep in step
             # with the sound.
             "-vf", filters + "format=rgba", "-fps_mode", "cfr", "-r", rate, "-an",
             "-f", "rawvideo", "-"], check=True, capture_output=True).stdout
        length = size[0] * size[1] * 4
        frames = [self.image.frombytes("RGBA", size, data[at:at + length])
                  for at in range(0, len(data) - length + 1, length)]
        if not frames:
            sys.exit(f"No frames in {source}")
        frame_time = 1000 / Fraction(rate)
        # Rounded from the start of the animation, so that the error does not add up.
        durations = [round((n + 1) * frame_time) - round(n * frame_time)
                     for n in range(len(frames))]
        frames[0].save(destination, "WEBP", save_all=True, append_images=frames[1:],
                       duration=durations, loop=1, lossless=False, quality=QUALITY,
                       method=METHOD)

    def sound(self, source, destination):
        if not self.probe(source, "a:0", "index"):
            return False
        self.run("-i", source, "-map", "0:a:0", "-c:a", "pcm_s16le", destination)
        return True


def files_in(folder):
    """The files of a folder by their lower-case names: the original's case varies."""
    return {path.name.lower(): path for path in folder.iterdir() if path.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path, help='the original "Statwin" folder')
    parser.add_argument("output", type=Path, nargs="?", help='default: "Statwin_SDL" beside SOURCE')
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args()

    source = args.source.resolve()
    if not source.is_dir():
        parser.error(f"Not a folder: {args.source}")
    output = (args.output or source.parent / "Statwin_SDL").resolve()
    if output == source or source in output.parents:
        parser.error("OUTPUT must not be SOURCE or inside it")
    for program in (args.ffmpeg, args.ffprobe):
        if not shutil.which(program):
            parser.error(f"{program} was not found: install ffmpeg, or name it with "
                         "--ffmpeg and --ffprobe")
    converter = Converter(args.ffmpeg, args.ffprobe)
    output.mkdir(parents=True, exist_ok=True)

    found = files_in(source)
    for name in sorted(found):
        if name.endswith(".bmp"):
            converter.picture(found[name], output / (found[name].stem + ".png"))
            print("PNG ", found[name].name)

    beside = files_in(source.parent)
    videos = [found[name] for name in sorted(found) if name.endswith(".avi")]
    if "mtgend.avi" in beside:
        videos.append(beside["mtgend.avi"])
    for video in videos:
        converter.animation(video, output / (video.stem + ".webp"))
        print("WEBP", video.name)
        if converter.sound(video, output / (video.stem + ".wav")):
            print("WAV ", video.name)

    status = found.get("statscrn.wav") or beside.get("statscrn.wav")
    if status:
        shutil.copyfile(status, output / status.name)
        print("WAV ", status.name)

    print("Converted assets written to", output)


if __name__ == "__main__":
    main()
