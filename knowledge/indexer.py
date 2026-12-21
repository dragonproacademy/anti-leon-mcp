"""Índice SQLite (FTS5 quando disponível) da biblioteca.

- Padrões: base ``<projeto>/knowledge_base`` e índice
  ``<projeto>/cache/knowledge_index/library.sqlite3``.
- Incremental: arquivo com mesmo checksum/tamanho/mtime não é reextraído.
- Reconstrução (``rebuild=True``) apaga só as tabelas do índice; nenhum
  arquivo da biblioteca é tocado, nunca.
- Sem FTS5 no SQLite, o índice guarda o texto normalizado e a busca cai
  para varredura textual (LIKE) — mesmo resultado, mais lento.
- Importar este módulo não indexa nada; indexação só via ``build_index``.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from .extractors import extract_file, scan_library
from .metadata import load_index_metadata, normalize_text, sha256_file

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASE_DIR = _PROJECT_ROOT / "knowledge_base"
DEFAULT_INDEX_PATH = _PROJECT_ROOT / "cache" / "knowledge_index" / "library.sqlite3"
DEFAULT_INVENTORY_PATH = _PROJECT_ROOT / "cache" / "inventario_inicial.sha256"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (chave TEXT PRIMARY KEY, valor TEXT);
CREATE TABLE IF NOT EXISTS documents (
    arquivo TEXT PRIMARY KEY,
    extensao TEXT,
    status TEXT,
    erro TEXT,
    titulo TEXT, autor TEXT, ano TEXT, editora TEXT, isbn TEXT,
    fonte_metadados TEXT,
    checksum TEXT,
    tamanho INTEGER,
    mtime_ns INTEGER,
    n_trechos INTEGER
);
CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY,
    arquivo TEXT NOT NULL,
    ordem INTEGER,
    texto TEXT,
    texto_norm TEXT,
    secao TEXT,
    secao_norm TEXT,
    pagina INTEGER,
    pagina_tipo TEXT,
    localizacao TEXT
);
CREATE INDEX IF NOT EXISTS idx_chunks_arquivo ON chunks(arquivo);
"""


def resolve_paths(base_dir=None, index_path=None) -> tuple[Path, Path]:
    base = Path(base_dir) if base_dir is not None else DEFAULT_BASE_DIR
    indice = Path(index_path) if index_path is not None else DEFAULT_INDEX_PATH
    return base, indice


def _fts5_disponivel(conn: sqlite3.Connection) -> bool:
    try:
        conn.execute(
            "CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts "
            "USING fts5(texto_norm, chunk_id UNINDEXED)"
        )
        return True
    except sqlite3.Error:
        return False


def connect_index(index_path: Path, *, criar: bool = True) -> sqlite3.Connection:
    index_path = Path(index_path)
    if criar:
        index_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(index_path))
    conn.row_factory = sqlite3.Row
    return conn


def index_has_fts5(conn: sqlite3.Connection) -> bool:
    linha = conn.execute(
        "SELECT valor FROM meta WHERE chave = 'fts5'"
    ).fetchone() if conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='meta'"
    ).fetchone() else None
    return bool(linha and linha[0] == "1")


def build_index(base_dir=None, index_path=None, *, rebuild: bool = False,
                usar_fts5: bool = True) -> dict:
    """Indexa (incrementalmente) a biblioteca e devolve estatísticas.

    ``usar_fts5=False`` força o modo sem FTS5 (fallback textual) — útil
    para testar o fallback e para ambientes sem FTS5.
    Retorno: dict com ``total``, ``indexados`` (extraídos nesta rodada),
    ``reutilizados`` (inalterados, não reprocessados), ``removidos_do_indice``
    (sumiram da base; só saem do índice), ``sem_texto``, ``falhas``,
    ``ignorados``, ``fts5``, ``base_dir`` e ``index_path``.
    """
    base, indice = resolve_paths(base_dir, index_path)
    conn = connect_index(indice)
    try:
        if rebuild:
            conn.executescript(
                "DROP TABLE IF EXISTS chunks_fts;"
                "DROP TABLE IF EXISTS chunks;"
                "DROP TABLE IF EXISTS documents;"
                "DROP TABLE IF EXISTS meta;"
            )
        conn.executescript(_SCHEMA)
        fts5 = _fts5_disponivel(conn) if usar_fts5 else False
        if not usar_fts5:
            conn.execute("DROP TABLE IF EXISTS chunks_fts")
        conn.execute(
            "INSERT INTO meta(chave, valor) VALUES('fts5', ?) "
            "ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor",
            ("1" if fts5 else "0",),
        )
        conn.execute(
            "INSERT INTO meta(chave, valor) VALUES('base_dir', ?) "
            "ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor",
            (str(base),),
        )

        arquivos, ignorados = scan_library(base)
        metadados_indice = load_index_metadata(base)
        existentes = {
            linha["arquivo"]: linha
            for linha in conn.execute(
                "SELECT arquivo, checksum, tamanho, mtime_ns FROM documents"
            )
        }
        vistos: set[str] = set()
        indexados = reutilizados = 0
        sem_texto: list[str] = []
        falhas: list[dict] = []

        for caminho in arquivos:
            rel = caminho.relative_to(base).as_posix()
            vistos.add(rel)
            stat = caminho.stat()
            anterior = existentes.get(rel)
            if (
                anterior is not None
                and anterior["tamanho"] == stat.st_size
                and anterior["mtime_ns"] == stat.st_mtime_ns
                and anterior["checksum"] == sha256_file(caminho)
            ):
                reutilizados += 1
                continue

            doc = extract_file(caminho, base)
            # Metadados do INDEX.md só completam o que o arquivo não diz.
            extra = metadados_indice.get(rel) or metadados_indice.get(caminho.name)
            if extra is not None:
                doc.metadata.preencher_ausentes(extra)

            if fts5:
                conn.execute(
                    "DELETE FROM chunks_fts WHERE chunk_id IN "
                    "(SELECT id FROM chunks WHERE arquivo = ?)", (rel,)
                )
            conn.execute("DELETE FROM chunks WHERE arquivo = ?", (rel,))
            conn.execute(
                "INSERT INTO documents VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?) "
                "ON CONFLICT(arquivo) DO UPDATE SET "
                "extensao=excluded.extensao, status=excluded.status, "
                "erro=excluded.erro, titulo=excluded.titulo, "
                "autor=excluded.autor, ano=excluded.ano, "
                "editora=excluded.editora, isbn=excluded.isbn, "
                "fonte_metadados=excluded.fonte_metadados, "
                "checksum=excluded.checksum, tamanho=excluded.tamanho, "
                "mtime_ns=excluded.mtime_ns, n_trechos=excluded.n_trechos",
                (
                    rel, doc.extensao, doc.status, doc.erro,
                    doc.metadata.titulo, doc.metadata.autor, doc.metadata.ano,
                    doc.metadata.editora, doc.metadata.isbn,
                    doc.metadata.fonte_metadados,
                    doc.checksum, doc.tamanho, doc.mtime_ns, len(doc.chunks),
                ),
            )
            for chunk in doc.chunks:
                cursor = conn.execute(
                    "INSERT INTO chunks(arquivo, ordem, texto, texto_norm, "
                    "secao, secao_norm, pagina, pagina_tipo, localizacao) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (
                        rel, chunk.ordem, chunk.texto, chunk.texto_norm,
                        chunk.secao,
                        normalize_text(chunk.secao) if chunk.secao else None,
                        chunk.pagina, chunk.pagina_tipo, chunk.localizacao,
                    ),
                )
                if fts5:
                    conn.execute(
                        "INSERT INTO chunks_fts(texto_norm, chunk_id) VALUES (?, ?)",
                        (chunk.texto_norm, cursor.lastrowid),
                    )
            indexados += 1

        removidos = sorted(set(existentes) - vistos)
        for rel in removidos:
            if fts5:
                conn.execute(
                    "DELETE FROM chunks_fts WHERE chunk_id IN "
                    "(SELECT id FROM chunks WHERE arquivo = ?)", (rel,)
                )
            conn.execute("DELETE FROM chunks WHERE arquivo = ?", (rel,))
            conn.execute("DELETE FROM documents WHERE arquivo = ?", (rel,))

        for linha in conn.execute(
            "SELECT arquivo, status, erro FROM documents ORDER BY arquivo"
        ):
            if linha["status"] == "sem_texto":
                sem_texto.append(linha["arquivo"])
            elif linha["status"] == "erro":
                falhas.append({"arquivo": linha["arquivo"], "erro": linha["erro"]})

        conn.commit()
        return {
            "base_dir": str(base),
            "index_path": str(indice),
            "total": len(arquivos),
            "indexados": indexados,
            "reutilizados": reutilizados,
            "removidos_do_indice": removidos,
            "sem_texto": sem_texto,
            "falhas": falhas,
            "ignorados": ignorados,
            "fts5": fts5,
        }
    finally:
        conn.close()


def load_documents(index_path=None) -> list[dict]:
    """Resumos dos documentos já indexados (sem reextrair nada)."""
    _, indice = resolve_paths(None, index_path)
    if not indice.is_file():
        return []
    conn = connect_index(indice, criar=False)
    try:
        if not conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='documents'"
        ).fetchone():
            return []
        documentos = []
        for linha in conn.execute("SELECT * FROM documents ORDER BY arquivo"):
            d = dict(linha)
            d["trechos"] = d.pop("n_trechos")
            d["pesquisavel"] = d["status"] == "ok" and bool(d["trechos"])
            documentos.append(d)
        return documentos
    finally:
        conn.close()
