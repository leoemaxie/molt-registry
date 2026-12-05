# Molt plugin registry

The official plugin registry for [Molt](https://github.com/leoemaxie/molt), the tool that moves a developer environment to a new computer, across Windows, macOS and Linux.

Molt reads this repository directly. `molt plugins search` and `molt plugins install` use it by default:

```sh
molt plugins search ruby
molt plugins install ruby
```

## What is here

| Path | What it is |
| --- | --- |
| `index.json` | Every plugin version, with the SHA-256 of each file (`molt.registry.v1`) |
| `index.json.sig` | Ed25519 signature of `index.json` by the official key |
| `molt-official.pub` | The official public key. Molt ships with it, so you do not need to add it |
| `plugins/NAME/VERSION/` | The plugin files. Old versions stay, so `molt plugins install NAME@VERSION` keeps working |
| `sources/` | Plugins contributed here, before they are built into the index |

## Trust

Molt installs from a registry only when `index.json` is signed by a key it trusts, and checks every downloaded file against the SHA-256 in the index. A plugin whose file later changes on disk is not loaded. See [Trust](https://github.com/leoemaxie/molt/blob/main/docs/PLUGINS.md#trust).

Check this repository yourself:

```sh
pip install cryptography
python3 scripts/check.py --require-signature
```

## Contributing a plugin

You can add support for a language, tool or package manager without changing Molt. Most plugins are one TOML file. See [CONTRIBUTING.md](CONTRIBUTING.md).
