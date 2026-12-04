"""Exercise the published 1.1.2 helper in a disposable installation on a CI Mac."""
import base64
import hashlib
import json
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import time
import uuid

FEED = 'https://wehnix-launcher.wehnit-studios.workers.dev/updates/beta.json'


def download(url, path):
    subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location', '--retry', '3',
                    '--max-time', '420', '--output', str(path), url], check=True)


def wait_result(path, states, seconds):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if path.exists():
            result = json.loads(path.read_bytes())
            if result.get('status') in states:
                return result
            if result.get('status') == 'failed':
                raise RuntimeError(result.get('message', 'Installation failed'))
        time.sleep(0.25)
    raise TimeoutError(f'Waiting for {states}')


def apply(app, version):
    root = Path(os.environ['RUNNER_TEMP']).resolve()
    assert app == root / 'UpdateTest/WehniX Launcher.app'
    assert plistlib.loads((app/'Contents/Info.plist').read_bytes())['CFBundleVersion'] == '2026120401'
    ticket_dir = root / str(uuid.uuid4())
    ticket_dir.mkdir(mode=0o700)
    envelope, archive, result = [ticket_dir / n for n in ('manifest.json', 'archive', 'apply-result.json')]
    download(FEED, envelope)
    payload = json.loads(base64.b64decode(json.loads(envelope.read_bytes())['payload'], validate=True))
    release, = [r for r in payload['releases'] if r['kind'] == 'app' and r['version'] == version]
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
            wait_result(result, {'ready'}, 60)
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
    assert plistlib.loads((backup/'Contents/Info.plist').read_bytes())['CFBundleVersion'] == '2026120401'
    assert plistlib.loads((app/'Contents/Info.plist').read_bytes())['CFBundleVersion'] == str(release['build'])
    print(f"Installed {version} ({release['build']}) from its published feed using the 1.1.2 helper.")


if __name__ == '__main__':
    apply(Path(sys.argv[1]).resolve(), sys.argv[2])
