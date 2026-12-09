# Home Near Work — a Whiskerwood mod

[简体中文](README.zh-CN.md)

Whiskers live closer to where they work and waste less time walking. The base game does not consider workplaces when it picks homes, and whiskers never move when they change jobs. This mod quietly moves them into homes closer to their workplace.

- Steam Workshop: https://steamcommunity.com/sharedfiles/filedetails/?id=3820097130
- Tested on game versions 0.7.209.0 and 0.7.213.0
- English and Simplified Chinese

## How it decides

- **When**: once after a save finishes loading, then every morning (about 20 seconds after a new day starts). Switching *Settings → Mods → Home Near Work* Off and back On runs it right away.
- **Move into a free bed**: if a house with a free bed is closer to the whisker's workplace by at least 6 cubes and is not a lower housing tier than the current home, the whisker moves there.
- **Swap homes**: two whiskers swap only if neither ends up farther from work and together they save at least 12 cubes. Swaps only happen between houses of the same tier.
- **Left alone**: whiskers with a manually assigned home, without a job, currently at home, or with the Loner or Snorer trait; nobody is moved into a house where a Loner or Snorer lives.
- **Guarantees**: never lowers housing tier, never makes anyone's commute longer.
- Distance is the straight-line distance between the house and the workplace building. 1 cube = 50 game units.

Every move and swap is written to `%LOCALAPPDATA%\Whiskerwood\Saved\Logs\modlog.txt` (lines starting with `[HomeNearWork]`: `move`, `swap`, `verify`, and a `houses= movable= moves= swaps=` summary).

## Install

Subscribe on the Steam Workshop, or copy `HomeNearWork.pak` and `HomeNearWork.uplugin` from a [release](../../releases) into `%LOCALAPPDATA%\Whiskerwood\Saved\mods\HomeNearWork\`. Do not use both at the same time.

## How it works

The game exposes no "assign home" function, so the mod edits the same data the game uses for housing:

- `APrototype_Agent.m_state.Home` — the whisker's home (`UHouse` component)
- `UHouse.m_bedSlots[]` — `FHouseSlot { isPermenantReservation, reservingAgent, isAgentPresent }`
- `APrototype_Agent::GetWorkplace()` — the whisker's workplace

A move clears the old bed slot, writes the whisker into the new slot and sets `m_state.Home`. Before each run the mod checks whether its previous changes were kept by the game and logs `verify previous moves kept=X/Y`.

## Repository layout

| Path | Contents |
|---|---|
| `Content/Mods/HomeNearWork/` | The mod assets (`BP_MapLoad`, `BP_MainMenuLoad`, `PAL_HomeNearWork`) and `HomeNearWork.uplugin` |
| `tools/` | Scripts that generated the blueprints, plus packaging and upload helpers |
| `workshop/` | Workshop descriptions (EN/ZH) and the preview image |

## Building from source

1. Set up the official modkit: https://github.com/Whiskerwood-Modding/Whiskerwood-Project (custom UE 5.8 build). The engine's precompiled libraries need MSVC 14.44 or newer.
2. Copy `Content/Mods/HomeNearWork` into the modkit's `Content/Mods/`.
3. The housing fields are `BlueprintReadOnly` in the game's reflection dump, so blueprints cannot write them. Run `tools/patch_jmap.py <original.jmap.gz> <Content/DynamicClasses/...jmap.gz>` to drop that flag on those fields before opening the editor (runtime does not check the flag).
4. Open the project; the existing assets can be edited directly. To regenerate the logic from scripts instead:
   - start the editor with `-ExecCmds="ModelContextProtocol.StartServer,py <repo>/tools/ue_watcher.py"` (UE 5.8's built-in MCP server plus a small Python inbox);
   - `python tools/uerun.py tools/job_helpers.py` builds the helper functions that read/write game fields;
   - `python tools/build_mapload.py` and `python tools/build_mainmenu.py` write the rest through the editor's Blueprint DSL.
5. Package with the modkit's *Cook & Install*, or `RunUAT BuildCookRun` as in the modkit's `ModActions.cpp`. The mod is pak chunk 42 (`pakchunk42-Windows.pak` → rename to `HomeNearWork.pak`).

Paths in the scripts assume a Windows machine; adjust them for your setup. `tools/workshop_upload.py` is the author's uploader (Steamworks UGC through the logged-in Steam client) and is only needed to publish your own item.

## Contributing

Bug reports with the `[HomeNearWork]` log lines are very welcome, on the Workshop page or as GitHub issues. Pull requests are welcome too.

## License

MIT, see [LICENSE](LICENSE). Created using the Whiskerwood modkit https://github.com/Whiskerwood-Modding/Whiskerwood-Project. Whiskerwood is a trademark of its respective owners; this project is not affiliated with them.
