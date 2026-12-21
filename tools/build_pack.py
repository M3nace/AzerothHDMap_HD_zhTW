"""Build the AzerothHDMap_HD_zhTW style pack from upscaled Traditional Chinese maps.

Input : a folder of upscaled full maps named <uiMapID>.png (4x the game's map size,
        e.g. made by WoWMapExtract + Real-ESRGAN, see README).
Output: Packs/HD_TW/<uiMapID>_1_<n>.blp tiles (1024x1024, BLP2 DXT1 with mipmaps)
        and Manifest.lua, in the add-on folder.

    python tools/build_pack.py <upscaled_dir> [--addon <addon_dir>] [--tile 1024]
"""
import argparse
import io
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

STYLE = "HD_TW"
LOCALE = "zhTW"
LABEL = "繁體中文"
LANGUAGE = "Traditional Chinese"
ADDON = f"AzerothHDMap_HD_{LOCALE}"


def dxt1(img):
    """BC1-compress an RGB image with Pillow, return the raw block data."""
    buf = io.BytesIO()
    img.save(buf, "DDS", pixel_format="DXT1")
    return buf.getvalue()[128:]          # skip the DDS header


def write_blp(path, img):
    """BLP2, encoding 2 (DXT), no alpha, DXT1, full mip chain (what the game expects)."""
    img = img.convert("RGB")
    w, h = img.size
    mips = []
    level = img
    while True:
        lw, lh = level.size
        if lw < 4 or lh < 4:                     # smallest DXT block
            pad = Image.new("RGB", (max(lw, 4), max(lh, 4)))
            pad.paste(level, (0, 0))
            mips.append(dxt1(pad))
        else:
            mips.append(dxt1(level))
        if lw == 1 and lh == 1 or len(mips) == 16:
            break
        level = level.resize((max(1, lw // 2), max(1, lh // 2)), Image.LANCZOS)
    header_size = 148 + 256 * 4                  # header + (unused) palette
    offsets, sizes, pos = [], [], header_size
    for m in mips:
        offsets.append(pos)
        sizes.append(len(m))
        pos += len(m)
    offsets += [0] * (16 - len(offsets))
    sizes += [0] * (16 - len(sizes))
    with open(path, "wb") as f:
        f.write(b"BLP2")
        f.write(struct.pack("<I", 1))            # type 1 = DirectX
        f.write(struct.pack("<BBBB", 2, 0, 0, 1))  # encoding DXT, alpha 0, format DXT1, has mips
        f.write(struct.pack("<II", w, h))
        f.write(struct.pack("<16I", *offsets))
        f.write(struct.pack("<16I", *sizes))
        f.write(b"\0" * 1024)
        for m in mips:
            f.write(m)


def slice_map(path, t, out, prefix, size=None):
    """Cut a map into t x t tiles, numbered left to right, top to bottom, from 1.
    Each tile is saved at size x size (default t): the game stretches it to the tile."""
    img = Image.open(path).convert("RGB")
    cols, rows = -(-img.width // t), -(-img.height // t)
    n = 0
    for r in range(rows):
        for c in range(cols):
            n += 1
            tile = Image.new("RGB", (t, t))
            tile.paste(img.crop((c * t, r * t, min((c + 1) * t, img.width), min((r + 1) * t, img.height))), (0, 0))
            if size and size != t:
                tile = tile.resize((size, size), Image.LANCZOS)
            write_blp(os.path.join(out, f"{prefix}{n}.blp"), tile)
    return n, cols, rows


def build_map(map_id, upscaled, unexplored, tile, unexplored_size, out):
    n, cols, rows = slice_map(os.path.join(upscaled, map_id + ".png"), tile, out, f"{map_id}_1_")
    if unexplored:
        u = os.path.join(unexplored, map_id + ".png")
        if not os.path.exists(u) or slice_map(u, tile, out, f"{map_id}_1_u", unexplored_size)[0] != n:
            raise SystemExit(f"{map_id}: unexplored map missing or a different size")
    return n, cols, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("upscaled")
    ap.add_argument("--addon", default=os.path.join(os.path.dirname(__file__), ".."))
    ap.add_argument("--tile", type=int, default=1024)
    ap.add_argument("--only", help="comma-separated uiMapIDs")
    ap.add_argument("--unexplored", help="folder of upscaled unexplored maps (<uiMapID>.png, from layer1_base.png): "
                    "written as <uiMapID>_1_u<n>.blp, for the core's 'hide unexplored areas' fog")
    ap.add_argument("--unexplored-size", type=int, default=512,
                    help="pixel size of the unexplored tiles (default 512, half of --tile, to keep the zip "
                    "under CurseForge's upload limit)")
    ap.add_argument("--jobs", type=int, default=4, help="maps built at the same time (default 4)")
    a = ap.parse_args()

    out = os.path.join(a.addon, "Packs", STYLE)
    os.makedirs(out, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None
    manifest = {}
    files = sorted(f for f in os.listdir(a.upscaled) if f.lower().endswith(".png"))
    maps = [m for m in (os.path.splitext(f)[0] for f in files) if m.isdigit() and (not only or m in only)]
    with ProcessPoolExecutor(a.jobs) as pool:
        jobs = [pool.submit(build_map, m, a.upscaled, a.unexplored, a.tile, a.unexplored_size, out) for m in maps]
        for m, job in zip(maps, jobs):
            n, cols, rows = job.result()
            manifest[int(m)] = n
            print(f"{m}: {cols}x{rows} = {n} tiles", flush=True)

    lines = [
        f"-- Auto-generated by tools/build_pack.py. Registers the {LANGUAGE} HD style with Azeroth HD Map.",
        "-- Keys are uiMapIDs, so the core finds them on any client language.",
        "AHD_MANIFEST = AHD_MANIFEST or {}",
        "AHD_EXT = AHD_EXT or {}",
        "AHD_PACK_ROOT = AHD_PACK_ROOT or {}",
        f'AHD_MANIFEST["{STYLE}"] = {{',
    ]
    lines += [f"  [{k}]={{ [1]={v} }}," for k, v in sorted(manifest.items())]
    lines += [
        "}",
        f'AHD_EXT["{STYLE}"] = "blp"',
        f'AHD_PACK_ROOT["{STYLE}"] = "Interface\\\\AddOns\\\\{ADDON}\\\\Packs\\\\"',
        f"-- With a core that supports map languages, this pack is the {LANGUAGE} version of the HD style",
        f"-- (Options > Map language). With an older core it shows up as its own style, \"{STYLE.replace('_', ' ')}\".",
        "AHD_LANG = AHD_LANG or {}",
        f'AHD_LANG["{STYLE}"] = {{ base = "hd", locale = "{LOCALE}", label = "{LABEL}" }}',
    ]
    if a.unexplored:
        lines += [
            "-- Unexplored art (<uiMapID>_1_u<n>): lets a core with the 'hide unexplored areas' fog",
            "-- draw undiscovered sub-zones the game's way (nothing there) instead of greyed out.",
            "AHD_UNEXPLORED = AHD_UNEXPLORED or {}",
            f'AHD_UNEXPLORED["{STYLE}"] = true',
        ]
    lines += [""]
    with open(os.path.join(a.addon, "Manifest.lua"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    print(f"{len(manifest)} maps written to {out}")


if __name__ == "__main__":
    sys.exit(main())
