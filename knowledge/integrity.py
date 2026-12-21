"""Integridade: compara a base com um inventário SHA-256 inicial.

Formato do inventário: linhas ``<sha256>  <caminho>`` (formato do
``sha256sum``), caminhos relativos à raiz do projeto
(ex.: ``knowledge_base/livro.md``) ou à própria base.
O relatório lista íntegros/novos/ausentes/alterados e NUNCA apaga,
restaura ou altera arquivo algum — decisão é sempre humana.
"""

from __future__ import annotations

import re
from pathlib import Path

from .extractors import scan_all_files
from .indexer import DEFAULT_INVENTORY_PATH, resolve_paths
from .metadata import sha256_file

_RE_LINHA = re.compile(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$")


def parse_inventory(inventory_path) -> dict[str, str]:
    """Lê o inventário e devolve ``{caminho_posix: sha256}``."""
    resultado: dict[str, str] = {}
    texto = Path(inventory_path).read_text(encoding="utf-8", errors="replace")
    for linha in texto.splitlines():
        m = _RE_LINHA.match(linha.strip())
        if m:
            resultado[m.group(2).replace("\\", "/")] = m.group(1).lower()
    return resultado


def _relativo_a_base(caminho_inventario: str, base: Path) -> str | None:
    """Converte caminho do inventário para relativo à base, se pertencer."""
    nome_base = base.name
    if caminho_inventario == nome_base:
        return None
    prefixo = f"{nome_base}/"
    if caminho_inventario.startswith(prefixo):
        return caminho_inventario[len(prefixo):]
    # Caminho já relativo à base (sem o prefixo do diretório).
    return caminho_inventario


def integrity_report(base_dir=None, inventory_path=None) -> dict:
    """Compara a base atual com o inventário SHA-256.

    Retorno: ``integro`` (bool), ``ok``, ``novos``, ``ausentes``,
    ``alterados`` (com checksum esperado/atual), ``total_inventario``,
    ``total_atual``, ``base_dir`` e ``inventory_path``.
    Inventário inexistente levanta ``FileNotFoundError`` (erro explícito,
    nada é presumido íntegro sem inventário).
    """
    base, _indice = resolve_paths(base_dir, None)
    inventario_path = (
        Path(inventory_path) if inventory_path is not None
        else DEFAULT_INVENTORY_PATH
    )
    if not inventario_path.is_file():
        raise FileNotFoundError(f"inventário não encontrado: {inventario_path}")
    esperado_bruto = parse_inventory(inventario_path)
    esperado: dict[str, str] = {}
    for caminho_inv, checksum in esperado_bruto.items():
        rel = _relativo_a_base(caminho_inv, base)
        if rel:
            esperado[rel] = checksum

    atual: dict[str, str] = {}
    for caminho in scan_all_files(base):
        rel = caminho.relative_to(base).as_posix()
        atual[rel] = sha256_file(caminho)

    ok, alterados = [], []
    for rel, checksum in sorted(esperado.items()):
        if rel not in atual:
            continue
        if atual[rel] == checksum:
            ok.append(rel)
        else:
            alterados.append({
                "arquivo": rel,
                "checksum_esperado": checksum,
                "checksum_atual": atual[rel],
            })
    ausentes = sorted(set(esperado) - set(atual))
    novos = sorted(set(atual) - set(esperado))
    return {
        "base_dir": str(base),
        "inventory_path": str(inventario_path),
        "integro": not (ausentes or alterados),
        "ok": ok,
        "novos": novos,
        "ausentes": ausentes,
        "alterados": alterados,
        "total_inventario": len(esperado),
        "total_atual": len(atual),
    }
