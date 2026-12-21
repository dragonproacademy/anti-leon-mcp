"""Tipos centrais e metadados da biblioteca de conhecimento.

Regra de ouro: metadado nunca é inventado. Campo ausente fica ``None`` e,
na exibição, vira um marcador explícito (``AUTOR NÃO IDENTIFICADO`` etc.).
As únicas fontes aceitas são o próprio arquivo (frontmatter, propriedades
internas de PDF/DOCX/XLSX, primeiro título) e, opcionalmente, a tabela do
``INDEX.md`` da própria base (marcada em ``fonte_metadados``).
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path

AUTOR_NAO_IDENTIFICADO = "AUTOR NÃO IDENTIFICADO"
TITULO_NAO_IDENTIFICADO = "TÍTULO NÃO IDENTIFICADO"
ANO_NAO_IDENTIFICADO = "ANO NÃO IDENTIFICADO"
EDITORA_NAO_IDENTIFICADA = "EDITORA NÃO IDENTIFICADA"

# Status possíveis de um documento extraído/indexado.
STATUS_OK = "ok"
STATUS_SEM_TEXTO = "sem_texto"
STATUS_ERRO = "erro"

# Origem do número de página de um trecho.
PAGINA_MARCADOR = "marcador"        # <!-- página N --> no Markdown/texto
PAGINA_FISICA_PDF = "fisica_pdf"    # página física do arquivo PDF


def normalize_text(texto: str) -> str:
    """Minúsculas e sem acentos. Usado SÓ no índice e na busca.

    O texto original é sempre preservado e é ele que aparece nos trechos.
    """
    if not texto:
        return ""
    decomposto = unicodedata.normalize("NFKD", texto)
    sem_acentos = "".join(c for c in decomposto if not unicodedata.combining(c))
    return sem_acentos.lower()


def normalize_with_map(texto: str) -> tuple[str, list[int]]:
    """Normaliza devolvendo mapa posição_normalizada -> posição_original.

    Permite localizar o termo no texto normalizado e recortar o trecho
    correspondente do texto original (com acentos).
    """
    partes: list[str] = []
    mapa: list[int] = []
    for i, ch in enumerate(texto):
        for c in unicodedata.normalize("NFKD", ch):
            if unicodedata.combining(c):
                continue
            for lc in c.lower():
                partes.append(lc)
                mapa.append(i)
    return "".join(partes), mapa


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for bloco in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(bloco)
    return h.hexdigest()


@dataclass
class DocumentMetadata:
    """Metadados bibliográficos conhecidos (None = não identificado)."""

    titulo: str | None = None
    autor: str | None = None
    ano: str | None = None
    editora: str | None = None
    isbn: str | None = None
    fonte_metadados: str | None = None  # ex.: "frontmatter", "INDEX.md", "propriedades do PDF"

    def preencher_ausentes(self, outra: "DocumentMetadata") -> None:
        """Completa só os campos vazios a partir de outra fonte conhecida."""
        for campo in ("titulo", "autor", "ano", "editora", "isbn"):
            if not getattr(self, campo) and getattr(outra, campo):
                setattr(self, campo, getattr(outra, campo))
                if outra.fonte_metadados:
                    self.fonte_metadados = (
                        f"{self.fonte_metadados}; {outra.fonte_metadados}"
                        if self.fonte_metadados
                        else outra.fonte_metadados
                    )

    def exibicao(self) -> dict[str, str]:
        return {
            "titulo": self.titulo or TITULO_NAO_IDENTIFICADO,
            "autor": self.autor or AUTOR_NAO_IDENTIFICADO,
            "ano": self.ano or ANO_NAO_IDENTIFICADO,
            "editora": self.editora or EDITORA_NAO_IDENTIFICADA,
        }

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, dados: dict | None) -> "DocumentMetadata":
        if not dados:
            return cls()
        campos = {k: dados.get(k) for k in
                  ("titulo", "autor", "ano", "editora", "isbn", "fonte_metadados")}
        return cls(**campos)


@dataclass
class Chunk:
    """Trecho pesquisável de um documento, com sua localização exata."""

    texto: str                      # texto ORIGINAL (com acentos)
    ordem: int = 0
    pagina: int | None = None
    pagina_tipo: str | None = None  # PAGINA_MARCADOR | PAGINA_FISICA_PDF | None
    secao: str | None = None        # caminho de headings, ex.: "Cap. 2 > 2.1"
    localizacao: str | None = None  # ex.: "aba 'Resumo', linha 4"; "linha 7 do CSV"

    @property
    def texto_norm(self) -> str:
        return normalize_text(self.texto)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ExtractedDocument:
    """Resultado da extração de um arquivo (nunca levanta exceção)."""

    arquivo: str                    # caminho relativo à base (posix)
    extensao: str                   # ".md", ".pdf", ...
    status: str = STATUS_OK         # ok | sem_texto | erro
    erro: str | None = None
    metadata: DocumentMetadata = field(default_factory=DocumentMetadata)
    chunks: list[Chunk] = field(default_factory=list)
    checksum: str | None = None
    tamanho: int | None = None
    mtime_ns: int | None = None

    @property
    def pesquisavel(self) -> bool:
        return self.status == STATUS_OK and bool(self.chunks)

    def resumo(self) -> dict:
        return {
            "arquivo": self.arquivo,
            "extensao": self.extensao,
            "status": self.status,
            "erro": self.erro,
            "titulo": self.metadata.titulo,
            "autor": self.metadata.autor,
            "ano": self.metadata.ano,
            "editora": self.metadata.editora,
            "isbn": self.metadata.isbn,
            "fonte_metadados": self.metadata.fonte_metadados,
            "checksum": self.checksum,
            "tamanho": self.tamanho,
            "trechos": len(self.chunks),
            "pesquisavel": self.pesquisavel,
        }


# ---------------------------------------------------------------- frontmatter

_CAMPOS_FRONTMATTER = {
    "titulo": "titulo", "title": "titulo",
    "autor": "autor", "author": "autor", "autores": "autor",
    "ano": "ano", "year": "ano",
    "editora": "editora", "publisher": "editora",
    "isbn": "isbn",
}


def parse_frontmatter(texto: str) -> tuple[DocumentMetadata, str]:
    """Extrai frontmatter YAML simples (chave: valor) do início do texto.

    Devolve (metadados, texto_sem_frontmatter). Sem frontmatter, devolve
    metadados vazios e o texto intacto. Não interpreta YAML complexo.
    """
    meta = DocumentMetadata()
    if not texto.startswith("---"):
        return meta, texto
    linhas = texto.splitlines()
    if not linhas or linhas[0].strip() != "---":
        return meta, texto
    fim = None
    for i in range(1, min(len(linhas), 60)):
        if linhas[i].strip() in ("---", "..."):
            fim = i
            break
    if fim is None:
        return meta, texto
    for linha in linhas[1:fim]:
        m = re.match(r"^([A-Za-z_]+)\s*:\s*(.+?)\s*$", linha)
        if not m:
            continue
        campo = _CAMPOS_FRONTMATTER.get(m.group(1).lower())
        valor = m.group(2).strip().strip("'\"")
        if campo and valor and not getattr(meta, campo):
            setattr(meta, campo, valor)
    if any(getattr(meta, c) for c in ("titulo", "autor", "ano", "editora", "isbn")):
        meta.fonte_metadados = "frontmatter do arquivo"
    return meta, "\n".join(linhas[fim + 1:])


# ---------------------------------------------------------------- INDEX.md

_RE_ARQUIVO_TABELA = re.compile(r"`([^`]+\.[A-Za-z0-9]{2,5})`")


def load_index_metadata(base_dir: Path) -> dict[str, DocumentMetadata]:
    """Lê título/autor das tabelas do INDEX.md da base, se existir.

    Só aproveita linhas de tabela que citam um arquivo entre crases:
    primeira coluna = título; segunda coluna = autor (quando a segunda
    coluna não é o próprio arquivo). Nada é inferido além disso.
    """
    resultado: dict[str, DocumentMetadata] = {}
    indice = Path(base_dir) / "INDEX.md"
    if not indice.is_file() or indice.is_symlink():
        return resultado
    try:
        texto = indice.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return resultado
    for linha in texto.splitlines():
        if not linha.lstrip().startswith("|"):
            continue
        m = _RE_ARQUIVO_TABELA.search(linha)
        if not m:
            continue
        arquivo = m.group(1).strip()
        colunas = [c.strip() for c in linha.strip().strip("|").split("|")]
        if not colunas or set(colunas[0]) <= set("-: "):
            continue  # separador da tabela
        titulo = colunas[0].strip("*_ ") or None
        autor = None
        if len(colunas) > 1 and "`" not in colunas[1]:
            autor = colunas[1].strip("*_ ") or None
        if titulo and titulo.lower() in ("livro", "material", "lei", "arquivo"):
            continue  # cabeçalho
        if arquivo not in resultado and (titulo or autor):
            resultado[arquivo] = DocumentMetadata(
                titulo=titulo, autor=autor, fonte_metadados="INDEX.md da base"
            )
    return resultado
