"""Exporta RELATORIO.md como PDF legível, preservando texto e tabelas.

Dependência opcional: pip install reportlab
Uso: python3 ferramentas/exportar_relatorio.py [nome-do-pdf]
"""
import html
import os
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (HRFlowable, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

RAIZ = Path(__file__).resolve().parent.parent
FONTE = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONTE_NEGRITO = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
if os.path.exists(FONTE) and os.path.exists(FONTE_NEGRITO):
    pdfmetrics.registerFont(TTFont("Relatorio", FONTE))
    pdfmetrics.registerFont(TTFont("Relatorio-Bold", FONTE_NEGRITO))
    pdfmetrics.registerFontFamily("Relatorio", normal="Relatorio", bold="Relatorio-Bold")
    FAMILIA = "Relatorio"
else:
    FAMILIA = "Helvetica"

NORMAL = ParagraphStyle("Normal", fontName=FAMILIA, fontSize=9.2, leading=13.3,
                        spaceAfter=6, textColor=colors.HexColor("#17202a"))
TITULO = ParagraphStyle("Titulo", parent=NORMAL, fontSize=16, leading=21,
                        textColor=colors.HexColor("#17365d"), spaceAfter=13, keepWithNext=True)
SECAO = ParagraphStyle("Secao", parent=NORMAL, fontSize=12.2, leading=16,
                       textColor=colors.HexColor("#17365d"), spaceBefore=13,
                       spaceAfter=7, keepWithNext=True)
SUBSECAO = ParagraphStyle("Subsecao", parent=NORMAL, fontSize=10.6, leading=14,
                          textColor=colors.HexColor("#254b70"), spaceBefore=10,
                          spaceAfter=5, keepWithNext=True)
CELULA = ParagraphStyle("Celula", parent=NORMAL, fontSize=7.1, leading=9.5,
                        spaceAfter=0)
CABECALHO = ParagraphStyle("Cabecalho", parent=CELULA, textColor=colors.white)
RODAPE = ParagraphStyle("Rodape", parent=NORMAL, fontSize=8, leading=10,
                        textColor=colors.HexColor("#697786"))


def inline(texto):
    texto = html.escape(texto.strip())
    texto = re.sub(r"\[([^]]+)\]\((https?://[^)]+)\)",
                   lambda m: '<link href="%s"><font color="#175d9a">%s</font></link>'
                   % (m.group(2), m.group(1)), texto)
    texto = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", texto)
    texto = re.sub(r"\*(.+?)\*", r"<i>\1</i>", texto)
    return texto.replace("`", "")


def tabela(linhas, largura):
    celulas = [[x.strip() for x in linha.strip().strip("|").split("|")]
               for linha in linhas if not re.match(r"^\|[\s:|-]+\|$", linha)]
    n = max(len(r) for r in celulas)
    if n == 7:
        pesos = [1.25, 0.9, 1.1, 1.25, 0.85, 1.2, 0.95]
    elif n == 4:
        pesos = [1.8, 0.9, 1.15, 1.15]
    elif n == 3:
        pesos = [2.0, 0.85, 2.1]
    else:
        pesos = [1] * n
    larguras = [largura * p / sum(pesos) for p in pesos]
    dados = []
    for i, linha in enumerate(celulas):
        estilo = CABECALHO if i == 0 else CELULA
        dados.append([Paragraph(inline(c), estilo) for c in linha])
    t = Table(dados, colWidths=larguras, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24527a")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#f1f5f8")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.HexColor("#17365d")),
    ]))
    return t


def rodape(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#cad5de"))
    canvas.line(44, 34, A4[0] - 44, 34)
    canvas.setFont(FAMILIA, 8)
    canvas.setFillColor(colors.HexColor("#697786"))
    canvas.drawString(44, 22, "SimES — Sistemas Operacionais 2026/II")
    canvas.drawRightString(A4[0] - 44, 22, str(doc.page))
    canvas.restoreState()


def exportar(saida):
    origem = (RAIZ / "RELATORIO.md").read_text(encoding="utf-8")
    doc = SimpleDocTemplate(str(saida), pagesize=A4, rightMargin=44,
                            leftMargin=44, topMargin=42, bottomMargin=48,
                            title="Relatório SimES", author="Giovanni Schardong")
    largura = A4[0] - 88
    historia = []
    linhas = origem.splitlines()
    i = 0
    paragrafo = []

    def fechar_paragrafo():
        if paragrafo:
            historia.append(Paragraph(inline(" ".join(paragrafo)), NORMAL))
            paragrafo.clear()

    while i < len(linhas):
        linha = linhas[i].strip()
        if not linha:
            fechar_paragrafo()
            i += 1
            continue
        if linha.startswith("|"):
            fechar_paragrafo()
            bloco = []
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                bloco.append(linhas[i].strip())
                i += 1
            historia.append(tabela(bloco, largura))
            historia.append(Spacer(1, 7))
            continue
        if linha.startswith("# ") or linha.startswith("## ") or linha.startswith("### "):
            fechar_paragrafo()
            nivel = len(linha) - len(linha.lstrip("#"))
            estilo = TITULO if nivel == 1 else SECAO if nivel == 2 else SUBSECAO
            historia.append(Paragraph(inline(linha[nivel:].strip()), estilo))
            i += 1
            continue
        m = re.match(r"^([-*]|\d+\.)\s+(.+)", linha)
        if m:
            fechar_paragrafo()
            historia.append(Paragraph(inline(m.group(2)), NORMAL,
                                      bulletText="•" if m.group(1) in ("-", "*") else m.group(1)))
            i += 1
            continue
        paragrafo.append(linha)
        i += 1
    fechar_paragrafo()
    doc.build(historia, onFirstPage=rodape, onLaterPages=rodape)
    return len(historia)


if __name__ == "__main__":
    nome = sys.argv[1] if len(sys.argv) > 1 else "RELATORIO_FINAL.pdf"
    destino = Path(nome)
    if not destino.is_absolute():
        destino = RAIZ / destino
    exportar(destino)
    print("PDF gerado:", destino)
