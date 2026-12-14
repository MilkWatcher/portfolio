#!/usr/bin/env python3
"""Pack the build source into an encrypted bundle, or unpack it.

  TEAM_PW=... python3 bundle.py pack   <src dir> <out.enc>
  TEAM_PW=... python3 bundle.py unpack <in.enc>  <src dir>

The bundle (tar.gz of src/, minus build output) is AES-256-GCM encrypted with a key
from the page password (PBKDF2-SHA256, 310,000 rounds), the same scheme as the pages.
It lets the GitHub import workflow rebuild the site without the readable source or
data ever being committed. Layout: salt(16) | iv(12) | ciphertext.
"""
import io, os, sys, tarfile
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROUNDS = 310000
SKIP = {'build', '__pycache__'}


def key(pw, salt):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ROUNDS).derive(pw.encode())


def pack(src, out, pw):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as t:
        t.add(src, arcname='src', filter=lambda i: None if set(i.name.split('/')) & SKIP or i.name.endswith('_stage1.json') else i)
    salt, iv = os.urandom(16), os.urandom(12)
    open(out, 'wb').write(salt + iv + AESGCM(key(pw, salt)).encrypt(iv, buf.getvalue(), None))


def unpack(enc, dst, pw):
    raw = open(enc, 'rb').read()
    data = AESGCM(key(pw, raw[:16])).decrypt(raw[16:28], raw[28:], None)
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as t:
        root = os.path.abspath(dst)
        for m in t.getmembers():  # only plain files/dirs, only inside dst
            if not (m.isfile() or m.isdir()):
                sys.exit(f'refusing {m.name}')
            target = os.path.abspath(os.path.join(os.path.dirname(root), m.name))
            if not target.startswith(root):
                sys.exit(f'refusing {m.name}')
        t.extractall(os.path.dirname(root), filter='data')


if __name__ == '__main__':
    pw = os.environ.get('TEAM_PW')
    if not pw or len(sys.argv) != 4 or sys.argv[1] not in ('pack', 'unpack'):
        sys.exit(__doc__)
    (pack if sys.argv[1] == 'pack' else unpack)(sys.argv[2], sys.argv[3], pw.strip().lower())
