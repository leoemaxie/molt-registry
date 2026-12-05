#!/usr/bin/env python3
"""Check this registry the way Molt reads it.

- index.json parses, uses schema molt.registry.v1, and lists each
  name@version once with a known kind and at least one artifact;
- every artifact in this repository exists and matches its SHA-256;
- index.json.sig, when present, is a valid Ed25519 signature of index.json
  by a key in molt-official.pub (needs the "cryptography" package);
- every plugin source in sources/ has a fixture.

Usage: python3 scripts/check.py [--require-signature]
"""

import base64
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = {"declarative", "exec"}
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
problems = []


def problem(msg):
    problems.append(msg)
    print("problem:", msg)


def check_index():
    with open(os.path.join(ROOT, "index.json"), "rb") as f:
        raw = f.read()
    idx = json.loads(raw)
    if idx.get("schema") != "molt.registry.v1":
        problem("index.json: schema must be molt.registry.v1")
    seen = set()
    for p in idx.get("plugins", []):
        key = "%s@%s" % (p.get("name"), p.get("version"))
        if not p.get("name") or not p.get("version"):
            problem("plugin without name or version")
        elif not NAME.match(p["name"]):
            problem("%s: name must be lowercase letters, digits and hyphens" % key)
        if key in seen:
            problem("%s listed twice" % key)
        seen.add(key)
        if p.get("kind") not in KINDS:
            problem("%s: unknown kind %r" % (key, p.get("kind")))
        arts = p.get("artifacts") or []
        if not arts:
            problem("%s: no artifacts" % key)
        for a in arts:
            path, want = a.get("path", ""), a.get("sha256", "")
            if len(want) != 64:
                problem("%s: artifact without sha256" % key)
                continue
            if path.startswith("https://"):
                continue
            if path.startswith("/") or ".." in path.split("/") or "://" in path:
                problem("%s: artifact path %r leaves the registry" % (key, path))
                continue
            full = os.path.join(ROOT, *path.split("/"))
            if not os.path.isfile(full):
                problem("%s: %s is missing" % (key, path))
                continue
            with open(full, "rb") as f:
                got = hashlib.sha256(f.read()).hexdigest()
            if got != want:
                problem("%s: %s does not match its sha256" % (key, path))
    print("index.json: %d plugin versions" % len(seen))
    return raw


def check_signature(raw, required):
    sig_path = os.path.join(ROOT, "index.json.sig")
    if not os.path.exists(sig_path):
        if required:
            problem("index.json.sig is missing")
        else:
            print("index.json.sig: not signed yet")
        return
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        from cryptography.exceptions import InvalidSignature
    except ImportError:
        problem("install the cryptography package to verify index.json.sig")
        return
    with open(sig_path) as f:
        fields = f.read().split()
    if len(fields) != 3 or fields[0] != "molt-sig-v1":
        problem("index.json.sig is malformed")
        return
    key_id, sig = fields[1], base64.b64decode(fields[2])
    keys = {}
    pub_path = os.path.join(ROOT, "molt-official.pub")
    if os.path.exists(pub_path):
        with open(pub_path) as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2 and parts[0] == "molt-ed25519":
                    pub = base64.b64decode(parts[1])
                    keys[hashlib.sha256(pub).hexdigest()[:16]] = pub
    if key_id not in keys:
        problem("index.json.sig is signed by key %s, which molt-official.pub does not hold" % key_id)
        return
    try:
        Ed25519PublicKey.from_public_bytes(keys[key_id]).verify(sig, raw)
    except InvalidSignature:
        problem("index.json.sig does not match index.json")
        return
    print("index.json.sig: valid, key %s" % key_id)


def check_sources():
    src = os.path.join(ROOT, "sources")
    if not os.path.isdir(src):
        return
    for name in sorted(os.listdir(src)):
        if not name.endswith(".toml"):
            continue
        plugin = name[: -len(".toml")]
        if not os.path.exists(os.path.join(src, "fixtures", plugin + ".fixture.toml")):
            problem("sources/%s has no fixture in sources/fixtures/%s.fixture.toml" % (name, plugin))


def main():
    raw = check_index()
    check_signature(raw, "--require-signature" in sys.argv)
    check_sources()
    if problems:
        print("%d problem(s)" % len(problems))
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
