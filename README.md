# Pokémon Channel

> [!WARNING]
> **Early preview — playtesters wanted**
>
> This game boots and appears to run well, but hasn’t been tested from start to finish.
>
> We’re sharing the source to show what [gcnllr](https://github.com/mstan/gcnllr) can do and find early playtesters. Build from source or [join RAID](https://discord.gg/Ad9BwSzctP) to request a playtest build.

[Controls](#controls) · [Display](#display) · [e-Reader](#e-reader)

Watch TV with Pikachu, explore the room with a mouse or controller, and bring
scanned cards into Smeargle Paint. This native Windows version of the U.S.
GameCube game supports widescreen, higher internal resolutions and smoother
motion through frame interpolation.

![Pikachu in the room with Lapras and Snorlax](docs/images/welcome.png)

## Start playing

1. Extract your playtest ZIP and run **PokemonChannel.exe**.
2. Choose your **U.S. Pokemon Channel disc image** (GPAE01, revision 0).
   Builds from this revision need no `ipl.bin`. Older playtest builds may still ask for it.
3. On **Player 1**, select your controller or keyboard. Leave **Player 2**
   set to **None** for regular play. Select **Play**.

The game uses GameCube memory cards for progress. Keep your memory card
files when moving to a new PC. The disc, optional reader cartridge and
cards are supplied separately by the player.

## Controls

For a gamepad, use **Player 1 → Configure** to change bindings.
For mouse controls, select **Keyboard** on Player 1, enable **Mouse + Keyboard**
in **Mods**, then click inside the game to capture the mouse.

| Action | Mouse and keyboard defaults |
| --- | --- |
| Point | Move the mouse |
| Confirm or paint | Left click or Space |
| Go back | Right click or Backspace |
| Make fine adjustments | Hold Shift while pointing |
| Open the paint palette | X |
| Start | Enter |
| Release the pointer and open mouse settings | Esc |

Sensitivity starts at **200%**. The pointer stays captured while scenes
change, even when the game hides its hand cursor. Switch windows with
Alt+Tab or press Esc to use the desktop pointer again.

## Display

Open **Mods** to change these settings.

- **Widescreen** defaults to **Fit to screen**. You can also lock the view
  to **16:9**, **21:9** or **32:9**, or turn widescreen off for **4:3**.
  The 3D camera shows more of the room at the sides. Menus and the pointer
  keep their alignment, and full-screen movies retain their original framing.
- **GameCube internal resolution** starts at **2×**. Choose **1×** for
  native rendering or increase it up to **4×** for sharper 3D scenes.
- **GameCube frame interpolation** starts at **120 fps**. It adds frames
  between game updates without changing game speed. Turn it off for the
  original cadence.

The same camera position at three widths. Follow the edges of the bed and
bookshelf as the view expands.

<p align="center">
  <strong>4:3 · Original</strong><br>
  <img src="docs/images/room-4-3.png" width="480" alt="Original view of Pikachu watching TV beside Gengar"><br><br>
  <strong>16:9 · Widescreen</strong><br>
  <img src="docs/images/room-16-9.png" width="640" alt="Widescreen view showing the edge of the bed and the display shelves"><br><br>
  <strong>21:9 · Ultrawide</strong><br>
  <img src="docs/images/room-21-9.png" width="840" alt="Ultrawide view showing the bed, bookcase and Lapras">
</p>

## e-Reader

The optional handheld opens in its own window. Pokemon Channel sends its
card-reading program over a virtual cable on socket 2. The **U.S. e-Reader
cartridge** runs the handheld menu, receives the program and saves it for
next time. No physical cable or second gamepad is needed.

### Set up the handheld

On **Player 2**, set **Type** to **e-Reader** and choose your U.S. cartridge
as a `.gba` or a ZIP containing one `.gba`. Select **Keyboard** or a separate
gamepad under **Input**. **Configure** changes the handheld bindings.

When sharing a keyboard, click the window you want to control. On the
handheld, use the arrow keys to move, **Z** for A, **X** for B, **Enter**
for Start and **Backspace** for Select. The handheld starts with the game.

### Connect to the TV

Press **Z** at the reader title screen. **Skip the highlighted Scan Card
option.** It opens the standalone scanner and cannot send a card to
Pokemon Channel. Choose the route that matches the handheld menu.

| First use | Program already saved |
| --- | --- |
| Choose **Communication → To Nintendo GameCube**. Wait at the prompt to press A. | Choose **Access saved data**. From the top of the menu, press **Down twice**, then **Z**. Wait for **Transmission standing by**. |
| On the TV open **Options → e-Reader**. Answer **Yes** to “Are you ready?” and **No** when asked if the program is saved. | On the TV open **Options → e-Reader**. Answer **Yes** to both questions. |
| When prompted, press **Z** on the reader and confirm on the TV. Keep both windows open while the program saves. | Advance the TV prompts until the reader is ready to scan. |

| Saved program | Waiting for the TV | Start scanning here |
| :---: | :---: | :---: |
| ![Access saved data highlighted](docs/images/reader-menu.png) | ![Transmission standing by](docs/images/reader-standby.png) | ![Ready to scan a card](docs/images/reader-ready.png) |

### Scan a card

1. Wait for **Ready to scan a card!** in the handheld. Press **Esc → Card →
   Choose card** or use **Card** in the Windows menu bar. Choose one card
   ZIP containing both numbered `.raw` strips, or select either strip with
   its matching file beside it. A whole collection ZIP will not work.
2. Press **F5** once for the first strip. When the handheld says **Scan the
   other Dot Code**, press **F5** again. **F7** resets the strip counter.
3. For a previously used card, **Recent cards** remembers the last five.
   Selecting one when ready scans one strip immediately. Wait for the
   second prompt before pressing **F5**.

| Second strip | Pattern received on the TV |
| :---: | :---: |
| ![Reader requesting the other dot code](docs/images/reader-second-strip.png) | ![TV confirming new paint patterns](docs/images/pattern-received.png) |

**Try two cards in one visit.** Scan **Poke A La Card** first to add paint
patterns. Choose **Yes** to scan another card, then scan a line-art card.
Smeargle Paint opens the drawing. Hold **X** to choose a tool and press
**Start** to leave the canvas. On a new game, save a regular painting
before saving a scanned one.

| The Pikachu Star | The Kyogre Constellation |
| :---: | :---: |
| ![The Pikachu Star in Smeargle Paint](docs/images/pikachu-star.png) | ![Kyogre with a patterned background from Poke A La Card](docs/images/kyogre-pattern.png) |
| Line art ready to color | Line art with a Poke A La Card background |

**Seeing “This Dot Code can only be used with Pokemon Channel”?** Press
**Z** to dismiss the warning. Press **X** to leave the standalone scanner.
Return to **Access saved data** and reconnect from the TV. Wait for the
scan prompt and press **F7** before trying the first strip again.

Closing the handheld disconnects it for the session. To play without it
next time, set Player 2 to **None**. The saved reader program is separate
from your GameCube memory card.

<details>
<summary>Build from source</summary>

Initialize the submodules recursively. The developer build requires the
U.S. e-Reader cartridge to compile handheld support. Choose work and cache
directories outside the repository.

Install stable Rust and Cargo on the developer machine for the engine's pinned
compression library. Players need no Rust installation.

```powershell
git submodule update --init --recursive
$env:GCNLLR_GBA_ROM = "D:/Cartridges/e-Reader (USA).zip"
python gcnllr/tools/title.py --title title.json build --disc "D:/Discs/Pokemon Channel (USA).iso" --work-root D:/Build/PokemonChannel --cache D:/Build/gcn-cache --quality release
```

Run `launcher/PokemonChannel.exe` in the work directory.

</details>

## Credits

Built with [GCNLLR](https://github.com/mstan/gcnllr). The U.S. cover comes
from [GameTDB](https://www.gametdb.com/Wii/GPAE01). The original title
profile is MIT licensed. The engine and third-party components retain their
own licenses. Game screenshots illustrate gameplay and belong to their
respective rights holders.

---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
