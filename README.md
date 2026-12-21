<img src="icon.png" width="160" align="right" alt="Azeroth HD Map – HD 繁體中文">

# Azeroth HD Map – HD style (繁體中文)

Traditional Chinese HD world maps for **[Azeroth HD Map](https://www.curseforge.com/wow/addons/azeroth-hd-map-core)** on World of Warcraft: Forever.

The game's own Traditional Chinese map art (zone names such as *艾爾文森林*, *暮色森林*, *貧瘠之地*), every explorable sub-zone included, upscaled 4x with [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) (`realesrgan-x4plus`), the same way the English *HD style* pack is made.

58 maps, each in two versions: fully explored (4x), and unexplored for the fog of war (2x, to keep the download under CurseForge's upload limit): the Azeroth world map, Kalimdor and the Eastern Kingdoms, every zone and capital, the three battlegrounds, and WoW: Forever's Mount Hyjal, Zephras Isle, Riverglades, Shen'dralas and Darkspear Islands.

## Install

1. Install **Azeroth HD Map** (core). The English **HD style** pack is recommended too: other styles fall back to it.
2. Install this pack from CurseForge, or copy the `AzerothHDMap_HD_zhTW` folder of a release zip into `World of Warcraft\_forever_\Interface\AddOns\`.
3. In game:
   - with Azeroth HD Map 0.8.0 or newer: `/ahd` → *Map language* → *Auto* (follows your client) or *繁體中文*, or `/ahd lang zhTW`. With the fog of war on and the *Hidden* fog style (`/ahd fog hidden`), unexplored areas use this pack's HD unexplored art;
   - with Azeroth HD Map 0.7.1 or older: the map's *Style* button has **HD TW**, or type `/ahd style HD_TW`. On a client in that language it is selected for you the first time.

The CurseForge page text is in [English](curseforge/description_en.md) and [Traditional Chinese](curseforge/description_zhTW.md).

## Releases

Push a tag (`0.4.0`, `0.4.0-beta1`, `0.4.0-alpha1`) and the *Release* GitHub Action builds `AzerothHDMap_HD_zhTW-<tag>.zip`, then publishes it to GitHub Releases and CurseForge (release, beta or alpha), with [CHANGELOG.md](CHANGELOG.md) as the changelog. Add the new version to CHANGELOG.md before tagging. The action needs a `CF_API_KEY` secret (a CurseForge API token) and a `CF_PROJECT_ID` variable in the repository settings. `.pkgmeta` leaves out `tools`, `screenshots`, `curseforge`, `icon.png` and this README, and the `.toc` version comes from the tag.

## Rebuild it yourself

1. Extract the Traditional Chinese maps with [WoW Forever Map Extractor](https://github.com/M3nace/WoWForeverMapExtractor). A client in that language is not needed, the files come from Blizzard's CDN:
   `WoWMapExtract --online -p wowf -r eu -l zhTW --all-maps -o maps`
2. For each map listed in `Manifest.lua`, copy `maps\<uiMapID>\layer1_full.png` to `upscale_in\<uiMapID>.png` and upscale:
   `realesrgan-ncnn-vulkan -i upscale_in -o upscale_out -n realesrgan-x4plus -f png`
3. Do the same with each `layer1_base.png` (the unexplored map) into `unexplored_out`.
4. Build the pack (Python 3 + Pillow ≥ 11.2): `python tools/build_pack.py upscale_out --unexplored unexplored_out`

The same steps work for any client language: change `-l`, and `STYLE`, `LOCALE`, `LABEL` and `LANGUAGE` at the top of `tools/build_pack.py`.

## Credits

- **Azeroth HD Map** and its HD/Fantasy styles are by **k3nch4n**. This pack only adds Traditional Chinese art in the format their add-on reads; it contains none of their code or images. The core add-on is open source (MIT): <https://github.com/k3nch4n-wow/azeroth-hd-map>.
- Map art © Blizzard Entertainment, from the World of Warcraft client. Not affiliated with or endorsed by Blizzard.
- Upscaling: [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) by Xintao Wang et al. (BSD-3-Clause).
- Scripts in `tools/` and `Language.lua`: MIT, see `LICENSE`.
