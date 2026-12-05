"""Label every MP3 in a folder and optionally prepare renamed copies for the game.

This is the supported user-facing wrapper around ``analyze_audio_catalog.py``.
It never changes the input folder.  ``--replace-output`` only removes MP3 files
from the explicitly supplied output directory before copying the prepared files.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from analyze_audio_catalog import PATH_PREFIX, build_catalog, write_outputs


def prepare_audio_files(catalog: list[dict[str, object]], input_dir: Path, output_dir: Path, replace_output: bool) -> None:
    input_resolved = input_dir.resolve()
    output_resolved = output_dir.resolve()
    if input_resolved == output_resolved:
        raise ValueError("input and output audio directories must be different")
    output_dir.mkdir(parents=True, exist_ok=True)
    if replace_output:
        for existing in output_dir.glob("*.mp3"):
            existing.unlink()
    for song in catalog:
        source = input_dir / str(song["source_file"])
        destination = output_dir / str(song["prepared_file"])
        if not source.is_file():
            raise FileNotFoundError(source)
        shutil.copy2(source, destination)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Deterministically label all MP3 files in a folder and optionally copy noir-named files."
    )
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--audio-output-dir", type=Path, default=None)
    parser.add_argument("--replace-output", action="store_true", help="remove only existing MP3s in the output directory")
    parser.add_argument("--yaml-output", type=Path, default=Path("config/audio/song_profiles.yaml"))
    parser.add_argument("--json-output", type=Path, default=Path("apps/web/public/audio/song_profiles.json"))
    parser.add_argument("--expected-count", type=int, default=None)
    parser.add_argument("--path-prefix", default=PATH_PREFIX)
    args = parser.parse_args()

    catalog = build_catalog(args.input_dir, path_prefix=args.path_prefix, expected_count=args.expected_count)
    if args.audio_output_dir is not None:
        prepare_audio_files(catalog, args.input_dir, args.audio_output_dir, args.replace_output)
    write_outputs(catalog, args.yaml_output, args.json_output, source_directory=args.input_dir)
    copied = f" and copied {len(catalog)} prepared files to {args.audio_output_dir}" if args.audio_output_dir else ""
    print(f"labelled {len(catalog)} MP3 files{copied}; wrote {args.yaml_output} and {args.json_output}")


if __name__ == "__main__":
    main()
