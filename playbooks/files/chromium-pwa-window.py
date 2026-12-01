"""Makes PWAs of a Chromium-family browser open in their own window.

Run by playbooks/user/apps/webapps.yml with one JSON argument:
{"leveldb": <profile>/Sync Data/LevelDB, "apps": {label: app id, ...},
 "fix": false|true}.

The machine policy's default_launch_container: window only applies when the
browser has no display mode of its own for an app yet. YouTube's app id is
the one Chrome preinstalls in "open in a tab" mode, so --app-id= opens it in
a browser tab (Gmail, Docs, Sheets, Slides and Chat likewise), and a mode
synced from another device or set by hand wins the same way. The mode lives
in the profile's web apps database, a LevelDB under "Sync Data": each app is
the WebAppProto at web_apps-dt-<app id>, whose sync_data (field 1, a
sync_pb.WebAppSpecifics) holds user_display_mode (field 3: 1 browser tab,
3 standalone window, 4 tabbed window). The same switch as chrome://apps →
right-click → Open as window.

Without fix, reads a copy of the database (the browser locks it while
running) and prints the label of each app that opens in a tab. With fix,
sets those to standalone in place, printing one line per change; the browser
must be closed (the playbook checks), or it keeps the old mode in memory and
the database locked. Prints nothing when nothing needs (or needed) a change.
"""

import json
import pathlib
import shutil
import sys
import tempfile

import plyvel

KEY_PREFIX = b"web_apps-dt-"
SYNC_DATA = 1
USER_DISPLAY_MODE = 3
BROWSER = 1
STANDALONE = 3


def read_varint(buf, i):
    value = shift = 0
    while True:
        byte = buf[i]
        i += 1
        value |= (byte & 0x7F) << shift
        shift += 7
        if byte < 0x80:
            return value, i


def write_varint(value):
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def parse(buf):
    """Top-level fields of a protobuf message: [(field, wire type, value)]."""
    fields, i = [], 0
    while i < len(buf):
        key, i = read_varint(buf, i)
        field, wire = key >> 3, key & 7
        if wire == 0:
            value, i = read_varint(buf, i)
        elif wire == 1:
            value, i = buf[i : i + 8], i + 8
        elif wire == 2:
            length, i = read_varint(buf, i)
            value, i = buf[i : i + length], i + length
        elif wire == 5:
            value, i = buf[i : i + 4], i + 4
        else:
            raise ValueError(f"unsupported wire type {wire}")
        fields.append((field, wire, value))
    return fields


def serialize(fields):
    out = bytearray()
    for field, wire, value in fields:
        out += write_varint((field << 3) | wire)
        if wire == 0:
            out += write_varint(value)
        elif wire == 2:
            out += write_varint(len(value)) + bytes(value)
        else:
            out += bytes(value)
    return bytes(out)


def display_mode(record):
    for field, wire, value in parse(record):
        if field == SYNC_DATA and wire == 2:
            for sub, sub_wire, sub_value in parse(value):
                if sub == USER_DISPLAY_MODE and sub_wire == 0:
                    return sub_value
    return None


def as_standalone(record):
    fields = []
    for field, wire, value in parse(record):
        if field == SYNC_DATA and wire == 2:
            value = serialize(
                [
                    (s, w, STANDALONE if (s == USER_DISPLAY_MODE and w == 0) else v)
                    for s, w, v in parse(value)
                ]
            )
        fields.append((field, wire, value))
    return serialize(fields)


def in_tab(db, apps):
    tabbed = []
    for label, app_id in apps.items():
        record = db.get(KEY_PREFIX + app_id.encode())
        if record is not None and display_mode(record) == BROWSER:
            tabbed.append(label)
    return tabbed


def main():
    args = json.loads(sys.argv[1])
    leveldb = pathlib.Path(args["leveldb"])
    apps = args["apps"]
    if not apps or not (leveldb / "CURRENT").exists():
        return

    if not args.get("fix"):
        with tempfile.TemporaryDirectory() as tmp:
            copy = pathlib.Path(tmp) / "db"
            shutil.copytree(leveldb, copy, ignore=shutil.ignore_patterns("LOCK"))
            db = plyvel.DB(str(copy))
            try:
                for label in in_tab(db, apps):
                    print(label)
            finally:
                db.close()
        return

    db = plyvel.DB(str(leveldb))
    try:
        for label in in_tab(db, apps):
            key = KEY_PREFIX + apps[label].encode()
            record = db.get(key)
            new = as_standalone(record)
            # A re-encoding that moved anything but the one varint would be a
            # misparse: leave the record alone rather than write it.
            if serialize(parse(record)) != record or len(new) != len(record):
                print(f"{label}: unexpected record layout, left as is", file=sys.stderr)
                continue
            db.put(key, new)
            print(f"{label}: opens in its own window")
    finally:
        db.close()


if __name__ == "__main__":
    main()
