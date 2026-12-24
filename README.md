# EUZO Coach Builder 0.1.0

[日本語 README](README.ja.md)

Build the **EUZO AERO ACE** mod offline on Windows using your own Euro Truck Simulator 2 (ETS2) 1.62 installation and Coaches DLC. The coach uses right-hand drive for right-hand traffic.

EUZO AERO ACE is an unofficial AERO ACE–inspired mod based on the ETS2 MAN Coach. It approximates the exterior and retains the MAN Coach interior. SCS Software, MAN, and the real-world vehicle manufacturer do not endorse or partner on this project.

## Project purpose and distribution

This is a MOD creation kit, not a distribution of a completed MOD. Python scripts extract and modify game files from the user’s own installation and convert the coach exterior into an AERO ACE-inspired design. No original SCS game archives, extracted vehicle assets or generated MOD are distributed with this kit. The EUZO name is used to distinguish this unofficial project from real-world manufacturers.

Personal use and modification are permitted. Redistribution of the kit, modified versions and generated MODs is prohibited. See [Terms of use and disclaimer](LICENSE.md) and [Rights notice](NOTICE.md).

**No support is provided. Only ETS2 1.62 is supported; there are no plans to support other versions.**

Project credit: MoonaWorks.

## Requirements

- 64-bit Windows, Windows PowerShell, and the Yu Gothic UI font.
- ETS2 1.62 with **Coaches DLC** installed through Steam. The game folder must contain `base.scs`, `base_share.scs`, `base_vehicle.scs`, `def.scs`, and `dlc_bus.scs`.
- **Blender 3.6.23**, including its bundled Python 3.10 and NumPy 1.23.5.
- Windows x64 **ConverterPIX** and **SCS Conversion Tools 2.21**. For first-time stock extraction, also obtain **SCS Extractor** with support for the ETS2 1.62 archives.
- Free disk space for extraction and build files. Extraction can require up to 24 GiB of free temporary space. Allow additional space for build files and the output.

## Set up, build, and install

1. Extract the ZIP into a writable local directory.
2. Run `setup.bat`. Select detected installations and enter any missing paths. For manual setup, enter `M` on the first run, edit the new `config.json`, and run `setup.bat` again.
3. Run `build.bat`. The mod is saved as `output/EUZO_AERO_ACE.scs`. If an existing file of the same name has different contents, it moves to `output/backup/`.
4. Copy the SCS to the `mod` directory under your ETS2 user data folder. Enable the mod in the game's Mod Manager.

New EUZO coaches have no front, rear, or side EUZO wordmark by default. In the accessory shop, each position offers an EUZO logo and a no-logo option. The separate windshield emblem (❖) remains available in the front badge slot.

| Setting | Path |
| --- | --- |
| `game` | ETS2 installation folder containing the game archives |
| `stock` | Dedicated folder outside the builder and game folders. The builder uses its `current` subfolder |
| `blender` | Blender 3.6.23 `blender.exe` |
| `pix` | `converter_pix.exe` |
| `extractor` | `scs_extractor.exe`. May be empty when the stock cache is complete |
| `conversion` | SCS Conversion Tools 2.21 root containing `base` and `bin` |
| `user_data` | ETS2 profile folder for locating the manual installation destination |

The BAT launchers accept single Windows backslashes in the path fields of `config.json`, for example `"stock": "D:\ets_Tools\stock"`. Forward slashes and standard JSON doubled backslashes also work. Keep the template values for `work`, `temp`, `logs`, and `output`.

## Troubleshooting

- If an archive is missing, check the game version, the Coaches DLC installation, and the `game` path.
- If extraction fails, check the tool paths, tool versions, and free space. Use a fresh dedicated stock folder when changing the game data source.
- Setup and build create a run log in the displayed `logs/run-*.log` path. On failure, check that log and any stage logs under work. Each build starts in a new working folder.
- If an interrupted build leaves `work/.builder.lock`, check that the builder has stopped before deleting the lock file.

See the [texture guide (Japanese)](TEXTURE_GUIDE.ja.md) for DDS paths, dimensions, and formats.
