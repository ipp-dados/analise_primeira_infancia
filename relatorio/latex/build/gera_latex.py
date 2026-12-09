"""Gera o relatório final em LaTeX e compila o PDF (specs/2026-09-25_relatorio_latex, Blocos 2-4).

Lê, em tempo de build (nada de agrupamento fixo no código):
  - specs/estrutura_eixos.md      -> capítulos (## eixo) e seções (### indicador), na ordem do arquivo;
  - relatorio/textos_curados.json -> texto de cada figura (chave = nome do arquivo sem extensão), a
                                     introdução, o resumo, as sínteses e as considerações finais;
                                     sem texto curado, lorem determinístico idêntico ao do site (D4);
  - inventário de fontes          -> título e fonte de cada figura (inventario_fontes.coleta());
  - tabelas_finais/*.csv          -> apêndices (tabelas.py).

Escreve relatorio/latex/gerado/*.tex (não editar à mão), reduz as imagens para o cache em _build/,
roda latexmk -xelatex (PDF em relatorio/latex/_build/relatorio.pdf; com --publicar, copiado para
relatorio/analise_primeira_infancia.pdf -- specs/2026-09-25_relatorio_latex D2: só depois da validação).

Uso (da raiz do projeto):  python relatorio/latex/build/gera_latex.py [--sem-pdf] [--eixo N] [--publicar]
  --sem-pdf   só gera os .tex (sem compilar)
  --eixo N    só o eixo N (1-7) no corpo -- para iterar no visual sem compilar o documento inteiro; 0 = só a Introdução
  --publicar  copia o PDF para relatorio/analise_primeira_infancia.pdf (padrão: fica em relatorio/latex/_build/)
"""
import argparse
import json
import random
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
LATEX = RAIZ / "relatorio/latex"
GERADO = LATEX / "gerado"
CACHE = LATEX / "_build/img"
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(RAIZ / "relatorio/curadoria"))
from gera_estrutura_eixos import (TEXTO_PENDENTE, chave_eixo, eixos_politica, motivos_pendentes,  # noqa: E402
                                  panorama, parse_estrutura_eixos, sem_dados_pontuais, valida_estrutura)
import inventario_fontes  # noqa: E402
import tabelas  # noqa: E402

TEXTOS = json.loads((RAIZ / "relatorio/textos_curados.json").read_text(encoding="utf-8"))

# rótulo curto e ícone por eixo -- os mesmos do site (website/build/build_site.py, _EIXO_META)
EIXO_META = [("prioridade", "target"), ("inclus", "handshake"), ("fam", "users"),
             ("prote", "shield-check"), ("direito", "toy-brick"), ("aliment", "apple"), ("moradia", "house")]
PALAVRAS_CHAVE = "Primeira infância. Indicadores sociais. Políticas públicas. Rio de Janeiro (RJ)."


# ------------------------------------------------------------------ texto: lorem idêntico ao do site
_LOREM_WORDS = (
    "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod "
    "tempor incididunt ut labore et dolore magna aliqua enim ad minim veniam "
    "quis nostrud exercitation ullamco laboris nisi aliquip ex ea commodo "
    "consequat duis aute irure in reprehenderit voluptate velit esse cillum "
    "eu fugiat nulla pariatur excepteur sint occaecat cupidatat non proident "
    "sunt culpa qui officia deserunt mollit anim id est laborum curabitur "
    "vitae purus eget nunc porttitor sollicitudin nec eget metus vestibulum "
    "ante primis faucibus orci luctus posuere cubilia curae mauris blandit "
    "aliquet nibh praesent tristique senectus netus fames turpis egestas"
).split()


def lorem(seed, palavras=None):
    """Cópia de _lorem() de website/build/build_site.py -- mantida igual de propósito (mesma semente,
    mesmo texto), para o DOCX de curadoria continuar reconhecendo o que ainda é placeholder."""
    rng = random.Random(seed)
    if palavras is None:
        palavras = random.Random(f"{seed}-palavras").randint(100, 150)
    corpo = " ".join(rng.choice(_LOREM_WORDS) for _ in range(palavras))
    return corpo[:1].upper() + corpo[1:] + "."


EM_LOREM = []   # chaves ainda sem texto curado (relatório de build)


def texto(seed, palavras=None, lorem_seed=None):
    curado = TEXTOS.get(seed)
    if curado:
        return "\n\n".join(esc(p.strip()) for p in curado.split("\n") if p.strip())
    EM_LOREM.append(seed)
    return esc(lorem(lorem_seed or seed, palavras))


def esc(s):
    """Escapa o texto curado para LaTeX sem reescrevê-lo (constituição §5)."""
    s = str(s)
    trocas = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
              "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    s = "".join(trocas.get(c, c) for c in s)
    s = re.sub(r'"([^"]*)"', r"“\1”", s)          # aspas retas -> tipográficas
    s = s.replace("<", r"\textless{}").replace(">", r"\textgreater{}")
    return s


# TEXTO_PENDENTE: em gera_estrutura_eixos (o site usa a mesma frase, specs/2026-09-29_alinhamento_pdf_site D5)


def titulo_secao(s):
    """Título de seção: escapado e com ponto de quebra depois de "/" ("escola/creche" não estoura a margem)."""
    return esc(s).replace("/", r"/\allowbreak{}")


def slug_site(titulo):
    """Mesmo slugify do site (id do painel = semente de conclusao-<sid>)."""
    t = re.sub(r"[^\w\s-]", "", titulo, flags=re.UNICODE).strip().lower()
    return re.sub(r"[\s_]+", "-", t) or "sec"


def rotulo_label(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def titulo_eixo(bruto):
    """'🎯 Prioridade (sem secundário)' -> 'Prioridade' (mesmo h2 do site)."""
    t = re.sub(r"^[^\wÀ-ÿ]+", "", bruto).strip()
    return re.sub(r"\s*\(sem secundário\)$", "", t)


def lista(v):
    if not v:
        return []
    return [x.strip().strip("`").strip() for x in ([v] if isinstance(v, str) else v)]


# ------------------------------------------------------------------ figuras
def caminho_figura(nome, tipo):
    """Variante A4 (PDF vetorial, Bloco 5) se existir; senão a PNG atual reduzida para o cache."""
    pasta = "visualizacoes" if tipo == "grafico" else "mapas"
    stem = Path(nome).stem
    a4 = RAIZ / pasta / "a4" / f"{stem}.pdf"
    if a4.exists():
        return a4, True
    origem = RAIZ / pasta / nome
    CACHE.mkdir(parents=True, exist_ok=True)
    ext = ".jpg" if tipo == "mapa" else ".png"
    destino = CACHE / f"{stem}{ext}"
    if not destino.exists() or destino.stat().st_mtime < origem.stat().st_mtime:
        im = Image.open(origem)
        im.thumbnail((1900, 1900))                       # 16 cm a 300 dpi
        if ext == ".jpg":
            im.convert("RGB").save(destino, quality=88, optimize=True)
        else:
            im.save(destino, optimize=True)
    return destino, False


FALLBACK = []   # figuras ainda sem variante A4
ROTULO_POR_ASSINATURA = {}   # conteúdo impresso da tabela -> \label da primeira ocorrência


def legenda_fonte(info, tipo):
    chaves = [c for c in (info.get("chaves_bib") or "").split(", ") if c and c != "ipp_limites_bairros"]
    partes = [rf"\citeonline{{{c}}}" for c in chaves]
    base = "Elaboração IPP com dados de " + "; ".join(partes) + "." if partes else "Elaboração IPP."
    if tipo == "mapa":
        base += r" Limites de bairros: \citeonline{ipp_limites_bairros}. Sistema de referência SIRGAS 2000."
    if info.get("nota"):   # ex.: teto de cor no percentil 95 (D5)
        base += " Nota: " + esc(info["nota"][:1].upper() + info["nota"][1:]) + "."
    return base


def legenda_titulo(info, titulo_secao, nome):
    t = (info.get("titulo") or "").strip()
    if not t or "…" in t or "\x00" in t:
        t = titulo_secao
    t = re.sub(r"\s*[-–]\s*Rio de Janeiro\b", "", t)       # o relatório inteiro é sobre o município
    return esc(t[:1].upper() + t[1:])


_MANIFESTO = None


def manifesto_a4():
    """visualizacoes/a4/_manifesto.csv (gravado pela variante de impressão do analise.py): título, fonte e
    unidade exatos de cada figura -- inclusive os de chamadas em laço que a leitura estática não resolve."""
    global _MANIFESTO
    if _MANIFESTO is None:
        import pandas as pd
        arq = RAIZ / "visualizacoes/a4/_manifesto.csv"
        _MANIFESTO = ({Path(r.arquivo).stem: r._asdict() for r in pd.read_csv(arq).fillna("").itertuples(index=False)}
                      if arq.exists() else {})
    return _MANIFESTO


def bloco_figura(nome, tipo, info, titulo_secao):
    caminho, a4 = caminho_figura(nome, tipo)
    if not a4:
        FALLBACK.append(nome)
    m = manifesto_a4().get(Path(nome).stem)
    if a4 and m:     # título e fonte da execução real do notebook, no lugar da leitura estática
        info = dict(info, titulo=m["titulo"])
        chaves = inventario_fontes.chaves_da_fonte(m["fonte"], inventario_fontes.le_bib())
        if chaves:
            info["chaves_bib"] = ", ".join(chaves)
        nota = re.search(r"Nota: (.*)$", str(m["fonte"]))
        if nota:
            info["nota"] = nota.group(1)
    rel = Path(caminho).resolve().relative_to(LATEX.resolve()) if LATEX.resolve() in Path(caminho).resolve().parents \
        else Path("../..") / Path(caminho).resolve().relative_to(RAIZ.resolve())
    rotulo = f"{'graf' if tipo == 'grafico' else 'mapa'}:{rotulo_label(Path(nome).stem)}"
    return (rf"\figura{{{tipo}}}{{{rel.as_posix()}}}{{{legenda_titulo(info, titulo_secao, nome)}}}"
            rf"{{{legenda_fonte(info, tipo)}}}{{{rotulo}}}")


# ------------------------------------------------------------------ montagem
def secoes_indicadores(subsecoes, info_por_arquivo, tabs, rotulo_ap, cmd="section"):
    """Uma seção (`cmd`) por indicador: figuras + textos, ou o quadro de pendente; tabelas vão para `tabs` (apêndice
    `rotulo_ap`). Extraída de capitulos() em specs/2026-09-28_nova_estrutura (a Introdução usa a mesma montagem)."""
    tex = []
    for sub in subsecoes:
        c = sub["campos"]
        tex.append(rf"\{cmd}{{{titulo_secao(sub['titulo'])}}}")
        if (c.get("status") or "").strip() == "pendente":
            # as `nota:` de estrutura_eixos.md são anotações internas da equipe ("baixar dados", nomes de
            # arquivo, datas de decisão) -- o público lê a frase fixa + o `motivo:` (texto público, formal; o
            # site mostra o mesmo par -- specs/2026-09-29_alinhamento_pdf_site D5)
            motivo = (c.get("motivo") or "").strip()
            tex.append(r"\begin{pendente}" + TEXTO_PENDENTE + (" " + esc(motivo) if motivo else "")
                       + r"\end{pendente}")
            continue
        for campo, tipo in (("visualização", "grafico"), ("mapa", "mapa")):
            for nome in lista(c.get(campo)):
                info = info_por_arquivo.get(("visualizacoes" if tipo == "grafico" else "mapas") + "/" + nome, {})
                tex.append(bloco_figura(nome, tipo, info, sub["titulo"]))
                tex.append(texto(Path(nome).stem))
        # `tabela_no_texto:` (specs/2026-09-29_alinhamento_pdf_site D3; era a T4.3 de 2026-09-25_relatorio_latex): a
        # tabela sai no corpo da seção, como no site, com o texto curado da mesma chave -- e não vai para o apêndice
        no_texto = lista(c.get("tabela_no_texto"))
        for nome in no_texto:
            caminho = RAIZ / "tabelas_finais" / nome
            rotulo = f"tab:{rotulo_label(Path(nome).stem)}"
            ROTULO_POR_ASSINATURA.setdefault(tabelas.assinatura(caminho), rotulo)
            info = info_por_arquivo.get("tabelas_finais/" + nome, {})
            # specs/2026-11-05_versao_final_site R5: a tabela continua gerada dos dados (gerado/tabelas_corpo/), o capítulo
            # (editável à mão em capitulos/) só tem o \input
            _dest = GERADO / "tabelas_corpo" / f"{Path(nome).stem}.tex"
            _dest.parent.mkdir(parents=True, exist_ok=True)
            _dest.write_text("% Gerado por gera_latex.py -- não editar à mão.\n"
                             + tabelas.tabela_latex(caminho, sub["titulo"], legenda_fonte(info, "tabela"), rotulo, no_corpo=True),
                             encoding="utf-8")
            tex.append(rf"\input{{gerado/tabelas_corpo/{Path(nome).stem}}}")
            tex.append(texto(Path(nome).stem))
        refs = []
        for nome in lista(c.get("tabela")):
            if nome in no_texto:
                continue
            if nome in tabelas.SUBSTITUI_NO_PDF:          # tabela repetida: remete à que a cobre, ou sai
                nome = tabelas.SUBSTITUI_NO_PDF[nome]
                if nome is None:
                    continue
            caminho = RAIZ / "tabelas_finais" / nome
            if not tabelas.cabe_no_pdf(caminho):
                if nome not in [t for t, _ in tabs]:
                    tabs.append((nome, sub["titulo"]))
                # nome de arquivo longo: pode quebrar depois de cada "_" (senão invade a margem)
                refs.append(r"\texttt{" + esc(nome).replace(r"\_", r"\_\allowbreak{}") + "} (formato digital)")
                continue
            # mesma tabela impressa (ex. série bairro×ano filtrada = tabela do mapa) sai uma vez só
            sig = tabelas.assinatura(caminho)
            if sig not in ROTULO_POR_ASSINATURA:
                ROTULO_POR_ASSINATURA[sig] = f"tab:{rotulo_label(Path(nome).stem)}"
                tabs.append((nome, sub["titulo"]))
            ref = rf"Tabela~\ref{{{ROTULO_POR_ASSINATURA[sig]}}}"
            if ref not in refs:
                refs.append(ref)
        if refs:
            tex.append(r"\vertabelas{" + ", ".join(refs) + rf"; ver Apêndice~\ref{{{rotulo_ap}}}}}")
    return tex


def capitulos(estrutura, info_por_arquivo, so_eixo=None):
    """so_eixo: None = tudo; 0 = só a Introdução (com o panorama); N = só o eixo N (1-7) no corpo.
    Devolve (tex, apêndices), apêndices = [(título do capítulo de apêndice, rótulo, tabelas)]."""
    tex = []
    pan = panorama(estrutura)
    eixos = eixos_politica(estrutura)
    tabs_intro = []
    apends = [("Tabelas da Introdução", "ap:introducao", tabs_intro)] if pan else []
    if so_eixo in (None, 0):
        tex.append(r"\chapter{Introdução}\label{cap:introducao}")
        intro = TEXTOS.get("introducao")
        tex.append(texto("introducao", 150, lorem_seed="introducao-relatorio") if intro else esc(lorem("introducao-relatorio", 150)))
        tex.append(r"\input{textual/como_ler}")
        if pan:   # specs/2026-09-28_nova_estrutura: panorama (população e nascimentos) antes dos eixos
            tex.append(r"\section{Panorama da primeira infância carioca}\label{sec:panorama}")
            tex += secoes_indicadores(pan["subsecoes"], info_por_arquivo, tabs_intro, "ap:introducao", cmd="subsection")
        tex.append(r"\section{Os eixos da política}")
        tex.append(r"\begin{itemize}")
        for i, eixo in enumerate(eixos, 1):
            n_sub = len(eixo["subsecoes"])
            n_pend = sum(1 for s in eixo["subsecoes"] if (s["campos"].get("status") or "").strip() == "pendente")
            tex.append(rf"\item \textbf{{Eixo {i} --- {esc(titulo_eixo(eixo['eixo']))}}} (Capítulo~\ref{{cap:eixo-{i}}}): "
                       rf"{n_sub} indicador{'es' if n_sub != 1 else ''}" + (f", {n_pend} em desenvolvimento" if n_pend else "") + ".")
        tex.append(r"\end{itemize}")
        # fechamento da Introdução, como no site (specs/2026-11-05_versao_final_site T1.4)
        if TEXTOS.get("notas_projeto_metodologia"):
            tex.append(r"\section{Notas sobre o projeto e metodologia}\label{sec:notas-metodologia}")
            tex.append(texto("notas_projeto_metodologia", 150))

    for i, eixo in enumerate(eixos, 1):
        titulo = titulo_eixo(eixo["eixo"])
        sid = slug_site(titulo)
        icone = next((ic for pre, ic in EIXO_META if sid.startswith(pre)), "layout-dashboard")
        tabs_eixo = []
        apends.append((f"Tabelas do eixo {titulo}", f"ap:eixo-{i}", tabs_eixo))
        if so_eixo is not None and i != so_eixo:
            continue
        tex.append(rf"\eixo{{{i}}}{{{len(eixos)}}}{{{icone}}}")
        tex.append(rf"\chapter{{{esc(titulo)}}}\label{{cap:eixo-{i}}}")
        tex.append(r"\begin{achados}\begin{itemize}")
        achados = TEXTOS.get(f"achados_{chave_eixo(eixo['eixo'])}")   # uma frase por linha (DOCX de curadoria)
        if achados:
            for frase in (linha.strip(" •-–\t") for linha in achados.split("\n")):
                if frase:
                    tex.append(r"\item " + esc(frase))
        else:
            EM_LOREM.append(f"achados_{chave_eixo(eixo['eixo'])}")
            for k in range(5):     # mesmo placeholder do site (_lorem_bullets)
                tex.append(r"\item " + esc(lorem(f"{sid}-kt-{k}", 8)))
        tex.append(r"\end{itemize}\end{achados}")
        # texto de abertura do eixo (specs/2026-09-28_melhorias_site U2): mesma chave e mesmo lorem do site
        tex.append(texto(f"introducao_{chave_eixo(eixo['eixo'])}", 90, lorem_seed=f"introducao-{sid}"))
        tex += secoes_indicadores(eixo["subsecoes"], info_por_arquivo, tabs_eixo, f"ap:eixo-{i}")
        tex.append(r"\section{Síntese do eixo}")
        tex.append(rf"\begin{{sintese}}{{{esc(titulo)}}}" + texto(f"sintese_{chave_eixo(eixo['eixo'])}" if TEXTOS.get(f"sintese_{chave_eixo(eixo['eixo'])}")
                    or not TEXTOS.get(f"conclusao-{sid}") else f"conclusao-{sid}", lorem_seed=f"conclusao-{sid}") + r"\end{sintese}")

    if so_eixo is None:
        tex.append(r"\chapter{Considerações finais}\label{cap:consideracoes}")
        tex.append(texto("consideracoes_finais", 150))
    return "\n\n".join(tex) + "\n", apends


# apêndice de prognóstico (specs/2026-12-09_apendice_prognostico): texto editado à mão em capitulos/, tabelas geradas
# dos CSV `prognostico_*` do analise.py (seção 🔮) em gerado/tabelas_corpo/, conferidas por confere_capitulos()
APENDICE_PROGNOSTICO = LATEX / "capitulos" / "apendice_prognostico.tex"
_ELAB = "Elaboração IPP com dados de "
PROGNOSTICO_TABELAS = {
    "prognostico_validacao.csv": _ELAB + r"\citeonline{ms_ripsa_populacao}; \citeonline{sms_rio_sinasc}.",
    "prognostico_populacao_nascimentos_anos.csv": _ELAB + r"\citeonline{ms_ripsa_populacao}; \citeonline{sms_rio_sinasc}.",
    "prognostico_matriculas_perdidas.csv": _ELAB + r"\citeonline{inep_censo_escolar}; \citeonline{ms_ripsa_populacao}.",
    "prognostico_matriculas_rede.csv": _ELAB + r"\citeonline{inep_censo_escolar}.",
    "prognostico_metas_matriculas.csv": _ELAB + r"\citeonline{inep_censo_escolar}; \citeonline{ms_ripsa_populacao}; "
                                        r"\citeonline{sms_rio_sinasc}.",
    "prognostico_obitos_0_a_5.csv": _ELAB + r"\citeonline{ses_rj_sim}.",
    "prognostico_moradia_cenarios.csv": _ELAB + r"\citeonline{mds_cadunico}.",
}


def tabelas_prognostico():
    for nome, fonte in PROGNOSTICO_TABELAS.items():
        caminho = RAIZ / "tabelas_finais" / nome
        if not caminho.exists():
            raise SystemExit(f"{caminho.relative_to(RAIZ)} não existe: rode a seção 🔮 Prognóstico do analise.py")
        destino = GERADO / "tabelas_corpo" / f"{Path(nome).stem}.tex"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text("% Gerado por gera_latex.py -- não editar à mão.\n"
                           + tabelas.tabela_latex(caminho, "", fonte, f"tab:{rotulo_label(Path(nome).stem)}", no_corpo=True),
                           encoding="utf-8")


def apendices(apends, info_por_arquivo):
    tex = [r"\begin{apendicesenv}", r"\partapendices"]
    if APENDICE_PROGNOSTICO.exists():   # specs/2026-12-09_apendice_prognostico: texto à mão, PRIMEIRO apêndice (destaque, pedido do usuário)
        tex.append(r"\input{capitulos/apendice_prognostico}")
    for titulo_ap, rotulo, tabs in apends:
        tex.append(rf"\chapter{{{esc(titulo_ap)}}}\label{{{rotulo}}}")
        if not tabs:
            tex.append("Esta parte não tem tabelas de dados nesta edição." if rotulo == "ap:introducao"
                       else "Este eixo não tem tabelas de dados nesta edição.")
        digitais = []
        for nome, titulo_secao in tabs:
            caminho = RAIZ / "tabelas_finais" / nome
            if not tabelas.cabe_no_pdf(caminho):
                digitais.append((nome, titulo_secao, tabelas.n_linhas(caminho)))
                continue
            info = info_por_arquivo.get("tabelas_finais/" + nome, {})
            tex.append(tabelas.tabela_latex(caminho, titulo_secao,
                                            legenda_fonte(info, "tabela"), f"tab:{rotulo_label(Path(nome).stem)}"))
        if digitais:   # T4.4: tabelas longas demais para o papel ficam só no formato digital
            tex.append(r"\section*{Tabelas disponíveis em formato digital}")
            tex.append(r"{\raggedright " + rf"As tabelas abaixo têm mais de {tabelas.MAX_LINHAS_PDF} linhas e não são "
                       r"impressas; estão em \texttt{tabelas\_finais/} no repositório do projeto.\par}")
            tex.append(r"\begin{itemize}\raggedright" + "".join(
                rf"\item \texttt{{{esc(n).replace(chr(92) + '_', chr(92) + '_' + chr(92) + 'allowbreak{}')}}} --- "
                rf"{esc(s)} ({tabelas.num(l, 0)} linhas)" for n, s, l in digitais)
                + r"\end{itemize}")
    tex.append(r"\end{apendicesenv}")
    return "\n\n".join(tex) + "\n"


def resumo():
    return (r"\setlength{\absparsep}{18pt}" "\n" r"\begin{resumo}" "\n" + texto("resumo", 150) + "\n\n"
            r"\noindent\textbf{Palavras-chave}: " + PALAVRAS_CHAVE + "\n" r"\end{resumo}" "\n")


def compila(publicar=False):
    cmd = ["latexmk", "-xelatex", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error",
           "-outdir=_build", "relatorio.tex"]
    import os
    env = dict(os.environ, BIBINPUTS=str(LATEX) + os.pathsep, TEXINPUTS=str(LATEX) + os.pathsep)
    r = subprocess.run(cmd, cwd=LATEX, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    log = (LATEX / "_build/relatorio.log")
    if r.returncode != 0:
        erros = [l for l in log.read_text(encoding="utf-8", errors="replace").splitlines() if l.startswith(("!", "./", "gerado"))]
        print("\n".join(erros[:30]) or r.stdout[-3000:])
        sys.exit("latexmk falhou -- ver relatorio/latex/_build/relatorio.log")
    texto_log = log.read_text(encoding="utf-8", errors="replace")
    indef = len(re.findall(r"undefined", texto_log, re.I))
    overfull = re.findall(r"Overfull \\hbox \((\d+\.\d+)pt", texto_log)
    grandes = [o for o in overfull if float(o) > 5]
    destino = "relatorio/latex/_build/relatorio.pdf"
    if publicar:   # só o documento inteiro substitui o PDF publicado (o site aponta para ele)
        shutil.copy(LATEX / "_build/relatorio.pdf", RAIZ / "relatorio/analise_primeira_infancia.pdf")
        destino = "relatorio/analise_primeira_infancia.pdf"
    print(f"PDF: {destino}  |  avisos 'undefined': {indef}  |  "
          f"overfull > 5pt: {len(grandes)}")


def aviso_em_desenvolvimento():
    """Marca d'água do PDF enquanto relatorio/publicacao.json diz pdf_em_desenvolvimento = true (chave própria do PDF
    desde specs/2026-11-05_versao_final_site D11: o site sai da fase de teste antes; a faixa do site é
    site_em_desenvolvimento).
    Vai para o preâmbulo (relatorio.tex: \\input{gerado/aviso}); com false, o arquivo fica só com o comentário."""
    pub = json.loads((RAIZ / "relatorio/publicacao.json").read_text(encoding="utf-8"))
    # \ifemdesenvolvimento: a capa mostra o selo "EM DESENVOLVIMENTO" (a marca d'água fica por baixo da foto da capa)
    cab = ("% Gerado por gera_latex.py a partir de relatorio/publicacao.json -- não editar à mão.\n"
           "\\newif\\ifemdesenvolvimento\n")
    if not pub.get("pdf_em_desenvolvimento"):
        return cab
    cab += "\\emdesenvolvimentotrue\n"
    texto = pub.get("marca_dagua_pdf", "EM DESENVOLVIMENTO")
    # transparência por um nó TikZ (estilo.sty já carrega o TikZ): a chave alpha só existe no draftwatermark >= 3.4 (o
    # MiKTeX tem a 3.3) e o pacote transparent só funciona no pdfTeX. Por cima da página (stamp), para aparecer também
    # sobre as figuras, sem esconder o texto
    return (cab + "\\usepackage{draftwatermark}\n"
            "\\DraftwatermarkOptions{text={\\tikz\\node[text opacity=0.16, inner sep=0pt, font=\\normalfont\\bfseries]{"
            + texto + "};}, color={[gray]{0.45}}, angle=55, fontsize=2.1cm, stamp=true}\n"
            # o XeTeX só registra o recurso de opacidade quando ela é usada no corpo da página; sem isto a capa (1a
            # página, marca d'água posta no shipout) saía com a marca opaca (ExtGState pgf@ca0.16 ausente)
            "\\AtBeginDocument{\\tikz[overlay]\\node[text opacity=0.16, opacity=0.16]{};}\n")


CAPITULOS = LATEX / "capitulos"          # capítulos editáveis à mão (specs/2026-11-05_versao_final_site R5)
RESUMO_TEX = LATEX / "pretextual" / "resumo.tex"
_NOME_ARQ_CAP = ["00_introducao", "01_prioridade", "02_inclusao", "03_familia_e_cuidados", "04_protecao",
                 "05_direito_ao_brincar", "06_alimentacao", "07_moradia", "08_consideracoes_finais"]
_CABECALHO_CAP = (
    "% Capítulo \"{nome}\" do relatório -- EDITÁVEL À MÃO (specs/2026-11-05_versao_final_site R5).\n"
    "% Exportado uma vez por gera_latex.py --exportar-capitulos (2026-11-05); desde então o TEXTO é escrito aqui, não\n"
    "% vem mais de relatorio/textos_curados.json (que é só do site). Os DADOS continuam gerados: as figuras\n"
    "% (\\figura{{...}}{{../../visualizacoes/a4/...}} e mapas/a4/) saem do analise.py; as tabelas no corpo\n"
    "% (\\input{{gerado/tabelas_corpo/...}}) e os rótulos do apêndice (\\ref{{tab:...}}) saem do gera_latex.py, que confere\n"
    "% a cada execução se tudo o que este arquivo cita existe.\n\n")


def capitulos_congelados():
    return CAPITULOS.is_dir() and any(CAPITULOS.glob("*.tex"))


def exporta_capitulos(corpo, forcar=False):
    """Divide o corpo gerado em um arquivo por \\chapter (capitulos/NN_<nome>.tex) e congela o resumo."""
    partes = re.split(r"(?m)^(?=\\chapter\{)", corpo)
    caps = [p for p in partes if p.startswith("\\chapter{")]
    assert len(caps) == len(_NOME_ARQ_CAP), f"{len(caps)} capítulos, esperados {len(_NOME_ARQ_CAP)}"
    CAPITULOS.mkdir(exist_ok=True)
    for arq, cap in zip(_NOME_ARQ_CAP, caps):
        destino = CAPITULOS / f"{arq}.tex"
        if destino.exists() and not forcar:
            raise SystemExit(f"{destino} já existe -- os capítulos são editados à mão; use --forcar só para recomeçar do zero")
        nome = re.match(r"\\chapter\{([^}]*)\}", cap).group(1)
        destino.write_text(_CABECALHO_CAP.format(nome=nome) + cap.rstrip() + "\n", encoding="utf-8")
    if not RESUMO_TEX.exists() or forcar:
        RESUMO_TEX.write_text("% Resumo do relatório -- EDITÁVEL À MÃO (exportado em 2026-11-05; specs/2026-11-05_versao_final_site R5).\n"
                              + resumo(), encoding="utf-8")
    print(f"{len(caps)} capítulos exportados para {CAPITULOS.relative_to(RAIZ)}; resumo em {RESUMO_TEX.relative_to(RAIZ)}")


def confere_capitulos():
    """Tudo o que os capítulos citam existe? Figuras (arquivo), tabelas no corpo (arquivo) e rótulos de tabela do
    apêndice (\\label em gerado/apendices.tex ou nos próprios capítulos). Devolve a lista de problemas."""
    problemas = []
    rotulos = set(re.findall(r"\\label\{([^}]*)\}", (GERADO / "apendices.tex").read_text(encoding="utf-8")))
    for t in (GERADO / "tabelas_corpo").glob("*.tex"):
        rotulos |= set(re.findall(r"\\label\{([^}]*)\}", t.read_text(encoding="utf-8")))
    # sem as linhas de comentário (o cabeçalho de cada capítulo cita exemplos como gerado/tabelas_corpo/...)
    textos = {f: re.sub(r"(?m)^\s*%.*$", "", f.read_text(encoding="utf-8")) for f in sorted(CAPITULOS.glob("*.tex"))}
    for txt in textos.values():
        rotulos |= set(re.findall(r"\\label\{([^}]*)\}", txt))
        rotulos |= set(re.findall(r"\\figura\{[^}]*\}\{[^}]*\}\{(?:[^{}]|\{[^{}]*\})*\}\{(?:[^{}]|\{[^{}]*\})*\}\{([^}]*)\}", txt))
    for f, txt in textos.items():
        for caminho in re.findall(r"\\figura\{[^}]*\}\{([^}]*)\}", txt):
            if not (LATEX / caminho).resolve().exists():
                problemas.append(f"{f.name}: figura não encontrada: {caminho}")
        for inc in re.findall(r"\\input\{(gerado/[^}]*)\}", txt):
            if not (LATEX / f"{inc}.tex").exists():
                problemas.append(f"{f.name}: arquivo gerado não encontrado: {inc}.tex")
        for ref in re.findall(r"\\ref\{(tab:[^}]*)\}", txt):
            if ref not in rotulos:
                problemas.append(f"{f.name}: tabela citada sem rótulo: {ref}")
    return problemas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sem-pdf", action="store_true")
    ap.add_argument("--eixo", type=int)
    ap.add_argument("--publicar", action="store_true",
                    help="copia o PDF para relatorio/analise_primeira_infancia.pdf (só com o documento inteiro)")
    ap.add_argument("--exportar-capitulos", action="store_true",
                    help="uma vez só: grava os capítulos gerados em capitulos/*.tex (editáveis à mão) e o resumo")
    ap.add_argument("--forcar", action="store_true", help="com --exportar-capitulos: sobrescreve capítulos já editados")
    args = ap.parse_args()

    estrutura = parse_estrutura_eixos(str(RAIZ / "specs/estrutura_eixos.md"))
    valida_estrutura(estrutura, base_dir=str(RAIZ))
    motivos_pendentes(str(RAIZ / "specs/estrutura_eixos.md"))   # erro se algum pendente não tiver `motivo:` (D5)
    # regra do usuário (2026-09-29, constituição §3; specs/2026-09-29_dados_adhoc D7): dado pontual NUNCA entra no PDF
    estrutura = sem_dados_pontuais(estrutura)
    linhas, _, _ = inventario_fontes.coleta()
    info = {l["arquivo"]: l for l in linhas}

    GERADO.mkdir(exist_ok=True)
    subprocess.run([sys.executable, str(AQUI / "gera_icones.py")], check=True, cwd=RAIZ, capture_output=True)
    corpo, apends = capitulos(estrutura, info, args.eixo)   # sempre: os rótulos do apêndice e as tabelas no corpo saem daqui
    if args.exportar_capitulos:
        if args.eixo is not None:
            raise SystemExit("--exportar-capitulos só com o documento inteiro")
        exporta_capitulos(corpo, forcar=args.forcar)
    congelado = capitulos_congelados()
    if not congelado:   # antes da exportação: o comportamento antigo (capítulos gerados)
        (GERADO / "capitulos.tex").write_text("% Gerado por gera_latex.py -- não editar à mão.\n" + corpo, encoding="utf-8")
    elif (GERADO / "capitulos.tex").exists():
        (GERADO / "capitulos.tex").unlink()   # não deixar uma cópia velha que pareça a fonte
    if args.eixo is not None:   # só os apêndices da parte gerada (0 = Introdução, N = eixo N)
        alvo = "ap:introducao" if args.eixo == 0 else f"ap:eixo-{args.eixo}"
        apends = [a if a[1] == alvo else (a[0], a[1], []) for a in apends]
    if APENDICE_PROGNOSTICO.exists():
        tabelas_prognostico()
    (GERADO / "apendices.tex").write_text("% Gerado por gera_latex.py -- não editar à mão.\n" + apendices(apends, info),
                                           encoding="utf-8")
    # entradas `so_site = {sim}` (fonte de dado pontual, D7) ficam fora da lista Fontes do PDF
    _bib = (LATEX / "fontes.bib").read_text(encoding="utf-8")
    chaves = [m.group(1) for m in re.finditer(r"^@\w+\{(\w+),(.*?)\n\}", _bib, re.M | re.S)
              if not re.search(r"^\s*so_site\s*=\s*\{sim\}", m.group(2), re.M)]
    (GERADO / "nocite.tex").write_text("% Gerado por gera_latex.py.\n\\nocite{" + ",".join(chaves) + "}\n",
                                       encoding="utf-8")
    if not RESUMO_TEX.exists():
        (GERADO / "resumo.tex").write_text("% Gerado por gera_latex.py -- não editar à mão.\n" + resumo(), encoding="utf-8")
    (GERADO / "aviso.tex").write_text(aviso_em_desenvolvimento(), encoding="utf-8")
    if congelado:
        problemas = confere_capitulos()
        if problemas:
            raise SystemExit("Capítulos citam o que não existe:\n  " + "\n  ".join(problemas))
        print(f"Capítulos de {CAPITULOS.relative_to(RAIZ)} (editados à mão) conferidos: figuras, tabelas no corpo e rótulos existem; "
              f"{len(FALLBACK)} figuras ainda sem variante A4")
    else:
        print(f"Introdução + {len(eixos_politica(estrutura))} eixos; {len(FALLBACK)} figuras ainda sem variante A4 (usando a PNG de tela); "
              f"{len(EM_LOREM)} textos em lorem: {', '.join(EM_LOREM[:8])}{' …' if len(EM_LOREM) > 8 else ''}")
    # tabela_no_texto também leva o texto curado da mesma chave (não é "sem figura")
    usados = {Path(n).stem for e in estrutura for s in e["subsecoes"] for f in ("visualização", "mapa", "tabela_no_texto")
              for n in lista(s["campos"].get(f))}
    sem_figura = sorted(k for k in TEXTOS if k not in usados and k not in ("introducao", "notas_projeto_metodologia") and not k.startswith(("conclusao-", "resumo", "consideracoes")))
    if sem_figura and not congelado:
        print(f"Textos curados sem figura no relatório ({len(sem_figura)}): {', '.join(sem_figura)}")
    if not args.sem_pdf:
        compila(publicar=args.publicar and args.eixo is None)


if __name__ == "__main__":
    main()
