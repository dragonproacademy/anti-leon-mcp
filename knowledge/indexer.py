"""Índice SQLite (FTS5 quando disponível) da biblioteca.

- Padrões: base ``<projeto>/knowledge_base`` e índice
  ``<projeto>/cache/knowledge_index/library.sqlite3``.
- Incremental: arquivo com mesmo tamanho+``mtime_ns`` não é reextraído
  nem re-hasheado (PERF-001: o SHA-256 só é calculado na extração e
  fica gravado em ``documents.checksum``; a auditoria de integridade
  por hash é papel de ``knowledge.integrity``, não do caminho quente).
- Reconstrução (``rebuild=True``) apaga só as tabelas do índice; nenhum
  arquivo da biblioteca é tocado, nunca.
- Sem FTS5 no SQLite, o índice guarda o texto normalizado e a busca cai
  para varredura textual (LIKE) — mesmo resultado, mais lento.
- PERF-006 (schema v2): o FTS5 é *external-content*
  (``content='chunks'``) — guarda só o índice invertido, sem duplicar
  ``texto_norm``; a cópia única vive em ``chunks`` (necessária ao
  fallback LIKE e ao ranking) e triggers mantêm o FTS em sincronia.
  Índice v1 (FTS com cópia própria) é migrado no lugar: troca-se só a
  tabela FTS e ela é reconstruída a partir de ``chunks``, sem
  reextrair documento algum, com ``VACUUM`` para devolver o espaço da
  cópia eliminada. O índice é derivado reconstruível; o acervo, não.
- Importar este módulo não indexa nada; indexação só via ``build_index``.
"""

from __future__ import annotations

import sqlite3
from contextlib import suppress
from pathlib import Path

from .extractors import extract_file, scan_library
from .metadata import load_index_metadata, normalize_text, sha256_file

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASE_DIR = _PROJECT_ROOT / "knowledge_base"
DEFAULT_INDEX_PATH = _PROJECT_ROOT / "cache" / "knowledge_index" / "library.sqlite3"
DEFAULT_INVENTORY_PATH = _PROJECT_ROOT / "cache" / "inventario_inicial.sha256"

SCHEMA_VERSION = 2

# Achado 12: tamanho+mtime iguais só reutilizam sem conferir hash em
# arquivo grande; até este teto o hash é conferido (troca com data
# preservada não deixa citação velha no índice).
MAX_HASH_INCREMENTAL_BYTES = 16 * 1024 * 1024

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

# FTS5 external-content: o rowid do FTS é o id do chunk; sem coluna
# chunk_id e sem segunda cópia de texto_norm (PERF-006).
_FTS_DDL = (
    "CREATE VIRTUAL TABLE chunks_fts "
    "USING fts5(texto_norm, content='chunks', content_rowid='id')"
)
_TRIGGERS_DDL = """
CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
    INSERT INTO chunks_fts(rowid, texto_norm)
    VALUES (new.id, new.texto_norm);
END;
CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
    INSERT INTO chunks_fts(chunks_fts, rowid, texto_norm)
    VALUES ('delete', old.id, old.texto_norm);
END;
CREATE TRIGGER IF NOT EXISTS chunks_au AFTER UPDATE ON chunks BEGIN
    INSERT INTO chunks_fts(chunks_fts, rowid, texto_norm)
    VALUES ('delete', old.id, old.texto_norm);
    INSERT INTO chunks_fts(rowid, texto_norm)
    VALUES (new.id, new.texto_norm);
END;
"""
_DROP_FTS = (
    "DROP TRIGGER IF EXISTS chunks_ai;"
    "DROP TRIGGER IF EXISTS chunks_ad;"
    "DROP TRIGGER IF EXISTS chunks_au;"
    "DROP TABLE IF EXISTS chunks_fts;"
)


def resolve_paths(base_dir=None, index_path=None) -> tuple[Path, Path]:
    base = Path(base_dir) if base_dir is not None else DEFAULT_BASE_DIR
    indice = Path(index_path) if index_path is not None else DEFAULT_INDEX_PATH
    return base, indice


def _definicao_fts(conn: sqlite3.Connection) -> str | None:
    linha = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='chunks_fts'"
    ).fetchone()
    return linha[0] if linha else None


def _preparar_fts5(conn: sqlite3.Connection) -> tuple[bool, bool]:
    """Garante o FTS5 external-content; devolve ``(fts5, migrou)``.

    ``migrou=True`` quando um FTS v1 (com cópia própria de
    ``texto_norm``) foi substituído — o chamador faz ``VACUUM`` para
    reaver o espaço. FTS recém-criado sobre ``chunks`` já populado é
    reconstruído a partir da tabela (external-content nasce vazio).
    Sem módulo FTS5 no SQLite, devolve ``(False, False)``.
    """
    definicao = _definicao_fts(conn)
    if definicao is not None and "content=" in definicao:
        conn.executescript(_TRIGGERS_DDL)
        return True, False
    migrou = definicao is not None
    try:
        conn.executescript(_DROP_FTS)
        conn.execute(_FTS_DDL)
    except sqlite3.Error:
        return False, False
    conn.executescript(_TRIGGERS_DDL)
    if conn.execute("SELECT EXISTS(SELECT 1 FROM chunks)").fetchone()[0]:
        conn.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')")
    return True, migrou


def connect_index(index_path: Path, *, criar: bool = True) -> sqlite3.Connection:
    index_path = Path(index_path)
    if criar:
        index_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(index_path), timeout=30.0)
    conn.row_factory = sqlite3.Row
    # Achado 13: WAL deixa ler enquanto escreve; busy_timeout espera a
    # trava em vez de devolver "database is locked" de cara.
    with suppress(sqlite3.Error):
        conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=30000")
    return conn


def index_has_fts5(conn: sqlite3.Connection) -> bool:
    linha = conn.execute(
        "SELECT valor FROM meta WHERE chave = 'fts5'"
    ).fetchone() if conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='meta'"
    ).fetchone() else None
    return bool(linha and linha[0] == "1")


def build_index(base_dir=None, index_path=None, *, rebuild: bool = False,
                usar_fts5: bool = True,
                limite_documentos: int | None = None) -> dict:
    """Indexa (incrementalmente) a biblioteca e devolve estatísticas.

    ``usar_fts5=False`` força o modo sem FTS5 (fallback textual) — útil
    para testar o fallback e para ambientes sem FTS5.
    ``limite_documentos=N`` processa no máximo os ``N`` primeiros
    documentos do scan (``None`` ou ``0`` = sem limite, convenção do
    chamador em ``server.py``); com scan truncado, documentos fora do
    recorte **não** são removidos do índice. ``N < 0`` levanta
    ``ValueError``.
    Retorno: dict com ``total`` (documentos considerados nesta rodada),
    ``total_scan`` (documentos encontrados na base),
    ``limite_documentos`` (efetivo, ``None`` se sem limite),
    ``truncado``, ``indexados`` (extraídos nesta rodada),
    ``reutilizados`` (inalterados, não reprocessados),
    ``removidos_do_indice`` (sumiram da base; só saem do índice),
    ``sem_texto``, ``falhas``, ``ignorados``, ``fts5``,
    ``schema_version``, ``schema_migrado``, ``base_dir`` e
    ``index_path``.
    """
    if limite_documentos is not None and limite_documentos < 0:
        raise ValueError(
            f"limite_documentos deve ser >= 0; recebido {limite_documentos!r}"
        )
    limite = int(limite_documentos) if limite_documentos else None
    base, indice = resolve_paths(base_dir, index_path)
    conn = connect_index(indice)
    try:
        # Achado 13: índice já pronto e nada mudou na base => devolve
        # as estatísticas SEM escrever nada. Busca deixa de ser escrita
        # toda vez e não disputa trava com outra chamada.
        if not rebuild and indice.is_file():
            tabelas = {
                linha[0] for linha in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }
            if {"meta", "documents", "chunks"} <= tabelas:
                meta_atual = dict(conn.execute(
                    "SELECT chave, valor FROM meta"
                ))
                definicao = _definicao_fts(conn)
                fts5_atual = bool(definicao and "content=" in definicao)
                meta_ok = (
                    meta_atual.get("schema_version") == str(SCHEMA_VERSION)
                    and meta_atual.get("base_dir") == str(base)
                    and meta_atual.get("fts5") == ("1" if fts5_atual else "0")
                    and (fts5_atual or not usar_fts5)
                    and (usar_fts5 or definicao is None)
                )
                if meta_ok:
                    arquivos_scan, ignorados = scan_library(base)
                    arquivos = (
                        arquivos_scan[:limite]
                        if limite is not None else arquivos_scan
                    )
                    truncado = len(arquivos) < len(arquivos_scan)
                    existentes = {
                        linha["arquivo"]: linha
                        for linha in conn.execute(
                            "SELECT arquivo, checksum, tamanho, mtime_ns "
                            "FROM documents"
                        )
                    }
                    vistos: set[str] = set()
                    inalterado = True
                    for caminho in arquivos:
                        rel = caminho.relative_to(base).as_posix()
                        vistos.add(rel)
                        stat = caminho.stat()
                        anterior = existentes.get(rel)
                        if (
                            anterior is None
                            or anterior["tamanho"] != stat.st_size
                            or anterior["mtime_ns"] != stat.st_mtime_ns
                            or (
                                stat.st_size <= MAX_HASH_INCREMENTAL_BYTES
                                and anterior["checksum"]
                                != sha256_file(caminho)
                            )
                        ):
                            inalterado = False
                            break
                    if inalterado and (
                        truncado or not (set(existentes) - vistos)
                    ):
                        sem_texto: list[str] = []
                        falhas: list[dict] = []
                        for linha in conn.execute(
                            "SELECT arquivo, status, erro FROM documents "
                            "ORDER BY arquivo"
                        ):
                            if linha["status"] == "sem_texto":
                                sem_texto.append(linha["arquivo"])
                            elif linha["status"] == "erro":
                                falhas.append({
                                    "arquivo": linha["arquivo"],
                                    "erro": linha["erro"],
                                })
                        return {
                            "base_dir": str(base),
                            "index_path": str(indice),
                            "total": len(arquivos),
                            "total_scan": len(arquivos_scan),
                            "limite_documentos": limite,
                            "truncado": truncado,
                            "indexados": 0,
                            "reutilizados": len(arquivos),
                            "removidos_do_indice": [],
                            "sem_texto": sem_texto,
                            "falhas": falhas,
                            "ignorados": ignorados,
                            "fts5": fts5_atual,
                            "schema_version": SCHEMA_VERSION,
                            "schema_migrado": False,
                        }

        if rebuild:
            conn.executescript(
                _DROP_FTS
                + "DROP TABLE IF EXISTS chunks;"
                "DROP TABLE IF EXISTS documents;"
                "DROP TABLE IF EXISTS meta;"
            )
        conn.executescript(_SCHEMA)
        if usar_fts5:
            fts5, schema_migrado = _preparar_fts5(conn)
        else:
            conn.executescript(_DROP_FTS)
            fts5, schema_migrado = False, False
        for chave, valor in (
            ("fts5", "1" if fts5 else "0"),
            ("base_dir", str(base)),
            ("schema_version", str(SCHEMA_VERSION)),
        ):
            conn.execute(
                "INSERT INTO meta(chave, valor) VALUES(?, ?) "
                "ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor",
                (chave, valor),
            )
        conn.commit()
        if schema_migrado:
            # Devolve ao SO o espaço da cópia de texto_norm do FTS v1.
            # VACUUM fora de transação; falha (ex.: lock) não invalida
            # a migração — o espaço fica na freelist p/ reuso.
            with suppress(sqlite3.Error):
                conn.execute("VACUUM")

        arquivos_scan, ignorados = scan_library(base)
        total_scan = len(arquivos_scan)
        arquivos = arquivos_scan[:limite] if limite is not None else arquivos_scan
        truncado = len(arquivos) < total_scan
        metadados_indice = load_index_metadata(base)
        existentes = {
            linha["arquivo"]: linha
            for linha in conn.execute(
                "SELECT arquivo, checksum, tamanho, mtime_ns FROM documents"
            )
        }
        vistos = set()
        indexados = reutilizados = 0
        sem_texto = []
        falhas = []

        for caminho in arquivos:
            rel = caminho.relative_to(base).as_posix()
            vistos.add(rel)
            stat = caminho.stat()
            anterior = existentes.get(rel)
            # PERF-001 + achado 12: tamanho+mtime_ns iguais reutilizam,
            # mas arquivo até o teto tem o hash conferido — conteúdo
            # trocado com data preservada é reextraído, não citado velho.
            if (
                anterior is not None
                and anterior["tamanho"] == stat.st_size
                and anterior["mtime_ns"] == stat.st_mtime_ns
                and (
                    stat.st_size > MAX_HASH_INCREMENTAL_BYTES
                    or anterior["checksum"] == sha256_file(caminho)
                )
            ):
                reutilizados += 1
                continue

            doc = extract_file(caminho, base)
            # Metadados do INDEX.md só completam o que o arquivo não diz.
            extra = metadados_indice.get(rel) or metadados_indice.get(caminho.name)
            if extra is not None:
                doc.metadata.preencher_ausentes(extra)

            # Triggers mantêm o FTS external-content em sincronia.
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
            conn.executemany(
                "INSERT INTO chunks(arquivo, ordem, texto, texto_norm, "
                "secao, secao_norm, pagina, pagina_tipo, localizacao) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                [
                    (
                        rel, chunk.ordem, chunk.texto, chunk.texto_norm,
                        chunk.secao,
                        normalize_text(chunk.secao) if chunk.secao else None,
                        chunk.pagina, chunk.pagina_tipo, chunk.localizacao,
                    )
                    for chunk in doc.chunks
                ],
            )
            indexados += 1

        # Scan truncado não prova ausência: nada é removido do índice.
        removidos = [] if truncado else sorted(set(existentes) - vistos)
        for rel in removidos:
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
            "total_scan": total_scan,
            "limite_documentos": limite,
            "truncado": truncado,
            "indexados": indexados,
            "reutilizados": reutilizados,
            "removidos_do_indice": removidos,
            "sem_texto": sem_texto,
            "falhas": falhas,
            "ignorados": ignorados,
            "fts5": fts5,
            "schema_version": SCHEMA_VERSION,
            "schema_migrado": schema_migrado,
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
