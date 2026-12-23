Privateer Save Game Editor with GUI
==========================

This is a fork of Mstreleon's update of PREDIT.  It was vibecoded to run using updated python binaries and has a GUI to let you select the save files you want to edit, easily change the station you are on, and quickly reset story mission progress.  I only created it to reset the story mission after a failed result and saved over it, so the ship modifications were left untouched, use at your own risk, or fork this and make it even better.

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

#### Library

``` pycon
>>> import privtool
>>> save = privtool.Save("/path/to/SAVE.SAV")
>>> save.player_name
'RODRIGO SILVA'
>>> save.call_sign
'MESTRE LION'
>>>
```

#### Command-line

```sh
$ python -m privtool -v "/path/to/SAVE.SAV"
DEBUG: Offset padding: b'\x00\xe0'
DEBUG: file_size = 2649, off_head = 40, off_player = 64, off_gameplay = 73, off_data = 83
INFO : num_missions = 3
DEBUG: Mission 0 header: b'U\x00\x00\xe0^\x00\x00\xe0'
DEBUG: Mission 1 header: b']\x02\x00\xe0f\x02\x00\xe0'
DEBUG: Mission 2 header: b'\xd9\x04\x00\xe0\xe2\x04\x00\xe0'
DEBUG: Unknown offset: 1751
DEBUG: Unknown offset: 1815
DEBUG: Unknown offset: 2083
DEBUG: Unknown offset: 2127
DEBUG: off_playername = 2616, off_callsign = 2634
INFO : 'RODRIGO SILVA' / 'MESTRE LION'
```


Installing
----------

#### From Git:

```sh
git clone https://github.com/MestreLion/privateer
cd privateer
pip install --user -e .
```

#### From PyPi (soon!):

```sh
pip install --user <package>
```


Contributing
------------

Patches are welcome! Fork, hack, request pull!

If you find a bug or have any enhancement request, please open a
[new issue](https://github.com/MestreLion/privateer/issues/new)


Author
------

Rodrigo Silva (MestreLion) <linux@rodrigosilva.com>

License and Copyright
---------------------
```
Copyright (C) 2020 Rodrigo Silva (MestreLion) <linux@rodrigosilva.com>.
License GPLv3+: GNU GPL version 3 or later <http://gnu.org/licenses/gpl.html>.
This is free software: you are free to change and redistribute it.
There is NO WARRANTY, to the extent permitted by law.
```
