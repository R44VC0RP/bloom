<div align="center">

<img src="art/logo.png" alt="BLOOM" width="424">

**DOOM's shareware episode, rewritten in [Blood](https://github.com/anomalyco/blood). The whole engine is 34 KB of WebAssembly.**

[**Play it in your browser**](https://bloom.vogel.dev)

<img src="art/play.gif" alt="A bot playing the first level: a shootout with two zombie soldiers, then an imp up close" width="640">

</div>

BLOOM is a DOOM engine written from scratch in one Blood file. It reads the original `doom1.wad` and plays all nine maps of the first episode, with the monsters, weapons, doors, lifts, secrets, automap, screen melt, sound effects and music.

| | Size |
|---|---|
| Engine, `doom.wasm` | 34,692 bytes (16,736 with Brotli) |
| Source, [`doom.blood`](doom.blood) | 2,359 lines |
| Page, [`index.html`](index.html) | 7.6 KB, no libraries |
| Levels, art and sounds, `doom1.wad` | 4.2 MB (1.4 MB with Brotli), unmodified |

## Controls

| | Keyboard and mouse | Touch |
|---|---|---|
| Move | WASD | Left thumb |
| Turn | Mouse or arrow keys | Right thumb |
| Fire | Click, F or Enter | Fire, or a quick tap |
| Open doors, press switches | Space or E | Use |
| Change weapon | 1 to 5 | Gun |
| Walk slowly | Shift | |
| Map | Tab or M | |

## Run it yourself

You need the shareware `doom1.wad`, version 1.9 (MD5 `f0cefca49926d00903cf57551d901abe`). It isn't in this repository. Put it beside `index.html`, then:

```sh
bun serve.js
```

Open http://127.0.0.1:47935. The built `doom.wasm` is included, so you don't need Blood to play.

## Build it

`build.sh` needs [Blood](https://github.com/anomalyco/blood) 0.0.19, `wasm-ld`, Binaryen, Node and Brotli. On a Mac:

```sh
brew install lld@22 binaryen node brotli
./build.sh
```

Elsewhere, set `BLOOD_WASM_LD` to the path of your `wasm-ld`. `deploy.sh` is for my own server.

## How it works

The module has one export, `tick(state, keys, turn)`, and no imports. The page calls it 35 times a second. Each call moves the game on by one step, then leaves a 320×200 picture and 1/35 of a second of stereo sound in memory for the page to copy out.

- **Picture:** walls, floors and sprites are drawn in software from the WAD's own BSP tree, palette and light tables.
- **Music:** the score plays through a small FM synth modelled on the OPL2 chip, using the instruments in the WAD.
- **Page:** it only passes input in and copies pixels and samples out.

### Staying small

- **One struct holds the whole game.** The page gives it 12 MB of zeroed memory, so the engine needs no allocator. The most-used fields come first, where their offsets take fewer bytes.
- **Monsters, weapons and doors are tables.** Shared code reads them instead of each one having its own.
- **Bounds checks stay on.** Removing them saved only 56 bytes. A failed check stops the game but doesn't report which one failed, because that reporting code is stripped.
- **Binaryen has the last pass** over the compiler's output.

## Playing inside a post on X

Posting the link shows a card that plays the game in place. It uses X's player card tags, which point X at `/play`. X's frame blocks mouse capture, so there you turn by moving the pointer across the picture. The title screen and menu are skipped.

## What's different from the original

- Movement, combat and monsters are close to the original but not identical, so recorded demos won't play.
- There are no saves, pickup messages, cheats or Nightmare respawns.
- Only the shareware episode works.

A bot has finished the first map from start to exit. On all nine maps, the doors, lifts, switches and teleporters have been triggered without a crash, but maps two to nine haven't been played through from start to finish.

## License

[GPL-2.0](LICENSE), the same as the released DOOM source. DOOM and the contents of `doom1.wad` belong to id Software. This project isn't affiliated with or endorsed by them.
