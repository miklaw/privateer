Privateer Save Game Editor with GUI
==========================

This is a fork of MestreLion's update of PREDIT.  It was vibecoded to run using updated python binaries and has a GUI to let you select the save files you want to edit, easily change the station you are on, and quickly reset story mission progress.  I only created it to reset the story mission after a failed result and saved over it, so the ship modifications were left untouched, use at your own risk, or fork this and make it even better.

Library and command-line tools to read and modify saved games from *Wing Commander: Privateer*

Largely inspired by and only made possible thanks to the amazing `PREDIT` tool created by Wayne Sikes.

Usage
-----

#### Graphical interface

On Windows, launch the editor directly:

```sh
python privtool.py
```

Or:

```sh
python -m privtool
```

Use **File > Open Save** to inspect a save. Player name and call sign can be edited
and saved in place or to a copy. Under Plot Progress, choose a Story Mission Fixer
and the available Mission Progress value. **Reset to Mission 1** resets the
selected fixer's progress selection without changing the fixer. Saving writes the
fixer's situation; Mission Progress and its reset are currently UI selections
only because the mission-progress save field is not yet mapped. The records tree
also supports exporting parsed records to JSON.

Use **Open Database...** to load a PREDIT `PRECS.DAT` preset file. The PREDIT
Database tab lists the available records and shows the preset description and
hex data.

A copy of PREDIT 2.1's `PRECS.DAT` is bundled with PrivTool and loads
automatically on startup. Use **Open PREDIT Database...** to load another copy.

Patches are welcome! Fork, hack, request pull!

License and Copyright
---------------------
```
Copyright (C) 2020 Rodrigo Silva (MestreLion) <linux@rodrigosilva.com>.
License GPLv3+: GNU GPL version 3 or later <http://gnu.org/licenses/gpl.html>.
This is free software: you are free to change and redistribute it.
There is NO WARRANTY, to the extent permitted by law.
```
