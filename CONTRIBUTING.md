# Contributing a plugin

A plugin tells Molt how to find a tool on the old computer and how to set it up on the new one. It never changes a machine itself: it proposes steps, and Molt shows them to the person before running anything.

## 1. Write the plugin

Most plugins are a single declarative TOML file. Put it in `sources/NAME.toml`:

```toml
api = 1
name = "deno"
version = "0.1.0"
description = "Deno runtime"
homepage = "https://deno.com"

[detect]
any_command = ["deno"]

[[collect]]
kind = "runtime"
name = "deno"
command = ["deno", "--version"]
pattern = 'deno (?P<version>\d+\.\d+\.\d+)'

[install.runtime]
command = ["mise", "use", "--global", "deno@{version}"]
requires = ["mise"]
provides = ["deno"]
exact_version = true
```

The full format, including shares (caches copied over the local network) and the `prepare` step, is in [docs/PLUGINS.md](https://github.com/leoemaxie/molt/blob/main/docs/PLUGINS.md). A new package manager also gets a column in the package catalog; see [docs/PLATFORMS.md](https://github.com/leoemaxie/molt/blob/main/docs/PLATFORMS.md).

Rules:

- Collect only what a person chose to install, not dependencies.
- Never collect secrets. Declarative plugins cannot collect files at all.
- Pick commands that work without a terminal and never prompt.

## 2. Add a fixture

A fixture is a fake machine: what each command prints, and the items and install commands you expect. Put it in `sources/fixtures/NAME.fixture.toml`:

```toml
plugin = "deno"
name = "deno installed"
os = "linux"

[[command]]
line = "deno --version"
stdout = "deno 2.1.4 (stable, release, x86_64-unknown-linux-gnu)\n"

[expect]
detected = true
exact = true
[[expect.item]]
id = "runtime:deno:deno"
version = "2.1.4"

[[plan]]
kind = "runtime"
name = "deno"
version = "2.1.4"
command = ["mise", "use", "--global", "deno@2.1.4"]
```

## 3. Test it

```sh
molt plugins test sources/deno.toml --fixtures sources/fixtures   # the fake machine
molt plugins test sources/deno.toml                               # your real machine
python3 scripts/check.py                                          # this repository
```

## 4. Open a pull request

CI checks the repository. A maintainer then builds your plugin into `index.json` and signs it:

```sh
molt registry build sources -out . -name molt-official
molt registry sign . -key molt-official.key
```

Published versions are never changed. To fix a plugin, raise its `version` and open another pull request.
