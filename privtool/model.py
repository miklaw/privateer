# This file is part of PrivTool, see <https://github.com/MestreLion/privtool>
# Copyright (C) 2021 Rodrigo Silva (MestreLion) <linux@rodrigosilva.com>
# License: GPLv3 or later, at your choice. See <http://www.gnu.org/licenses/gpl>

"""
    Data Classes
"""

import logging
import os.path

from . import binread as b


HEAD_OFFSETS = 6
MISSION_HEAD_SIZE  = 8

MAX_SIZE_PLAYERNAME = 18  # Weird, but true. Includes '\0' NUL terminator
MAX_SIZE_CALLSIGN = 15
MAX_NUM_MISSIONS = 4

PLOT_SITUATIONS = {
    0: "Sandoval",
    1: "Tayla",
    2: "Lynch",
    3: "Masterson",
    4: "Murphy/Monkhouse",
    5: "Cross",
    7: "Admiral Terrell",
}

MISSION_PROGRESS_COUNTS = {
    0: 1,
    1: 4,
    2: 4,
    3: 4,
    4: 4,
    5: 4,
    7: 2,
}

RECORD_CONTAINERS = ('FORM', 'REALFORM', 'FFORM')


log = logging.getLogger(__name__)


class Save:
    def __init__(self, path: str = ""):
        self.path = ""
        self.missions = []
        self.forms = []
        self.records = []
        self.player_name = ""
        self.call_sign = ""
        self.situation = None
        if path:
            self.load(path)

    def load(self, path):
        self.path = path
        self.records = load(path)
        with b.binopen(path) as f:
            f.read_int()
            off_player = f.read_offset()
            f.seek(off_player)
            self.situation = f.read(1)[0]
            off_head = off_player - HEAD_OFFSETS * f.OFFSET_SIZE
            f.seek(off_head)
            for _ in range(HEAD_OFFSETS - 2):
                f.read_offset()
            off_playername = f.read_offset()
            off_callsign = f.read_offset()
            f.seek(off_playername)
            self.player_name = f.read_fixed_string(MAX_SIZE_PLAYERNAME)
            f.seek(off_callsign)
            self.call_sign = f.read_fixed_string(MAX_SIZE_CALLSIGN)

    def save(self, path=None):
        destination = path or self.path
        if not destination:
            raise ValueError("A destination path is required")

        import shutil
        if os.path.abspath(destination) != os.path.abspath(self.path):
            shutil.copyfile(self.path, destination)

        with b.binopen(self.path) as source:
            source.read_int()
            off_player = source.read_offset()
            off_head = off_player - HEAD_OFFSETS * source.OFFSET_SIZE
            source.seek(off_head)
            for _ in range(HEAD_OFFSETS - 2):
                source.read_offset()
            off_playername = source.read_offset()
            off_callsign = source.read_offset()

        def fixed_bytes(text, size):
            try:
                data = text.encode("ascii")
            except UnicodeEncodeError as error:
                raise ValueError("Player names and call signs must use ASCII characters") from error
            if len(data) >= size:
                data = data[:size - 1]
            return data + b"\0" * (size - len(data))

        with open(destination, "r+b") as f:
            if self.situation in PLOT_SITUATIONS:
                f.seek(off_player)
                f.write(bytes((self.situation,)))
            f.seek(off_playername)
            f.write(fixed_bytes(self.player_name, MAX_SIZE_PLAYERNAME))
            f.seek(off_callsign)
            f.write(fixed_bytes(self.call_sign, MAX_SIZE_CALLSIGN))

        self.path = destination


def load(path):
    """For now, a monolithic top-level function"""
    # TOP: 16 + 8 * num_missions
    #   file_size
    #   offset PLAYER_PARMS
    #   offset GAMEPLAY_PARMS
    #   offset DATA_PARMS
    #   missions_head: num_missions * data[8]
    # HEAD: 24
    #   offset FORM_0
    #   offset special
    #   offset FORM_1
    #   offset FORM_2
    #   offset PLAYERNAME
    #   offset CALLSIGN
    # PLAYER_PARMS: 9
    # GAMEPLAY_PARMS: variable
    # DATA_PARMS: variable
    # RECORDS:
    #   string 'NAME'\0
    #   pad[1] = \0
    #   data_size[2] (BIG Endian!)
    #   data[data_size]
    # if record NAME is FORM, REALFORM, FFORM: record is a container (Form)

    offsets = []
    record_offsets = []
    mission_headers = []
    records = {}
    with b.binopen(path) as f:
        # TOP #################################################################
        file_size    = f.read_int()
        off_player   = f.read_offset()
        off_gameplay = f.read_offset()
        off_data     = f.read_offset()
        off_head     = off_player - HEAD_OFFSETS * f.OFFSET_SIZE

        log.debug(", ".join((
            "file_size = %(file_size)s",
            "off_head = %(off_head)s",
            "off_player = %(off_player)s",
            "off_gameplay = %(off_gameplay)s",
            "off_data = %(off_data)s",
        )), locals())

        if file_size != os.path.getsize(path):
            log.warning("File size mismatch in %s: %s, expected %s",
                        path, os.path.getsize(path), file_size)

        # Mission headers
        num_missions = (off_head - f.tell()) / MISSION_HEAD_SIZE
        if not num_missions == int(num_missions):
            log.error("Number of missions is not an integer: %s"
                      " [offset=%s, off_head=%s, off_player=%s]",
                      num_missions, f.tell(), off_head, off_player)
            return
        num_missions = int(num_missions)
        log.info("num_missions = %s", num_missions)
        if not 0 <= num_missions <= MAX_NUM_MISSIONS:
            log.warning("Non-standard number of missions: %s, expected at most %s",
                        num_missions, MAX_NUM_MISSIONS)
        for i in range(num_missions):
            mission_headers.append(f.read(MISSION_HEAD_SIZE))
            log.debug("Mission %s header: %s", i, mission_headers[-1])

        # HEAD ################################################################
        # The 2nd offset is to unknown data, the last 2 are name and callsign
        for i in range(HEAD_OFFSETS - 2):
            if i == 1:
                log.debug("Unknown data offset %4d", f.read_offset())
                continue
            record_offsets.append(f.read_offset())
            log.debug("FORM at file offset %4d", record_offsets[-1])

        off_playername = f.read_offset()
        off_callsign   = f.read_offset()
        log.debug(", ".join((
            "off_playername = %(off_playername)s",
            "off_callsign = %(off_callsign)s",
        )), locals())
        if (
                (not off_playername + MAX_SIZE_PLAYERNAME == off_callsign) or
                (not off_callsign   + MAX_SIZE_CALLSIGN   == file_size)
        ):
            log.warning("Name/Callsign offset mismatch for file size %s: %s, %s",
                        file_size, off_playername, off_callsign)

        # *_PARMS #############################################################
        # As we're not reading them yet, position file cursor as if we did
        f.seek(record_offsets[0])

        # Records #############################################################
        forms = 0
        for offset in record_offsets:
            _size, forms = read_record(f, offset, forms=forms, records=records)

        # Name and Callsign ###################################################
        f.check_pos(off_playername, "sort of")  # yeah, it overlaps 1 byte
        playername = f.read_fixed_string(MAX_SIZE_PLAYERNAME)
        callsign   = f.read_fixed_string(MAX_SIZE_CALLSIGN)
        log.info("%r / %r ", playername, callsign)
        f.check_pos(file_size)

        return records


def read_record(f, offset, max_size=None, forms=0, records=None, level=0):
    f.check_pos(offset)
    name, hsize, dsize, partial = f.read_record_header(max_size)
    size = hsize + dsize
    indent = ' ' * 4 * level

    if partial:
        # Will soon be downgraded to DEBUG, as this seems to be expected
        log.warning("Partial record data after offset %s, size %d: %r",
                    offset, size, name)
        if records is not None:
            records['tail'] = repr(name)
        return size, forms

    if max_size is not None and max_size < dsize:
        log.warning("Declared %s bytes of data would exceed parent's %s"
                    " remaining size. Adjusting data size to fit.",
                    dsize, max_size)
        adj = f" (originally {dsize:3d})"
        dsize = max_size
    else:
        adj = ""

    if level == 0 and not name == 'FORM':
        log.warning("Top-level record is expected to be a FORM")

    # Leaf record
    if name not in RECORD_CONTAINERS:
        log.info("%s%-8s offset %3d, total size %3d: header %2d, data %3d%s",
                 indent, name, offset, size, hsize, dsize, adj)
        data = f.read(dsize)
        log.debug(data)
        if records is not None:
            records[name] = repr(data)
        return size, forms

    # Containers (*FORM)
    fullname = f'{name}-{forms:02d}'
    bar = '-' * (5 + max(0, 15 * (3 - level)))
    log.info("%sBEGIN %s offset %3d, total size %3d: header %2d, data %3d%s %s",
             indent, fullname, offset, size, hsize, dsize, adj, bar)
    rsize = 0
    forms += 1
    if records is not None:
        records[fullname] = recs = {}
    else:
        recs = None
    while rsize < dsize:
        sz, forms = read_record(f, offset + hsize + rsize, dsize-rsize, forms, recs, level+1)
        rsize += sz
    log.info("%sEND   %s, %s data bytes read %s%s",
             indent, fullname, rsize, bar, 28*'-')
    if not rsize == dsize:
        log.warning("Data size mismatch for %s: declared %s, actual record data is %s",
                    fullname, dsize, rsize)
        size = hsize + rsize
    return size, forms
