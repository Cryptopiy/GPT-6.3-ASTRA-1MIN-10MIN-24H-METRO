# Zaton

[Русский / Bilingual home](README.md) · [Controls](#controls) · [Walkthroughs](#walkthroughs) · [Signs and documents](03-24h-Persistent/FIELD-GUIDE.en.md) · [Source and builds](#source-and-builds)

Three survival games by [Cryptopiy](https://www.youtube.com/@cryptopiy_). Each started from the same prompt in a separate GPT-6.3 Astra session using Persistent mode. The time limits below are development budgets. Each game has its own route to the river.

## Play in English

Download one Windows x64 executable, double-click it and **press 2 or click English**. Each file contains the entire game. Give the level time to load, especially in *Last Ferry*.

| Development time | Game | Windows x64 | Source |
|---|---|---|---|
| 10 minutes | [Zaton: Last Shift](#zaton-last-shift) | [Download EXE · 112 MB](https://github.com/Cryptopiy/GPT-6.3-ASTRA-1MIN-10MIN-24H-METRO/releases/download/v1.0/Zaton-Last-Shift-10min.exe) | [Godot project](01-10min-Persistent/Source/) |
| 1 hour | [Low Tide](#low-tide) | [Download EXE · 138 MB](https://github.com/Cryptopiy/GPT-6.3-ASTRA-1MIN-10MIN-24H-METRO/releases/download/v1.0/Otliv-Low-Tide-1h.exe) | [Godot project](02-1h-Persistent/Source/) |
| 24 hours | [Zaton: Last Ferry](#zaton-last-ferry) | [Download EXE · 558 MB](https://github.com/Cryptopiy/GPT-6.3-ASTRA-1MIN-10MIN-24H-METRO/releases/download/v1.0/Zaton-Last-Ferry-24h.exe) | [Godot project](03-24h-Persistent/Source/) |

| Last Shift | Low Tide | Last Ferry |
|:---:|:---:|:---:|
| [![Last Shift gameplay](01-10min-Persistent/preview.jpg)](01-10min-Persistent/) | [![Low Tide gameplay](02-1h-Persistent/preview.png)](02-1h-Persistent/) | [![Last Ferry gameplay](03-24h-Persistent/preview.png)](03-24h-Persistent/) |

The games have English menus, objectives, prompts and subtitles. The recordings are in Russian. For the full dialogue and the words printed on props, see [Low Tide recordings](#low-tide-recordings) and the [Last Ferry field guide](03-24h-Persistent/FIELD-GUIDE.en.md). The translations work alongside the original v1.0 downloads.

### Troubleshooting

Use 64-bit Windows and a Vulkan-capable graphics card. If a game does not open, check that the download finished and update the graphics driver. The builds are unsigned. If Windows shows a warning, verify the source and compare the file with the [SHA-256 checksums](SHA256SUMS.txt). Keep security protections enabled.

## Controls

| Key | Action |
|---|---|
| W A S D, mouse | Move and look around |
| Left / right mouse button | Fire / aim |
| 1 / 2 / 3 | Select pistol, shotgun or rifle |
| R / F | Reload / toggle flashlight |
| E | Interact with a nearby object while looking at it |
| Esc | Pause or resume |
| Q while paused | Quit |
| F1 on the language screen | Read the game license and third-party notices |

## Walkthroughs

### Zaton: Last Shift

Follow the rails to the switchboard on the right at the end of the narrow corridor. Press **E**, hold off the attack and pass through the gate. Clear the yard, then signal the ferry by the green lights at Pier 07. Press **Enter** while paused to restart.

The station signs lead from *Power Room* to *Exit* and *Pier 07*. The radio call is “Seven, we hear you. Follow the horn!” The ferry is *Smena* (“Shift”).

### Low Tide

Go through the train and take the side door. The gate switch is in the workshop. After the fight, follow the yellow pipe through the yard to the river. Sound the horn using the button by the left railing.

Hold **Shift** to run. **F11** toggles fullscreen and **F3** toggles the frame counter. While paused, use **← / →** for mouse sensitivity, **↑ / ↓** for volume, **G** for graphics quality and **Enter** to restart.

#### Low Tide recordings

<details>
<summary>Read the eight recordings in English · spoilers</summary>

Listen to the [Russian recordings](02-1h-Persistent/Tools/VoiceSources/). The [original voice script](02-1h-Persistent/Tools/voice.ps1) includes words that were shortened for the HUD. The [English transcript](02-1h-Persistent/Tools/voice.en.json) uses the same eight recording IDs.

| Recording | English |
|---|---|
| Boat · first call | Beacon Seven, this is the boat. We’ve got one trip left before high tide. The switchboard is in the workshop past the train. Turn the power on. |
| Operator’s log | 04:17. Train 713 is hanging over the river. I shut down the beacon. The resonators follow the hum. |
| Station announcement | The last train is leaving from track one. Stand clear. The doors are closing. |
| Power announcement | Attention. Power restored. Unlocking the floodgate. |
| Boat · after the fight | You sure made a racket. Into the yard, quick! Follow the yellow pipe to the water. |
| Boat · warning | They’re below you! Keep moving! |
| Boat · pier | I’m at the bridge. Sound the horn on the pier. |
| Boat · reply | I see the light, Seven. I’m coming for you. Hold on. |

</details>

### Zaton: Last Ferry

Climb the ramp with the yellow rails on the right and go through the medical carriage. Follow the pipes to the power room and pull the red switch. After the attack, take the right-hand gate and climb the stairs. Follow the blue **Pier 3** signs through the yards and the river terminal. Launch the red flare at the end of the pier. Wait for the gangway and press **E** when prompted.

| Key | Last Ferry action |
|---|---|
| Shift + W | Sprint forward |
| Tab | Show your objective and route |
| V or middle mouse button | Strike with your weapon |
| G | Inspect your weapon and wrist gauge |
| F2 / F3 | Toggle the HUD / show only subtitles and prompts |
| F11 or Alt + Enter | Toggle fullscreen |
| Tab while paused | Open settings. Home restores defaults, Esc goes back. |
| R while paused or at the end | Restart |

Settings persist between sessions. Restarting takes you back to the start of the level. The [field guide](03-24h-Persistent/FIELD-GUIDE.en.md) follows the route from the train to the ferry. It includes the handwritten notes, ticket, timetable and radio calls.

## Source and builds

1. On the [main branch](https://github.com/Cryptopiy/GPT-6.3-ASTRA-1MIN-10MIN-24H-METRO/tree/main), choose **Code → Download ZIP**. Extract the whole folder to a short path such as `C:\Games\Dev`.
2. In **Godot 4.7.2**, import the selected game's `Source/project.godot`, press **F5** and choose English. You can also launch a game directly in English by adding `-- --en` after the executable name. Use `-- --ru` for Russian.
3. To export, install the matching Godot templates. Choose **Windows Desktop**, keep PCK embedding enabled and save the EXE outside `Source`.

Each project contains the prepared assets. The optional [source tools](SOURCES.md#opening-a-project) may need Python, Blender, extra libraries or third-party source files. The project subtitle Нулевая отметка. Бакен-7 in [Low Tide](02-1h-Persistent/Source/project.godot) means “Zero Mark. Beacon 7”.

The 24-hour project includes [91 editable Blender files](03-24h-Persistent/Tools/art/) and an [English reference for scene names and voice data](03-24h-Persistent/Tools/ENGLISH.md).

## License

You may use, modify and distribute the games, source and original assets, including commercially. Credit the author when publishing, distributing or publicly showing the work. Include the [license](LICENSE) when redistributing copies. Godot and third-party components keep their own licenses.

> Games by Cryptopiy — https://www.youtube.com/@cryptopiy_
