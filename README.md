<p align="center"><img src="pocket-01.webp" width="521" alt="Street Fighter EX2 Plus on Analogue Pocket"></p>

# Capcom ZN-2 for Analogue Pocket

**EmDav · v0.1.0**

Play seven Capcom ZN-2 arcade games on Analogue Pocket, including Street Fighter EX2 Plus, Rival Schools and Strider 2. Each game instance includes a matching MRA in the Pocket ZIP. Launch an individual game from **Arcade** or open **Arcade Multi → Capcom ZN-2** to choose from the collection.

[Download the Pocket package](https://github.com/emdavfpga-code/openFPGA-Capcom-ZN2/releases/download/v0.1.0/EmDav-Capcom-ZN2-Pocket-v0.1.0.zip) · [Source and release notes](https://github.com/emdavfpga-code/openFPGA-Capcom-ZN2/releases/tag/v0.1.0)

## Pocket screenshots

Game | Title or selection | Gameplay
---|---|---
Street Fighter EX2 Plus | ![Title](pocket-02.webp) | ![Fight](pocket-03.webp)
Street Fighter EX2 Plus | ![Player select](pocket-04.webp) | ![Jungle stage](pocket-05.webp)
Tech Romancer | ![Pilot selection](pocket-06.webp) | ![Mech battle](pocket-08.webp)
Plasma Sword | ![Title](pocket-09.webp) | ![Hayato vs Gore](pocket-11.webp)

<p align="center"><img src="pocket-07.webp" width="46%" alt="Tech Romancer"><img src="pocket-10.webp" width="46%" alt="Plasma Sword character select"></p>

## Installation

1. Extract the **Pocket** ZIP to the microSD root. Merge Assets, Cores, Platforms and Tools. Enable platform grouping for both menus.
2. Supply your own game dumps, **coh3002c.zip** (ZN-2 BIOS and cp10.ic652) and **qsound_hle.zip** (24,576-byte dl-1425.bin). Include the game key below. No ROMs, keys or firmware are distributed.
3. Use one of the two build methods below. Each packed image is 55,844,880 bytes.

Game | MRA set | Parent archive | Game key | Output | Arcade platform
---|---|---|---|---|---
Street Fighter EX2 | sfex2u | sfex2.zip | cp08 | sfex2.rom | zn2sfex
Street Fighter EX2 Plus | sfex2pu | sfex2p.zip | cp12 | sfex2p.rom | zn2ex2p
Rival Schools | rvschoolu | rvschool.zip | cp06 | rvschool.rom | zn2rs
Plasma Sword | plsmaswd | plsmaswd.zip | cp07 | plsmaswd.rom | zn2ps
Tech Romancer | techromnu | techromn.zip | cp09 | techromn.rom | zn2tech
Strider 2 | strider2a | strider2.zip | cp13 | strider2.rom | zn2str
Tetris The Grand Master | tgmj | tgmj.zip | cp11 | tgmj.rom | zn2tgm

## Building with MRA files

The Pocket ZIP includes one matching MRA beside each instance JSON in `Assets/capzn2/EmDav.CapcomZN2/`. Put the game key inside the game ZIP. Include the regional ZIP when the parent lacks the listed revision. From the extracted root, run this example with mra-tools-c and your own ZIP directory.

~~~sh
mra.exe -z roms -O Assets/capzn2/common "Assets/capzn2/EmDav.CapcomZN2/Street Fighter EX2.mra"
~~~

For the individual Arcade entry, copy the resulting ROM into the corresponding platform's common folder, for example **Assets/zn2sfex/common/**. All seven recipes produced byte-identical results to the reference images with mra-tools-c.

## Building with Python

Run Python 3.9 or newer. The packer accepts loose files and ZIPs, checks CRCs and sizes, and copies each image to both menus. It skips incomplete sets in **all** mode. Back up and move a different existing ROM before replacing it.

~~~sh
python D:/Tools/CapcomZN2/pack.py all ./roms --root D:/
~~~

## Controls and settings

Select adds a credit. Start begins play. L2 pauses. Use Test Mode followed by Soft Reset for service settings. Rival Schools uses four buttons. The other entries default to the six-button layout. Try Original speed in Turbo Speed if a game runs too fast.

## Build and source

Build 16. The packaged menus have not been retested on hardware. Report the game, region, settings and steps to reproduce any issues.

Download **EmDav-Capcom-ZN2-Source-v0.1.0.zip** from Releases for the Quartus project and build instructions. Run **python check_mra.py** followed by the Pocket ZIP path to validate the instance pairs.

Pocket port by EmDav. Based on XelaNotPu's ZN MiSTer work and Laxer3A's PSX core. QSound by the Jotego project. GPL-3.0. See source files for individual notices.

## Support

This core is free and always will be. If you'd like to support my Pocket porting work, you can [buy me a coffee](https://buymeacoffee.com/emdavfpgav).

<a href="https://buymeacoffee.com/emdavfpgav"><img src="https://raw.githubusercontent.com/emdavfpga-code/openFPGA-Battletoads/1a2ee0d9f5565688d263b91995d32ef1c2679331/docs/images/buy-me-a-coffee-qr.png" alt="Buy Me a Coffee QR code" width="180"></a>
