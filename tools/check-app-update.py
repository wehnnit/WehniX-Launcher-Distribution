"""Exercise the published predecessor updater and resource bootstrap on a disposable CI Mac."""
import base64
import ctypes
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import stat
import subprocess
import sys
import time
import uuid

FEED = 'https://wehnix-launcher.wehnit-studios.workers.dev/updates/beta.json'
DISTRIBUTION = 'https://github.com/wehnnit/WehniX-Launcher-Distribution/releases/download'


def download(url, path):
    subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location', '--retry', '3',
                    '--max-time', '420', '--output', str(path), url], check=True)


def wait_result(path, states, seconds, helper=None):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if path.exists():
            result = json.loads(path.read_bytes())
            if result.get('status') in states:
                return result
            if result.get('status') == 'failed':
                raise RuntimeError(result.get('message', 'Installation failed'))
        if helper is not None and helper.poll() is not None:
            raise RuntimeError(f'Update helper exited before {states}: {helper.returncode}')
        time.sleep(0.25)
    raise TimeoutError(f'Waiting for {states}')


def file_hash(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def app_info(app):
    return plistlib.loads((app / 'Contents/Info.plist').read_bytes())


def catalog(app):
    raw = (app / 'Contents/Resources/ReleaseResourceInheritance.json').read_bytes()
    info = json.loads(raw)
    version = app_info(app)['CFBundleShortVersionString']
    expected = {'1.1.5': '1.1.4', '1.1.7': '1.1.6', '1.1.8': '1.1.6', '1.1.9': '1.1.6', '1.1.10': '1.1.6', '1.1.13': '1.1.12', '1.1.14': '1.1.12', '1.1.15': '1.1.12', '1.1.16': '1.1.12', '1.1.17': '1.1.12', '1.1.24': '1.1.12', '1.1.25': '1.1.12', '1.1.26': '1.1.12', '1.1.27': '1.1.12', '1.1.28': '1.1.12', '1.1.29': '1.1.12', '1.1.30': '1.1.12', '1.1.31': '1.1.12', '1.1.32': '1.1.12', '1.1.33': '1.1.12', '1.1.34': '1.1.12', '1.1.35': '1.1.35', '1.1.36': '1.1.35', '1.1.39': '1.1.38', '1.1.40': '1.1.38', '1.1.43': '1.1.42'}.get(version, version)
    assert info['schemaVersion'] == 1 and info['release'] == expected
    if version in ('1.1.38', '1.1.39', '1.1.40', '1.1.41', '1.1.42', '1.1.43'):
        expected_build = {'1.1.38': '2026123101', '1.1.39': '2026123102', '1.1.40': '2027010101', '1.1.41': '2027010201', '1.1.42': '2027010202', '1.1.43': '2027010203'}[version]
        assert app_info(app)['CFBundleVersion'] == expected_build and len(info['files']) == 358
        assert hashlib.sha256(raw).hexdigest() == ('d6a5bcad143448bdb14da3a701bf74a6afe7ec61668f8eba514122c70800d948' if version in ('1.1.42', '1.1.43') else '58358aafd4efcbae6bbee0a68254b290cd3501f8816cb5ed63794ab140c7ba4d' if version == '1.1.41' else 'f45587555c38ecf7e3161ef67ffcf86736bdc96cf548d2213386cbe02002d4b8')
    if version == '1.1.37':
        assert app_info(app)['CFBundleVersion'] == '2026123001' and len(info['files']) == 358
        assert hashlib.sha256(raw).hexdigest() == 'b5d48742f21265bff5c76a0bc6ebe5a3d22ee472edc70d66218016e053ff3cc4'
    if version == '1.1.33':
        assert app_info(app)['CFBundleVersion'] == '2026122802' and len(info['files']) == 357
    if version == '1.1.34':
        assert app_info(app)['CFBundleVersion'] == '2026122803' and len(info['files']) == 357
    if version in ('1.1.35', '1.1.36'):
        expected_build = '2026122804' if version == '1.1.35' else '2026122805'
        assert app_info(app)['CFBundleVersion'] == expected_build and len(info['files']) == 358
        assert hashlib.sha256(raw).hexdigest() == 'e573efcc60c98aa21106e7cfcbedaa290878154266b1469c9ed59364cfe062a6'
    if version in ('1.1.4', '1.1.5'):
        assert hashlib.sha256(raw).hexdigest() == 'a0b049b30b0a4af060ad3fba2d7ce914735026125499ba85621b8d10e175ca6c'
    if version in ('1.1.6', '1.1.7', '1.1.8', '1.1.9', '1.1.10'):
        assert hashlib.sha256(raw).hexdigest() == '87eb99dc897a96b4c1d862e38e80397138ae86705fe1313bb603c81f6ba4d3b8'
    if version == '1.1.11':
        assert hashlib.sha256(raw).hexdigest() == '66bd9fa7e9edd8f8a1974cfff676c4b33d10e4f33951e1b53f95438485359954'
    if version in ('1.1.12', '1.1.13', '1.1.14', '1.1.15', '1.1.16', '1.1.17'):
        assert hashlib.sha256(raw).hexdigest() == 'c1c99ef32d37b494ac048349b58557d7c6acec5b9f6e0b5ec25a1351e189ce03'
    if version in ('1.1.24', '1.1.25', '1.1.26', '1.1.27', '1.1.28', '1.1.29', '1.1.30', '1.1.31', '1.1.32', '1.1.33', '1.1.34'):
        assert hashlib.sha256(raw).hexdigest() == '434ae4278ec1f2e8123fe31998aec65c36022b1e215e028640b3eec72de9ef1c'
    cache = (Path.home() / 'Library/Application Support/WehniX Launcher/Shared/ReleaseResources'
             / hashlib.sha256(raw).hexdigest())
    return info['files'], cache


def archive_clone_id(path):
    # macOS getattrlist with ATTR_CMNEXT_CLONEID and FSOPT_ATTR_CMN_EXTENDED.
    class AttrList(ctypes.Structure):
        _fields_ = [('count', ctypes.c_ushort), ('reserved', ctypes.c_ushort)] + [
            (name, ctypes.c_uint32) for name in ('common', 'volume', 'directory', 'file', 'fork')]
    attrs = AttrList(count=5, fork=0x100)
    result = ctypes.create_string_buffer(12)
    assert ctypes.CDLL(None).getattrlist(os.fsencode(path), ctypes.byref(attrs), result, len(result), 0x20) == 0
    return int.from_bytes(result.raw[4:], sys.byteorder)


def launch_and_verify_cache(app):
    entries, cache = catalog(app)
    window_check = Path(__file__).resolve().with_name('check-launch-window.swift')
    arguments = ['swift', str(window_check), str(app), str(cache)]
    if app_info(app)['CFBundleShortVersionString'] in ('1.1.5', '1.1.6', '1.1.7', '1.1.8', '1.1.9', '1.1.10', '1.1.11', '1.1.12', '1.1.13', '1.1.14', '1.1.15', '1.1.16', '1.1.17', '1.1.24', '1.1.25', '1.1.26', '1.1.27', '1.1.28', '1.1.29', '1.1.30', '1.1.31', '1.1.32', '1.1.33', '1.1.34', '1.1.35', '1.1.36', '1.1.37', '1.1.38', '1.1.39', '1.1.40', '1.1.41', '1.1.42', '1.1.43'):
        arguments.append('--require-cache-ready')
    subprocess.run(arguments, check=True)
    assert stat.S_ISDIR(cache.lstat().st_mode), cache
    expected = set()
    for item in entries:
        rel = Path(item['path'])
        assert not rel.is_absolute() and '..' not in rel.parts and len(rel.parts) >= 2, rel
        assert rel not in expected, rel
        expected.add(rel)
        target = cache / rel
        meta = target.lstat()
        assert stat.S_ISREG(meta.st_mode) and stat.S_IMODE(meta.st_mode) == item['mode'], rel
        assert meta.st_size == item['size'] and file_hash(target) == item['sha256'], rel
    actual = set()
    for path in cache.rglob('*'):
        mode = path.lstat().st_mode
        assert stat.S_ISREG(mode) or stat.S_ISDIR(mode), path
        if stat.S_ISREG(mode):
            actual.add(path.relative_to(cache))
    assert expected == actual, 'Unexpected or missing cache contents'
    print(f'Verified {len(entries)} files after launching {app_info(app)["CFBundleShortVersionString"]}.', flush=True)
    return cache


def verify_clean_import(app, version):
    runner = Path(os.environ['RUNNER_TEMP']).resolve()
    assert app == runner / 'Applications/WehniX Launcher.app'
    assert app_info(app)['CFBundleShortVersionString'] == version
    full = app.parent / 'WehniX Launcher 1.1.2.app'
    assert app_info(full)['CFBundleVersion'] == '2026120401'
    _, cache = catalog(app)
    assert not cache.exists(), 'The first, donor-free launch unexpectedly materialized resources'
    assert not cache.parent.exists() or not any(
        path.is_dir() and len(path.name) == 64 for path in cache.parent.iterdir()), 'Unexpected prior cache'
    verified = launch_and_verify_cache(app)
    # This cache was created by this isolated CI scenario. Its absence is
    # asserted again before launching the 1.1.4 upgrade on the same runner.
    assert verified == cache and cache.name == file_hash(app / 'Contents/Resources/ReleaseResourceInheritance.json')
    shutil.rmtree(cache)


def require_cache_only_runtime(app, previous_app):
    # The .17 archive is absent from BOTH compact apps, in both recognized layouts.
    # The test already ejected the full installer and removed its staged copy.
    entries, _ = catalog(app)
    runtime, = [e for e in entries if e['path'] == 'EnginePayloads/wx-wine-11.21.17/runtime.tar.gz']
    assert runtime['source'] == 'previous'
    for donor in [app, previous_app]:
        for rel in [runtime['sourcePath'], runtime['path']]:
            assert not (donor / 'Contents/Resources' / rel).exists(), f'Full donor still reachable in {donor}'
    assert not (Path('/Applications') / app.name).exists()
    assert not any(Path('/Volumes').glob('WehniX Launcher*/WehniX Launcher.app'))
    runner = Path(os.environ['RUNNER_TEMP']).resolve()
    assert not (runner / 'old-mount' / app.name).exists()
    assert not (runner / 'WehniX-Launcher-1.1.2.dmg').exists()
    assert not (app.parent / 'WehniX Launcher 1.1.2.app').exists()
    assert set(app.parent.glob('.WehniX Launcher.app.previous-*.app')) == {previous_app}


def fetch_manifest_for_tag(version, envelope):
    feeds = [FEED]
    # Historical checks can use the published envelope while its signature is current.
    feeds.append(f'{DISTRIBUTION}/v{version}/update-manifest.json')
    for url in feeds:
        download(url, envelope)
        payload = json.loads(base64.b64decode(json.loads(envelope.read_bytes())['payload'], validate=True))
        matches = [r for r in payload['releases'] if r['kind'] == 'app' and r['version'] == version]
        if matches:
            release, = matches
            return payload, release
    raise RuntimeError(f'No published signed app manifest advertises version {version}')


def apply(app, version):
    root = Path(os.environ['RUNNER_TEMP']).resolve()
    assert app == root / 'UpdateTest/WehniX Launcher.app'
    predecessor = {'1.1.3': ('1.1.2', '2026120401'), '1.1.4': ('1.1.3', '2026120403'),
                   '1.1.5': ('1.1.4', '2026120404'), '1.1.6': ('1.1.5', '2026120601'),
                   '1.1.7': ('1.1.6', '2026120602'), '1.1.8': ('1.1.7', '2026121201'),
                   '1.1.9': ('1.1.8', '2026121202'), '1.1.10': ('1.1.9', '2026121301'),
                   '1.1.11': ('1.1.10', '2026121302'), '1.1.12': ('1.1.11', '2026121303'),
                   '1.1.13': ('1.1.12', '2026121304'), '1.1.14': ('1.1.13', '2026121305'),
                   '1.1.15': ('1.1.14', '2026121306'), '1.1.16': ('1.1.15', '2026121307'), '1.1.17': ('1.1.16', '2026121401'),
                   '1.1.25': ('1.1.24', '2026122402'),
                   '1.1.26': ('1.1.25', '2026122501'),
                   '1.1.27': ('1.1.26', '2026122502'),
                   '1.1.28': ('1.1.27', '2026122601'),
                   '1.1.29': ('1.1.28', '2026122602'),
                   '1.1.30': ('1.1.29', '2026122603'),
                   '1.1.31': ('1.1.30', '2026122701'),
                   '1.1.32': ('1.1.31', '2026122702'),
                   '1.1.33': ('1.1.32', '2026122801'),
                   '1.1.34': ('1.1.33', '2026122802'),
                   '1.1.35': ('1.1.34', '2026122803'),
                   '1.1.36': ('1.1.35', '2026122804'),
                   '1.1.37': ('1.1.36', '2026122805'),
                   '1.1.38': ('1.1.37', '2026123001'),
                   '1.1.39': ('1.1.38', '2026123101'),
                   '1.1.40': ('1.1.39', '2026123102'), '1.1.41': ('1.1.40', '2027010101'), '1.1.42': ('1.1.41', '2027010201'), '1.1.43': ('1.1.42', '2027010202')}[version]
    before = app_info(app)
    assert (before['CFBundleShortVersionString'], before['CFBundleVersion']) == predecessor
    previous_cache = None
    if version in ('1.1.4', '1.1.5', '1.1.6', '1.1.7', '1.1.8', '1.1.9', '1.1.10', '1.1.11', '1.1.12', '1.1.13', '1.1.14', '1.1.15', '1.1.16', '1.1.17', '1.1.24', '1.1.25', '1.1.26', '1.1.27', '1.1.28', '1.1.29', '1.1.30', '1.1.31', '1.1.32', '1.1.33', '1.1.34', '1.1.35', '1.1.36', '1.1.37', '1.1.38', '1.1.39', '1.1.40', '1.1.41', '1.1.42', '1.1.43'):
        _, previous_cache = catalog(app)
        # Materialized by the actual published predecessor before its donor was removed.
        assert previous_cache.is_dir(), 'Missing compact predecessor cache'
        if version in ('1.1.5', '1.1.7', '1.1.8', '1.1.9', '1.1.10', '1.1.13', '1.1.14', '1.1.15', '1.1.16', '1.1.17', '1.1.24', '1.1.25', '1.1.26', '1.1.27', '1.1.28', '1.1.29', '1.1.30', '1.1.31', '1.1.32', '1.1.33', '1.1.34', '1.1.35', '1.1.36', '1.1.39', '1.1.40', '1.1.41', '1.1.42', '1.1.43'):
            prior = previous_cache.lstat()
            assert stat.S_ISDIR(prior.st_mode)
            previous_identity = (prior.st_dev, prior.st_ino)
    ticket_dir = root / str(uuid.uuid4())
    ticket_dir.mkdir(mode=0o700)
    envelope, archive, result = [ticket_dir / n for n in ('manifest.json', 'archive', 'apply-result.json')]
    payload, release = fetch_manifest_for_tag(version, envelope)
    if version == '1.1.33':
        assert str(release['build']) == '2026122802'
    if version == '1.1.34':
        assert str(release['build']) == '2026122803'
    if version == '1.1.35':
        assert str(release['build']) == '2026122804'
    if version == '1.1.36':
        assert str(release['build']) == '2026122805'
    if version == '1.1.37':
        assert str(release['build']) == '2026123001'
    if version == '1.1.38':
        assert str(release['build']) == '2026123101'
    if version == '1.1.39':
        assert str(release['build']) == '2026123102'
    if version == '1.1.40':
        assert str(release['build']) == '2027010101'
    if version == '1.1.41':
        assert str(release['build']) == '2027010201'
    if version == '1.1.42':
        assert str(release['build']) == '2027010202'
    if version == '1.1.43':
        assert str(release['build']) == '2027010203'
    assert release['archiveURL'] == f'{FEED.rsplit("/", 1)[0]}/artifacts/v{version}/WehniX-Launcher-{version}.tar.gz'
    download(release['archiveURL'], archive)
    assert archive.stat().st_size == release['archiveBytes']
    with archive.open('rb') as file:
        assert hashlib.file_digest(file, 'sha256').hexdigest() == release['sha256']
    ticket = ticket_dir / 'apply-ticket.json'
    ticket.write_text(json.dumps(dict(release=release, minimumSequence=payload['sequence'],
                                     envelopeURL=envelope.as_uri(), archiveURL=archive.as_uri(), resultURL=result.as_uri())))
    child = os.fork()
    if child == 0:
        try:
            helper = subprocess.Popen([str(app/'Contents/Helpers/SecureUpdateHelper'),
                                       '--apply-after-exit', str(ticket), str(os.getpid())])
            wait_result(result, {'ready'}, 60, helper)
            if helper.poll() is not None:
                raise RuntimeError('Updater exited during staging')
        except BaseException as exc:
            print(exc, file=sys.stderr, flush=True)
            os._exit(1)
        os._exit(0)
    assert os.waitpid(child, 0)[1] == 0
    receipt = wait_result(result, {'installed'}, 180)
    backup = Path(receipt['previousApp'])
    assert backup.parent == app.parent and backup.name.startswith('.WehniX Launcher.app.previous-')
    assert app_info(backup)['CFBundleVersion'] == predecessor[1]
    installed = app_info(app)
    assert (installed['CFBundleShortVersionString'], installed['CFBundleVersion']) == (version, str(release['build']))
    subprocess.run(['codesign', '--verify', '--deep', '--strict', '--all-architectures', str(app)], check=True)
    if previous_cache is not None:
        require_cache_only_runtime(app, backup)
        _, new_cache = catalog(app)
        if version in ('1.1.4', '1.1.6', '1.1.11', '1.1.12', '1.1.35', '1.1.37', '1.1.38', '1.1.41', '1.1.42'):
            assert new_cache != previous_cache and not new_cache.exists()
        else:
            assert new_cache == previous_cache and new_cache.is_dir()
            current = new_cache.lstat()
            assert (current.st_dev, current.st_ino) == previous_identity, 'Cache replaced while applying the update'
    verified = launch_and_verify_cache(app)
    if version in ('1.1.37', '1.1.38'):
        old = {row['path']: row for row in catalog(backup)[0]}
        new = {row['path']: row for row in catalog(app)[0]}
        assert old.keys() == new.keys()
        changed = {path for path in old if old[path] != new[path]}
        expected = {'SteamContentHelper/SteamContentHelper.dll'}
        if version == '1.1.37':
            expected.update({'DirectStoreHelper/runtime-manifest.json', 'DirectStoreHelper/store-helper.pyz'})
        assert changed == expected, changed
        for path in changed:
            assert new[path]['source'] == 'bundle'
            assert file_hash(verified / path) == file_hash(app / 'Contents/Resources' / path)
            assert old[path]['sha256'] != new[path]['sha256']
    if version in ('1.1.5', '1.1.7', '1.1.8', '1.1.9', '1.1.10', '1.1.13', '1.1.14', '1.1.15', '1.1.16', '1.1.17', '1.1.24', '1.1.25', '1.1.26', '1.1.27', '1.1.28', '1.1.29', '1.1.30', '1.1.31', '1.1.32', '1.1.33', '1.1.34', '1.1.36', '1.1.39', '1.1.40', '1.1.43'):
        current = verified.lstat()
        assert (current.st_dev, current.st_ino) == previous_identity, 'The new launcher replaced the verified predecessor cache'
        assert {p for p in verified.parent.iterdir() if p.is_dir()} == {verified}
    if version in ('1.1.11', '1.1.12'):
        helper = Path('SteamContentHelper/SteamContentHelper.dll')
        assert file_hash(verified / helper) == file_hash(app / 'Contents/Resources' / helper)
        assert file_hash(previous_cache / helper) != file_hash(verified / helper)
    if version in ('1.1.6', '1.1.11', '1.1.12'):
        archive = Path('EnginePayloads/wx-wine-11.21.17/runtime.tar.gz')
        old, new = previous_cache / archive, verified / archive
        assert old.stat().st_ino != new.stat().st_ino
        assert 0 < archive_clone_id(old) == archive_clone_id(new), 'Expected shared APFS archive data'
    print(f"Installed {version} ({release['build']}) from its published feed using the {predecessor[0]} helper.")


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] in ('--verify-clean-import-1.1.4', '--verify-clean-import-1.1.5', '--verify-clean-import-1.1.6', '--verify-clean-import-1.1.7', '--verify-clean-import-1.1.8', '--verify-clean-import-1.1.9', '--verify-clean-import-1.1.10', '--verify-clean-import-1.1.11', '--verify-clean-import-1.1.12', '--verify-clean-import-1.1.13', '--verify-clean-import-1.1.14', '--verify-clean-import-1.1.15', '--verify-clean-import-1.1.16', '--verify-clean-import-1.1.17', '--verify-clean-import-1.1.25', '--verify-clean-import-1.1.26', '--verify-clean-import-1.1.27', '--verify-clean-import-1.1.28', '--verify-clean-import-1.1.29', '--verify-clean-import-1.1.30', '--verify-clean-import-1.1.31', '--verify-clean-import-1.1.32', '--verify-clean-import-1.1.33', '--verify-clean-import-1.1.34', '--verify-clean-import-1.1.35', '--verify-clean-import-1.1.36', '--verify-clean-import-1.1.37', '--verify-clean-import-1.1.38', '--verify-clean-import-1.1.39', '--verify-clean-import-1.1.40', '--verify-clean-import-1.1.41', '--verify-clean-import-1.1.42', '--verify-clean-import-1.1.43'):
        verify_clean_import(Path(sys.argv[2]).resolve(), sys.argv[1].removeprefix('--verify-clean-import-'))
    elif len(sys.argv) == 3 and sys.argv[1] in ('--verify-materialized-1.1.3', '--verify-materialized-1.1.4', '--verify-materialized-1.1.5', '--verify-materialized-1.1.6', '--verify-materialized-1.1.7', '--verify-materialized-1.1.8', '--verify-materialized-1.1.9', '--verify-materialized-1.1.10', '--verify-materialized-1.1.11', '--verify-materialized-1.1.12', '--verify-materialized-1.1.13', '--verify-materialized-1.1.14', '--verify-materialized-1.1.15', '--verify-materialized-1.1.16', '--verify-materialized-1.1.24', '--verify-materialized-1.1.25', '--verify-materialized-1.1.26', '--verify-materialized-1.1.27', '--verify-materialized-1.1.28', '--verify-materialized-1.1.29', '--verify-materialized-1.1.30', '--verify-materialized-1.1.31', '--verify-materialized-1.1.32', '--verify-materialized-1.1.33', '--verify-materialized-1.1.34', '--verify-materialized-1.1.35', '--verify-materialized-1.1.36', '--verify-materialized-1.1.37', '--verify-materialized-1.1.38', '--verify-materialized-1.1.39', '--verify-materialized-1.1.40', '--verify-materialized-1.1.41', '--verify-materialized-1.1.42', '--verify-materialized-1.1.43'):
        app = Path(sys.argv[2]).resolve()
        assert app == Path(os.environ['RUNNER_TEMP']).resolve() / 'UpdateTest/WehniX Launcher.app'
        version = sys.argv[1].removeprefix('--verify-materialized-')
        assert app_info(app)['CFBundleVersion'] == {'1.1.3': '2026120403', '1.1.4': '2026120404', '1.1.5': '2026120601', '1.1.6': '2026120602', '1.1.7': '2026121201', '1.1.8': '2026121202', '1.1.9': '2026121301', '1.1.10': '2026121302', '1.1.11': '2026121303', '1.1.12': '2026121304', '1.1.13': '2026121305', '1.1.14': '2026121306', '1.1.15': '2026121307', '1.1.16': '2026121401', '1.1.24': '2026122402', '1.1.25': '2026122501', '1.1.26': '2026122502', '1.1.27': '2026122601', '1.1.28': '2026122602', '1.1.29': '2026122603', '1.1.30': '2026122701', '1.1.31': '2026122702', '1.1.32': '2026122801', '1.1.33': '2026122802', '1.1.34': '2026122803', '1.1.35': '2026122804', '1.1.36': '2026122805', '1.1.37': '2026123001', '1.1.38': '2026123101', '1.1.39': '2026123102', '1.1.40': '2027010101', '1.1.41': '2027010201', '1.1.42': '2027010202', '1.1.43': '2027010203'}[version]
        assert not catalog(app)[1].exists(), 'Runner already has the predecessor cache'
        launch_and_verify_cache(app)
    else:
        apply(Path(sys.argv[1]).resolve(), sys.argv[2])
