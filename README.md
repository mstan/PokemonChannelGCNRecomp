# Pokémon Channel

This GCNLLR title profile supports the USA GameCube disc (GPAE01, revision 0)
with one GameCube controller. Use the original disc image and GameCube IPL.
Keep the original disc unchanged. Native saves belong to the selected profile.

## Display options

In Mods, choose **Fit to screen** or a fixed 16:9, 21:9 or 32:9 frame.
Switch Widescreen off for the original framing. The 3D camera shows more
at the sides. Interactive overlays and the pointer share a centered play
area so the original controls still target the displayed buttons. TV
programs keep their original proportions.

Internal resolution starts at 2× and can be changed from 1× to 4×.
The 120 fps presentation option adds intermediate frames. Select the
native rate to disable interpolation. The game still controls the timing
of the room, menus and TV programs.

## Developer build

Initialize the submodules recursively. From this directory, use the shared
engine tools with local paths outside the source tree.

```powershell
git submodule update --init --recursive
python gcnllr/tools/title.py --title title.json build --disc "D:/Discs/Pokemon Channel (USA).iso" --bios D:/GameCube/bios --work-root D:/Build/PokemonChannel --cache D:/Build/gcn-cache --quality release
```

Open `launcher/PokemonChannel.exe` in the work directory. Select the disc
and IPL in the launcher and choose Play. The engine derives the native
function map from the verified original executable. The title supplies
the controller read entry, the context save call in the scheduler and the
return from the context restore routine. No external symbol map is required.

The disc, firmware, generated code and player data stay out of this repository.
The original title profile is MIT licensed. The engine and third-party
components retain their own licenses.
