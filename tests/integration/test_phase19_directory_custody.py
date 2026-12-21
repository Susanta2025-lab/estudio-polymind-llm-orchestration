"""Opt-in local Docker file/directory binds using synthetic markers only.

No production path, credential, network, VM or application image is used.
This verifies Docker bind readability, not credential or Azure acceptance.
"""
import json
import os
import subprocess
from uuid import uuid4

import pytest


@pytest.mark.skipif(os.environ.get('POLYMIND_CUSTODY_FIXTURE') != 'local-docker',
                    reason='explicit isolated local Docker custody fixture required')
def test_final_0700_host_parent_preserves_application_bind_readability(tmp_path):
    client = tmp_path / 'empty-client'
    client.mkdir(mode=0o700)
    shared = tmp_path / 'synthetic-host'
    shared.mkdir(mode=0o700)
    image = 'polymind@sha256:26853b3442518a1e90a41d6382c58737ebb1cbef2bbcc2e9eb96ccb6e1f531fd'
    token = 'polymind-b03-custody-' + uuid4().hex
    prefix = ['/usr/bin/docker', '--host=unix:///var/run/docker.sock', '--config', str(client)]

    def docker(*args):
        result = subprocess.run(prefix + list(args), capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, 'isolated custody Docker command failed'
        return result.stdout.strip()

    assert docker('info', '--format', '{{.Name}}') == 'docker-desktop'
    assert docker('image', 'inspect', '--format', '{{.Id}}', image) == image.split('@')[1]
    created = False
    try:
        assert docker('volume', 'create', '--label', 'polymind.custody=' + token, token) == token
        created = True
        prepare = '''import os
from pathlib import Path
b=Path('/host/polymind');b.mkdir(mode=0o710);os.chown(b,0,10001)
s=b/'secrets';s.mkdir(mode=0o710);os.chown(s,0,10001)
f=s/'synthetic';f.write_bytes(b'synthetic-marker');f.chmod(0o600);os.chown(f,10001,10001)
a=b/'execution-authority';a.mkdir(mode=0o700)
t=a/'synthetic';t.write_bytes(b'synthetic-trust-marker');t.chmod(0o600);os.chown(t,10001,10001)
os.chown(a,10001,10001)
assert b.stat().st_mode & 0o777 == 0o710
b.chmod(0o700)
assert b.stat().st_uid == 0 and b.stat().st_gid == 10001 and b.stat().st_mode & 0o777 == 0o700
Path('/proof/synthetic-receipt').write_bytes(b'custody-finalized')
print('finalized')
'''
        common = ['--rm', '--pull=never', '--network=none', '--read-only',
                  '--security-opt=no-new-privileges:true', '--cap-drop=ALL']
        assert docker('run', *common, '--user=0:0', '--cap-add=CHOWN', '--cap-add=DAC_OVERRIDE',
                      '--mount', f'type=volume,source={token},target=/proof',
                      '--mount', f'type=bind,source={shared},target=/host',
                      '--entrypoint=/usr/bin/python3', image, '-I', '-B', '-c', prepare) == 'finalized'
        volume = json.loads(docker('volume', 'inspect', token))[0]
        assert volume['Name'] == token and volume['Labels']['polymind.custody'] == token
        # Docker Desktop's internal volume Mountpoint is not a host-share path.
        # Bind the ordinary synthetic host paths used by real external mounts.
        assert (shared / 'polymind').stat().st_uid == 0
        assert (shared / 'polymind').stat().st_mode & 0o777 == 0o700
        check = '''import os
from pathlib import Path
assert os.geteuid()==os.getegid()==10001
f=Path('/run/secrets/synthetic');assert f.read_bytes()==b'synthetic-marker'
assert f.stat().st_uid==10001 and f.stat().st_mode & 0o777==0o600
a=Path('/run/secrets/execution-authority');assert a.stat().st_mode & 0o777==0o700
assert (a/'synthetic').read_bytes()==b'synthetic-trust-marker'
print('binds-readable')
'''
        assert docker('run', *common, '--user=10001:10001',
                      '--mount', f'type=bind,source={shared}/polymind/secrets/synthetic,target=/run/secrets/synthetic,readonly',
                      '--mount', f'type=bind,source={shared}/polymind/execution-authority,target=/run/secrets/execution-authority,readonly',
                      '--entrypoint=/usr/bin/python3', image, '-I', '-B', '-c', check) == 'binds-readable'
    finally:
        if created:
            cleanup = '''from pathlib import Path
import shutil
p=Path('/host/polymind')
if p.exists(): shutil.rmtree(p)
'''
            docker('run', '--rm', '--pull=never', '--network=none', '--read-only',
                   '--user=0:0', '--cap-drop=ALL', '--cap-add=DAC_OVERRIDE',
                   '--security-opt=no-new-privileges:true',
                   '--mount', f'type=bind,source={shared},target=/host',
                   '--entrypoint=/usr/bin/python3', image, '-I', '-B', '-c', cleanup)
            assert docker('volume', 'rm', token) == token
            assert list(shared.iterdir()) == []
