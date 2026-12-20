"""Called from index.html: unpack and convert one .ssf file, return the zip path."""

import os
import shutil
import stat
import zipfile
from pathlib import Path
from types import SimpleNamespace

from ssfconv.convert import convert
from ssfconv.extract.ssf import extract_ssf

WORK = Path("/tmp/ssfconv")


def run(data, file_name, skin_type):
    shutil.rmtree(WORK, ignore_errors=True)
    (WORK / "in").mkdir(parents=True)
    src = WORK / "in" / file_name
    src.write_bytes(data.to_bytes())
    dest = WORK / "out" / src.stem
    dest.mkdir(parents=True)

    extract_ssf(src, dest)
    err = convert(SimpleNamespace(src=dest, type=skin_type, install=False))
    if err:
        raise RuntimeError("convert returned %s" % err)

    archive = WORK / (dest.name + ".zip")
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(dest.rglob("*")):
            name = str(path.relative_to(dest.parent))
            if path.is_symlink():
                # fcitx 皮肤里有符号链接，按 Unix 符号链接写入 zip
                info = zipfile.ZipInfo(name)
                info.create_system = 3
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                zf.writestr(info, os.readlink(path))
            elif path.is_file():
                zf.write(path, name)
    return str(archive)
