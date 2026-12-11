# Migrating to `sekai.py` / `sekai_py`

This is a practical playbook for converting a discord.py-based project (or this
library checkout) to the **`sekai_py` import namespace** and the **`sekai.py`
entrypoint**. It is written so both humans and AI agents can follow it
mechanically.

This repository has already been migrated; use it as the reference result.

## 0. What changed

| Before | After |
|---|---|
| `import discord` | `import sekai_py` |
| `from discord.ext import commands` | `from sekai_py.ext import commands` |
| `discord.Client`, `discord.Intents`, etc. | `sekai_py.Client`, `sekai_py.Intents`, etc. |
| Bot entrypoint usually `bot.py` | `sekai.py` |
| CLI `python -m discord ...` | `python -m sekai_py ...` |
| `newbot` generates `bot.py` | `newbot` generates `sekai.py` |
| NodeLink client import | `from sekai_py.nodelink import NodeLink` |

**Kept intentionally:** the distribution metadata name is still `discord.py`
(`[project] name` in `pyproject.toml` and
`importlib.metadata.version('discord.py')`). Do not change it unless you also
rename the distribution and update install docs/badges.

There is **no** `discord` compatibility shim, so every import must be rewritten.

## 1. Migrate a bot project

Before:

```python
# bot.py
import discord
from discord.ext import commands

intents = discord.Intents.default()
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.command()
async def ping(ctx):
    await ctx.send('pong')

bot.run('TOKEN')
```

After (file renamed to `sekai.py`):

```python
# sekai.py
import sekai_py
from sekai_py.ext import commands

intents = sekai_py.Intents.default()
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.command()
async def ping(ctx):
    await ctx.send('pong')

bot.run('TOKEN')
```

Apply the same replacement in every cog, extension, utility module and test.

## 2. Mechanical rewrite (safe)

Run from the root of the project. It rewrites the standalone word `discord`
while protecting URLs, domains and the distribution name `discord.py`.

```python
import os
import re

root = '.'                       # project root
skip_dirs = {'.git', '__pycache__', '.mypy_cache', 'build', 'dist'}
url_re = re.compile(r'https?://[^\s<>"\')\]}]+')
domain_re = re.compile(r'\bdiscord\.(?:com|gg|dev|app|py)\b')
token_re = re.compile(r'\bdiscord\b')

changed = []
for dirpath, dirnames, filenames in os.walk(root):
    dirnames[:] = [d for d in dirnames if d not in skip_dirs]
    for name in filenames:
        path = os.path.join(dirpath, name)
        with open(path, 'rb') as fp:
            raw = fp.read()
        if b'\x00' in raw:       # skip binaries
            continue
        try:
            text = raw.decode('utf-8')
        except UnicodeDecodeError:
            continue

        protected = []

        def protect(match):
            protected.append(match.group(0))
            return f'\x01{len(protected) - 1}\x02'

        masked = url_re.sub(protect, text)
        masked = domain_re.sub(protect, masked)
        updated = token_re.sub('sekai_py', masked)
        for i, original in enumerate(protected):
            updated = updated.replace(f'\x01{i}\x02', original)

        if updated != text:
            with open(path, 'wb') as fp:
                fp.write(updated.encode('utf-8'))
            changed.append(path)

print(f'updated {len(changed)} files')
```

Use `git mv` for directory/file renames so history is preserved:

```bash
git mv discord sekai_py
git mv bot.py sekai.py
```

## 3. Non-Python files to check

| File | Change |
|---|---|
| `pyproject.toml` | `[tool.setuptools] packages`, `[tool.pyright] include`, coverage paths → `sekai_py` |
| `setup.py` | `open('sekai_py/__init__.py')` |
| `MANIFEST.in` | `include sekai_py/bin/*`, `include sekai_py/py.typed` |
| `Dockerfile` / `docker-compose.yml` | `CMD ["python", "sekai.py"]` |
| `systemd` unit | `ExecStart=.../python .../sekai.py` |
| `Procfile` | `worker: python sekai.py` |
| CI workflow | `--cov=sekai_py` |
| `docs/conf.py` | `automodule` targets, `resource_links` keys, favicon/logo paths |
| Sphinx JS/HTML templates | namespace prefixes in search/genindex scripts |
| README / docs code samples | imports and run commands |

Keep a thin `sekai_py/__main__.py` shim so the old CLI invocation style still
works under the new name:

```python
from .sekai import main

if __name__ == '__main__':
    main()
```

The CLI is now `python -m sekai_py` with `newbot`, `newcog` and `nodelink`
subcommands.

## 4. Do NOT rewrite these

- URLs and domains: `https://discord.com`, `https://discord.gg`,
  `github.com/Rapptz/discord.py`, PyPI/shields badge URLs.
- The distribution name in `pyproject.toml` and
  `importlib.metadata.version('discord.py')`.
- Brand text `Discord` / `discord.py` in prose, changelogs and badges.
- Sphinx anchors and filenames such as `discord_api_models`,
  `discord_ui_kit`, `discord_create_app_button.png`, `discord_py_logo.ico`.
- Internal attribute names like `_discord_parsers`, `__discord_ui_view__`,
  `discord_hash`.
- The CSS selector `section#welcome-to-discord-py` (it is derived from an
  unchanged RST heading).

## 5. Length-sensitive gotchas

The new namespace is longer (`sekai_py` = 8 chars vs `discord` = 7). Check for
hard-coded offsets:

- `docs/_templates/genindex.html`: `key.substr(12)` → `key.substr(13)` because
  `sekai_py.ext.` is 13 characters.
- Any regex or slice that assumes the old prefix length.

## 6. Verify

```bash
python3 -m compileall -q sekai_py examples tests
python3 -c "import sekai_py; from sekai_py.ext import commands; print(sekai_py.__version__)"
python3 -m sekai_py --help
python3 -m sekai_py newbot DemoBot /tmp/demo
grep -rIn --exclude-dir=.git -E 'import discord([^A-Za-z_]|$)|from discord([^A-Za-z_]|$)' .
git diff --check
```

The last `grep` must return nothing.

Directly importing `sekai_py.types.*` stub modules in arbitrary order can fail
with a circular-import error; this is pre-existing upstream behaviour, not a
migration bug. Importing `sekai_py` itself works normally.
