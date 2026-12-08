"""Use the pinned Studio SDK with the matching official direct runner."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
from genvm_linter.validate.artifacts import download_artifacts

version='v0.3.0-rc7'
archive=download_artifacts(version)
expected='e218a1854214681560351051f76fe2b878545cf3409455ef372d57014a88ca67'
if hashlib.sha256(archive.read_bytes()).hexdigest()!=expected:
    raise SystemExit('Runner archive checksum mismatch; refusing to run')
dest=Path.home()/'.cache/gltest-direct'/f'genvm-universal-{version}.tar.xz'
dest.parent.mkdir(parents=True,exist_ok=True)
if not dest.exists():shutil.copy2(archive,dest)
env=dict(os.environ,GENVM_VERSION=version)
raise SystemExit(subprocess.call([sys.executable,'-m','pytest','tests/test_contract.py','-q'],env=env))
