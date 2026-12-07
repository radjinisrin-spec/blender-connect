"""Declare le serveur Blender officiel dans ~/.claude.json (Claude Code en terminal ou VS Code), sans toucher au reste.
Inutile si le connecteur Blender de l'application de bureau Claude est installe."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_info as b
from find_uvx import find_uvx

NAME = "Blender"
SPEC = "git+https://projects.blender.org/lab/blender_mcp.git@v1.0.3#subdirectory=mcp"


def main():
    existing = b.cli_server()
    if existing:
        sys.exit(f"Un serveur Blender est deja declare ('{existing}') : rien n'a ete change.")
    uvx = find_uvx()
    if not uvx:
        sys.exit("uvx introuvable : installer uv d'abord (etape 2B).")
    if not shutil.which("git"):
        sys.exit("git introuvable : l'installer d'abord (etape 2B).")

    entry = {"type": "stdio", "command": uvx, "args": ["--from", SPEC, "blender-mcp"]}
    found = b.find_blenders()
    if found:
        entry["env"] = {"BLENDER_PATH": found[0][1]}

    cfg = Path.home() / ".claude.json"
    data = {}
    if cfg.exists():
        backup = cfg.with_name(".claude.json.bak-blender")
        if not backup.exists():
            shutil.copy2(cfg, backup)
            print(f"Sauvegarde : {backup}")
        data = json.loads(cfg.read_text(encoding="utf-8"))
    data.setdefault("mcpServers", {})[NAME] = entry
    tmp = cfg.with_name(".claude.json.tmp-blender")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(cfg)
    print(f"'{NAME}' ajoute dans {cfg}. Ouvrir une nouvelle conversation Claude pour le charger.")


if __name__ == "__main__":
    main()
