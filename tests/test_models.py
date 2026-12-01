import hashlib
import io
import json
import zipfile

import pytest

from tanakacap import models


@pytest.fixture
def repository(tmp_path, monkeypatch):
    monkeypatch.setattr(models, 'ROOT', tmp_path)
    (tmp_path / 'models').mkdir()
    (tmp_path / 'release/notices').mkdir(parents=True)
    content = b'test model'
    digest = hashlib.sha256(content).hexdigest()
    (tmp_path / 'models/catalog.json').write_text(json.dumps({'test': {'url': 'https://example.invalid/model', 'format': 'onnx'}}))
    (tmp_path / 'release/models.lock.json').write_text(json.dumps({'models/test/model.onnx': digest, 'models/iris-landmark.LICENSE': digest}))
    (tmp_path / 'release/notices/Iris-Apache-2.0.txt').write_bytes(content)
    monkeypatch.setattr(models.urllib.request, 'urlopen', lambda *a, **k: io.BytesIO(content))
    return tmp_path, content, digest


@pytest.mark.parametrize('archive', [False, True])
def test_download_and_reuse(repository, monkeypatch, archive):
    root, content, digest = repository
    if archive:
        (root / 'models/catalog.json').write_text(json.dumps({'test': {'url': 'https://example.invalid/model'}}))
        data = io.BytesIO()
        with zipfile.ZipFile(data, 'w') as z:
            z.writestr('../../model.onnx', content)
        monkeypatch.setattr(models.urllib.request, 'urlopen', lambda *a, **k: io.BytesIO(data.getvalue()))
    assert models.fetch('test')['onnx_sha256'] == digest
    monkeypatch.setattr(models.urllib.request, 'urlopen', lambda *a, **k: pytest.fail('Unexpected download'))
    assert models.fetch('test')['model_id'] == 'test'
    assert not list((root / 'models/test').glob('.fetch-*'))
    assert not (root / 'model.onnx').exists()


def test_existing_without_receipt_is_verified_not_replaced(repository, monkeypatch):
    root, content, digest = repository
    target = models.model_path('test')
    target.parent.mkdir()
    target.write_bytes(content)
    monkeypatch.setattr(models.urllib.request, 'urlopen', lambda *a, **k: pytest.fail('Unexpected download'))
    assert models.fetch('test')['onnx_sha256'] == digest
    assert target.read_bytes() == content


@pytest.mark.parametrize('bad_receipt', [False, True])
def test_tampered_existing_rejected(repository, bad_receipt):
    root, content, digest = repository
    models.fetch('test')
    target = models.model_path('test')
    if bad_receipt:
        target.with_suffix('.receipt.json').write_text(json.dumps({'model_id': 'test', 'onnx_sha256': '0'*64}))
    else:
        target.write_bytes(b'changed')
        target.with_suffix('.receipt.json').write_text(json.dumps({'model_id': 'test', 'onnx_sha256': hashlib.sha256(b'changed').hexdigest()}))
    before = target.read_bytes()
    with pytest.raises(RuntimeError):
        models.fetch('test')
    assert target.read_bytes() == before


@pytest.mark.parametrize('failure', ['checksum', 'network', 'zip'])
def test_failed_download_leaves_no_model_or_temp(repository, monkeypatch, failure):
    root, content, digest = repository
    if failure == 'network':
        def broken(*a, **k):
            raise OSError('offline')
        monkeypatch.setattr(models.urllib.request, 'urlopen', broken)
    else:
        monkeypatch.setattr(models.urllib.request, 'urlopen', lambda *a, **k: io.BytesIO(b'changed'))
        if failure == 'zip':
            (root / 'models/catalog.json').write_text(json.dumps({'test': {'url': 'https://example.invalid/model'}}))
    with pytest.raises((RuntimeError, OSError, zipfile.BadZipFile)):
        models.fetch('test')
    assert list((root / 'models/test').iterdir()) == []


def test_licenses_copy_verify_and_preserve_mismatch(repository):
    root, content, digest = repository
    models.prepare_licenses()
    models.prepare_licenses()
    target = root / 'models/iris-landmark.LICENSE'
    assert target.read_bytes() == content
    target.write_bytes(b'user file')
    with pytest.raises(RuntimeError, match='Checksum mismatch'):
        models.prepare_licenses()
    assert target.read_bytes() == b'user file'
    assert not list((root / 'models').glob('.license-*'))


def test_changed_notice_cannot_be_installed(repository):
    root, content, digest = repository
    (root / 'release/notices/Iris-Apache-2.0.txt').write_bytes(b'changed')
    with pytest.raises(RuntimeError):
        models.prepare_licenses()
    assert not (root / 'models/iris-landmark.LICENSE').exists()


def test_unknown_checksum_fails_before_network(repository, monkeypatch):
    root, content, digest = repository
    (root / 'release/models.lock.json').write_text('{}')
    monkeypatch.setattr(models.urllib.request, 'urlopen', lambda *a, **k: pytest.fail('Unexpected download'))
    with pytest.raises(RuntimeError, match='Missing trusted'):
        models.fetch('test')


def test_research_checksum_in_catalog(repository):
    root, content, digest = repository
    (root / 'release/models.lock.json').write_text('{}')
    (root / 'models/catalog.json').write_text(json.dumps({'test': {'url': 'https://example.invalid/model', 'format': 'onnx', 'expected_sha256': digest}}))
    assert models.fetch('test')['onnx_sha256'] == digest


def test_orphan_receipt_mismatch_is_preserved(repository, monkeypatch):
    root, content, digest = repository
    target = models.model_path('test')
    target.parent.mkdir()
    receipt = target.with_suffix('.receipt.json')
    before = json.dumps({'model_id': 'other', 'onnx_sha256': digest})
    receipt.write_text(before)
    monkeypatch.setattr(models.urllib.request, 'urlopen', lambda *a, **k: pytest.fail('Unexpected download'))
    with pytest.raises(RuntimeError, match='Orphan'):
        models.fetch('test')
    assert receipt.read_text() == before
    assert not target.exists()


def test_interrupted_transfer_cleans_partial(repository, monkeypatch):
    root, content, digest = repository

    class Interrupted(io.BytesIO):
        def read(self, size=-1):
            if self.tell():
                raise OSError('transfer interrupted')
            return super().read(3)

    monkeypatch.setattr(models.urllib.request, 'urlopen', lambda *a, **k: Interrupted(content))
    with pytest.raises(OSError, match='interrupted'):
        models.fetch('test')
    assert list((root / 'models/test').iterdir()) == []


def test_repository_release_and_catalog_have_one_checksum_source():
    lock = json.loads((models.ROOT / 'release/models.lock.json').read_text(encoding='utf-8'))
    for name, info in models.catalog().items():
        in_release = f'models/{name}/model.onnx' in lock
        assert in_release != ('expected_sha256' in info)
        assert len(models.expected_sha256(name)) == 64
