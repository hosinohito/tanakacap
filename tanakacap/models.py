"""Explicit model downloads and reproducible local model identity."""
import hashlib
import json
import shutil
import tempfile
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def catalog():
    return json.loads((ROOT / 'models/catalog.json').read_text(encoding='utf-8'))


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def model_path(name):
    if name not in catalog():
        raise ValueError(f'Unknown model: {name}')
    return ROOT / 'models' / name / 'model.onnx'


def expected_sha256(name):
    """Release assets use the release lock; research-only assets use the catalog."""
    info = catalog()[name]
    lock_path = ROOT / 'release/models.lock.json'
    lock = json.loads(lock_path.read_text(encoding='utf-8')) if lock_path.exists() else {}
    expected = lock.get(f'models/{name}/model.onnx', info.get('expected_sha256'))
    if not expected or len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
        raise RuntimeError(f'Missing trusted model checksum: {name}. Use the development checkout with release/models.lock.json.')
    return expected


def verify(path, expected):
    actual = sha256(path)
    if actual != expected:
        raise RuntimeError(f'Checksum mismatch: {path}; expected={expected}, actual={actual}. Existing files were not replaced.')


def prepare_licenses():
    relative = 'models/iris-landmark.LICENSE'
    expected = json.loads((ROOT / 'release/models.lock.json').read_text(encoding='utf-8'))[relative]
    source = ROOT / 'release/notices/Iris-Apache-2.0.txt'
    target = ROOT / relative
    verify(source, expected)
    if target.exists():
        verify(target, expected)
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.license-', dir=target.parent) as temp:
        partial = Path(temp) / target.name
        shutil.copyfile(source, partial)
        verify(partial, expected)
        # Windows rename refuses an existing target, including concurrent creation.
        partial.rename(target)


def fetch(name):
    info = catalog()[name]
    expected = expected_sha256(name)
    target = model_path(name)
    receipt = target.with_suffix('.receipt.json')
    if target.exists():
        verify(target, expected)
        if receipt.exists():
            stored = json.loads(receipt.read_text(encoding='utf-8'))
            if stored.get('onnx_sha256') != expected or stored.get('model_id') != name:
                raise RuntimeError(f'Model receipt disagrees with trusted checksum or model ID: {receipt}')
        else:
            stored = {**info, 'model_id': name, 'onnx_sha256': expected,
                      'integrity_note': 'Existing model verified against repository checksum; original download provenance unavailable.'}
        return stored
    if receipt.exists():
        stored = json.loads(receipt.read_text(encoding='utf-8'))
        if stored.get('onnx_sha256') != expected or stored.get('model_id') != name:
            raise RuntimeError(f'Orphan model receipt disagrees with trusted checksum or model ID: {receipt}')
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.fetch-', dir=target.parent) as temp:
        archive = Path(temp) / 'download'
        partial = Path(temp) / 'model.onnx'
        request = urllib.request.Request(info['url'], headers={'User-Agent': 'TanakaCap/0.1'})
        with urllib.request.urlopen(request, timeout=60) as source, archive.open('wb') as dest:
            shutil.copyfileobj(source, dest)
        if info.get('format') == 'onnx':
            shutil.copyfile(archive, partial)
            member = None
        else:
            with zipfile.ZipFile(archive) as bundle:
                members = [m for m in bundle.infolist() if m.filename.endswith('.onnx')]
                if len(members) != 1:
                    raise RuntimeError(f'Expected one ONNX file, found {len(members)}')
                with bundle.open(members[0]) as source, partial.open('wb') as dest:
                    shutil.copyfileobj(source, dest)
                member = members[0].filename
        verify(partial, expected)
        stored = {**info, 'model_id': name, 'downloaded_utc': datetime.now(timezone.utc).isoformat(),
                  'archive_sha256': sha256(archive), 'onnx_sha256': expected,
                  'archive_member': member,
                  'integrity_note': 'Verified against repository checksum; not an upstream signed checksum.'}
        new_receipt = Path(temp) / 'receipt.json'
        new_receipt.write_text(json.dumps(stored, indent=2), encoding='utf-8')
        partial.rename(target)
        new_receipt.replace(receipt)
    return stored
