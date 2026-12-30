"""OCR de PDF escaneado (Tesseract) — detecção graciosa, nada instalado.

Este módulo **não instala nada** e **nunca modifica o arquivo original**:
só detecta o que existe no ambiente e, se estiver tudo presente,
renderiza as páginas em memória/temporário e roda o OCR de leitura.

Componentes necessários para OCR de PDF ponta a ponta:

- binário ``tesseract`` no PATH (com o pacote de idioma, ex.: ``por``);
- pacote Python ``pytesseract`` (ponte para o binário);
- renderização de PDF em imagem: ``pdf2image`` + ``poppler``
  (``pdftoppm``) + ``Pillow``, **ou** ``PyMuPDF`` (``fitz``) sozinho.

``status_ocr()`` reporta cada componente e a instrução de instalação
do sistema operacional atual (apt/brew/winget + pip) para o que falta.
``extrair_texto_ocr_pdf()`` nunca levanta exceção por falta de
componente, arquivo ausente ou PDF inválido: devolve dict com
``disponivel``/``sucesso``/``erro``/``instrucao_instalacao``.
"""

from __future__ import annotations

import importlib
import importlib.util
import platform
import shutil
from pathlib import Path


def _modulo_disponivel(nome: str) -> bool:
    """True se o pacote Python é importável (sem importá-lo de fato)."""
    try:
        return importlib.util.find_spec(nome) is not None
    except (ImportError, ValueError):
        return False


def _instrucao_instalacao(sistema: str) -> str:
    """Instrução clara por SO; quem instala é o dono, nunca este código."""
    pip = "pip install pytesseract pdf2image Pillow"
    if sistema == "Linux":
        principal = (
            "Linux (Debian/Ubuntu): "
            "sudo apt install tesseract-ocr tesseract-ocr-por poppler-utils"
        )
    elif sistema == "Darwin":
        principal = "macOS: brew install tesseract tesseract-lang poppler"
    elif sistema == "Windows":
        principal = (
            "Windows: winget install UB-Mannheim.TesseractOCR "
            "(inclui o idioma português na instalação completa) e instale "
            "o poppler para Windows, adicionando a pasta bin ao PATH"
        )
    else:
        principal = (
            "Instale o Tesseract OCR (com o pacote de idioma português) e "
            "o poppler pelo gerenciador de pacotes do seu sistema "
            "(apt/brew/winget)"
        )
    return (
        f"{principal}; depois, no ambiente Python do projeto: {pip}. "
        "Alternativa de renderização sem poppler: pip install PyMuPDF. "
        "Nada é instalado automaticamente por este módulo."
    )


def status_ocr() -> dict:
    """Detecta os componentes de OCR presentes no ambiente.

    ``disponivel`` só é True quando o OCR de PDF funciona ponta a
    ponta (binário + pytesseract + renderização). ``componentes``
    detalha cada peça, ``faltando`` lista o que falta em linguagem
    simples e ``instrucao_instalacao`` diz como instalar no SO atual.
    """
    tesseract = shutil.which("tesseract")
    pdftoppm = shutil.which("pdftoppm")
    componentes = {
        "tesseract_binario": tesseract,
        "tesseract_disponivel": tesseract is not None,
        "pytesseract": _modulo_disponivel("pytesseract"),
        "pdf2image": _modulo_disponivel("pdf2image"),
        "pillow": _modulo_disponivel("PIL"),
        "poppler_pdftoppm": pdftoppm,
        "pymupdf": _modulo_disponivel("fitz"),
    }
    renderizacao = componentes["pymupdf"] or (
        componentes["pdf2image"] and componentes["pillow"] and bool(pdftoppm)
    )
    componentes["renderizacao_pdf"] = bool(renderizacao)

    faltando: list[str] = []
    if not componentes["tesseract_disponivel"]:
        faltando.append("binário tesseract (com pacote de idioma português)")
    if not componentes["pytesseract"]:
        faltando.append("pacote Python pytesseract")
    if not renderizacao:
        faltando.append(
            "renderização de PDF (pdf2image + Pillow + poppler/pdftoppm, "
            "ou PyMuPDF)"
        )

    sistema = platform.system() or "desconhecido"
    return {
        "disponivel": not faltando,
        "componentes": componentes,
        "faltando": faltando,
        "sistema": sistema,
        "instrucao_instalacao": _instrucao_instalacao(sistema),
    }


# Tetos de OCR (auditoria ponytail, achado 8): PDF gigante não trava
# a tool nem estoura a memória; o que ficar fora é avisado no retorno.
MAX_PAGINAS_OCR = 50
TIMEOUT_PAGINA_OCR_S = 60


def _resultado_base(caminho: Path, idioma: str, status: dict) -> dict:
    return {
        "disponivel": bool(status.get("disponivel")),
        "sucesso": False,
        "arquivo": str(caminho),
        "idioma": idioma,
        "texto": "",
        "paginas": [],
        "erro": None,
        "instrucao_instalacao": status.get("instrucao_instalacao"),
    }


def _ocr_paginas(caminho: Path, componentes: dict, pytesseract,
                 idioma: str) -> tuple[list[dict], int | None]:
    """Renderiza (só leitura) e roda OCR página a página.

    Teto de ``MAX_PAGINAS_OCR`` páginas por chamada e prazo por página;
    devolve ``(paginas, total_de_paginas)`` — total ``None`` quando o
    renderizador não sabe contar antes (aí o teto ainda vale).
    """
    paginas: list[dict] = []
    if componentes.get("pymupdf"):
        # PyMuPDF dispensa poppler e Pillow: PNG temporário por página,
        # apagado ao sair do bloco; o PDF original nunca é tocado.
        import tempfile

        fitz = importlib.import_module("fitz")
        with tempfile.TemporaryDirectory() as tmp, \
                fitz.open(str(caminho)) as doc:
            total_paginas = len(doc)
            for numero in range(1, min(total_paginas, MAX_PAGINAS_OCR) + 1):
                imagem = Path(tmp) / f"pagina-{numero}.png"
                doc[numero - 1].get_pixmap(dpi=300).save(str(imagem))
                texto = pytesseract.image_to_string(
                    str(imagem), lang=idioma,
                    timeout=TIMEOUT_PAGINA_OCR_S,
                )
                paginas.append({"pagina": numero, "texto": texto.strip()})
        return paginas, total_paginas
    pdf2image = importlib.import_module("pdf2image")
    total: int | None = None
    try:
        total = int(pdf2image.pdfinfo_from_path(str(caminho))["Pages"])
    except Exception:  # sem pdfinfo, o teto abaixo ainda protege
        total = None
    limite = min(total, MAX_PAGINAS_OCR) if total else MAX_PAGINAS_OCR
    for numero in range(1, limite + 1):
        # Uma página por vez: nunca todas as imagens na memória.
        imagens = pdf2image.convert_from_path(
            str(caminho), dpi=300,
            first_page=numero, last_page=numero,
        )
        if not imagens:
            break
        texto = pytesseract.image_to_string(
            imagens[0], lang=idioma, timeout=TIMEOUT_PAGINA_OCR_S
        )
        paginas.append({"pagina": numero, "texto": texto.strip()})
    return paginas, total


def extrair_texto_ocr_pdf(caminho, idioma: str = "por") -> dict:
    """OCR de um PDF escaneado, sem nunca tocar o arquivo original.

    Retorno gracioso em todos os caminhos (sem exceção para o chamador):
    ``{disponivel, sucesso, arquivo, idioma, texto, paginas, erro,
    instrucao_instalacao}``. Sem os componentes, ``disponivel=False`` e
    ``erro`` explica o que falta (distinguindo núcleo de OCR ausente de
    renderização de PDF ausente). Com tudo presente, ``paginas`` traz
    ``{pagina, texto}`` por página física e ``texto`` é a concatenação.
    """
    caminho = Path(caminho)
    status = status_ocr()
    resultado = _resultado_base(caminho, idioma, status)

    if not caminho.is_file():
        resultado["erro"] = f"arquivo não encontrado: {caminho}"
        return resultado
    if caminho.suffix.lower() != ".pdf":
        resultado["erro"] = (
            f"OCR aqui é só para PDF; extensão recebida: "
            f"{caminho.suffix or '(sem extensão)'}"
        )
        return resultado

    componentes = status.get("componentes") or {}
    nucleo_ok = (
        componentes.get("tesseract_disponivel")
        and componentes.get("pytesseract")
    )
    if not nucleo_ok:
        resultado["disponivel"] = False
        resultado["erro"] = (
            "OCR indisponível neste ambiente; falta: "
            + "; ".join(status.get("faltando") or ["componentes de OCR"])
            + ". Veja instrucao_instalacao."
        )
        return resultado
    if not componentes.get("renderizacao_pdf"):
        resultado["disponivel"] = False
        resultado["erro"] = (
            "Tesseract presente, mas sem renderização de PDF em imagem "
            "(pdf2image + Pillow + poppler/pdftoppm, ou PyMuPDF); "
            "sem isso não há página para OCR. Veja instrucao_instalacao."
        )
        return resultado

    try:
        pytesseract = importlib.import_module("pytesseract")
        paginas, total_paginas = _ocr_paginas(
            caminho, componentes, pytesseract, idioma
        )
    except Exception as exc:  # PDF inválido, idioma ausente, poppler etc.
        resultado["erro"] = (
            f"OCR falhou ({type(exc).__name__}: {exc}). Se for idioma "
            f"'{idioma}' ausente, instale o pacote de idioma do "
            "Tesseract correspondente."
        )
        return resultado

    resultado["sucesso"] = True
    resultado["paginas"] = paginas
    resultado["paginas_processadas"] = len(paginas)
    resultado["paginas_total"] = total_paginas
    if total_paginas is not None and total_paginas > len(paginas):
        resultado["aviso"] = (
            f"OCR limitado a {MAX_PAGINAS_OCR} páginas por chamada: "
            f"processadas {len(paginas)} de {total_paginas}; as demais "
            "ficaram fora desta chamada."
        )
    resultado["texto"] = "\n\n".join(p["texto"] for p in paginas if p["texto"])
    return resultado
