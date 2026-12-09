# -*- coding: utf-8 -*-
"""### 📈 Funções de visualização

Todas salvam o gráfico em `visualizacoes/` como PNG. A exportação adicional em SVG fica
disponível, mas comentada, em cada função — descomente a linha `# plt.savefig(...svg...)`
quando precisar de um formato vetorial.

Extraído de analise.py sem mudança de código (specs/2026-09-28_organizacao, fase 1b).
"""
import matplotlib.pyplot as plt
import seaborn as sns
from .estilo import (_COR_FONTE_RODAPE, _COR_SERIE_APAGADA, _FONTE_TITULO, _LIMIAR_DESTAQUE_SERIES, _N_SERIES_DESTACADAS, _NOTA_EIXO_CORTADO,
                     _PALETA_CATEGORICA, _marca_corte_eixo_y)
from .impressao import _a4_barras, _a4_barras_agrupadas, _a4_observado_projetado, _a4_serie_unica, _a4_series

__all__ = [
    '_rodape_fonte',
    'serie_temporal',
    'grafico_barra',
    'grafico_barra_agrupado',
    'serie_temporal_multipla',
    'serie_observada_projetada',
]


def _rodape_fonte(fonte_dados):
    """Desenha 'Fonte: ...' discreto no canto inferior direito da figura -- mesma ideia do
    footnote dos mapas, aplicada aos gráficos de série/barra. No-op se fonte_dados for None."""
    if fonte_dados:
        plt.figtext(0.99, 0.01, f'Fonte: {fonte_dados}', ha='right', va='bottom',
                    fontsize=7, style='italic', color=_COR_FONTE_RODAPE)

def serie_temporal(df,tempo,valor,titulo,nome_arquivo=None, formato='png', fonte_dados=None, base_zero=True):
    """`base_zero=False` (specs/2026-09-29_pendencias D3/D12, só o baixo peso ao nascer): eixo y cortado, com a marca de
    corte e a nota na fonte, na tela e na variante A4. Com o padrão, nada muda."""
    nome_arquivo = nome_arquivo or f"{valor}_{tempo}"
    if not base_zero:
        fonte_dados = f'{fonte_dados}. {_NOTA_EIXO_CORTADO}' if fonte_dados else _NOTA_EIXO_CORTADO
    plt.figure(figsize=(12,6))
    sns.lineplot(x=tempo,y=valor,data=df, color=_PALETA_CATEGORICA[0], marker='o')
    if not base_zero:
        _marca_corte_eixo_y(plt.gca())
    plt.gca().xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    plt.xlabel(tempo,fontsize=12)
    plt.ylabel(valor,fontsize=12)
    plt.title(titulo,fontsize=15,fontfamily=_FONTE_TITULO,fontweight='bold',pad=12)
    plt.grid(True,alpha=0.25)
    _rodape_fonte(fonte_dados)
    plt.tight_layout()
    plt.savefig(f"visualizacoes/{nome_arquivo}.{formato}", dpi=200, bbox_inches='tight')
    _a4_serie_unica(df, tempo, valor, titulo, nome_arquivo=nome_arquivo, fonte_dados=fonte_dados, base_zero=base_zero)
    # plt.savefig(f"visualizacoes/{nome_arquivo}.svg")  # descomente para exportar também em SVG
    plt.show()

def grafico_barra(df,categoria,valor,titulo,nome_arquivo=None, formato='png', fonte_dados=None):
    nome_arquivo = nome_arquivo or f"{valor}_{categoria}"
    plt.figure(figsize=(10,6))
    sns.barplot(x=categoria,y=valor,data=df,palette=_PALETA_CATEGORICA,hue=categoria,legend=False)
    plt.xlabel(categoria,fontsize=12)
    plt.ylabel(valor, fontsize=12)
    plt.title(titulo,fontsize=15,fontfamily=_FONTE_TITULO,fontweight='bold',pad=12)
    _rodape_fonte(fonte_dados)
    plt.tight_layout()
    plt.savefig(f"visualizacoes/{nome_arquivo}.{formato}", dpi=200, bbox_inches='tight')
    _a4_barras(df, categoria, valor, titulo, nome_arquivo=nome_arquivo, fonte_dados=fonte_dados)
    # plt.savefig(f"visualizacoes/{nome_arquivo}.svg")  # descomente para exportar também em SVG
    plt.show()

def grafico_barra_agrupado(df,categoria,valor,agrupador,titulo,nome_arquivo,ylabel=None,legend_title=None,ordem_categoria=None,ordem_agrupador=None,rotacao_x=30,figsize=(12,7),formato='png', fonte_dados=None):
    plt.figure(figsize=figsize)
    sns.barplot(data=df, x=categoria, y=valor, hue=agrupador, order=ordem_categoria, hue_order=ordem_agrupador, palette=_PALETA_CATEGORICA)
    plt.xlabel(categoria,fontsize=12)
    plt.ylabel(ylabel or valor, fontsize=12)
    plt.title(titulo,fontsize=15,fontfamily=_FONTE_TITULO,fontweight='bold',pad=12)
    plt.xticks(rotation=rotacao_x, ha='right' if rotacao_x else 'center')
    # legenda fora da área de plotagem: dentro, cobria barras (ex. "Parda", 5 anos, no gráfico de raça do Censo --
    # achado de specs/2026-09-29_slide_revision)
    plt.legend(title=legend_title or agrupador, fontsize=9, loc='upper left', bbox_to_anchor=(1.01, 1), borderaxespad=0)
    _rodape_fonte(fonte_dados)
    plt.tight_layout()
    plt.savefig(f"visualizacoes/{nome_arquivo}.{formato}", dpi=200, bbox_inches='tight')
    _a4_barras_agrupadas(df, categoria, valor, agrupador, titulo, nome_arquivo=nome_arquivo, ylabel=ylabel,
                         ordem_categoria=ordem_categoria, ordem_agrupador=ordem_agrupador, fonte_dados=fonte_dados)
    # plt.savefig(f"visualizacoes/{nome_arquivo}.svg")  # descomente para exportar também em SVG
    plt.show()

def serie_temporal_multipla(df,tempo,colunas,titulo,nome_arquivo,ylabel='Valor',legend_title='Cor/Raça',figsize=(12,6),formato='png', fonte_dados=None, destaques=None, linhas_referencia=None):
    """`linhas_referencia`: lista opcional de `(valor, rótulo)` desenhada como linha horizontal tracejada
    cinza, com o rótulo à direita (ex.: metas do PNE). `None` (padrão) não desenha nada."""
    plt.figure(figsize=figsize)
    itens = list(colunas.items())
    if len(itens) > _LIMIAR_DESTAQUE_SERIES:
        mapa_colunas = dict(itens)
        if destaques is None:
            def _valor_final(coluna):
                serie = df[coluna].dropna()
                return serie.iloc[-1] if len(serie) else float('-inf')
            destaques = sorted((r for r, _ in itens), key=lambda r: _valor_final(mapa_colunas[r]), reverse=True)[:_N_SERIES_DESTACADAS]
        cor_idx = 0
        for rotulo,coluna in itens:
            if rotulo in destaques:
                sns.lineplot(x=tempo,y=coluna,data=df,label=rotulo,marker='o',errorbar=None,
                             color=_PALETA_CATEGORICA[cor_idx % len(_PALETA_CATEGORICA)], linewidth=2.2, zorder=3)
                cor_idx += 1
            else:
                sns.lineplot(x=tempo,y=coluna,data=df,marker=None,errorbar=None,legend=False,
                             color=_COR_SERIE_APAGADA, alpha=0.6, linewidth=1.1, zorder=1)
        plt.plot([],[],color=_COR_SERIE_APAGADA,alpha=0.6,linewidth=1.1,
                 label=f'Outras ({len(itens) - len(destaques)})')
    else:
        for i,(rotulo,coluna) in enumerate(itens):
            sns.lineplot(x=tempo,y=coluna,data=df,label=rotulo,marker='o',errorbar=None,
                         color=_PALETA_CATEGORICA[i % len(_PALETA_CATEGORICA)])
    for valor, rotulo_ref in (linhas_referencia or []):
        plt.axhline(valor, color='#6b6b6b', linestyle='--', linewidth=1.1, zorder=0)
        plt.annotate(rotulo_ref, xy=(1, valor), xycoords=('axes fraction', 'data'), xytext=(-4, 3),
                     textcoords='offset points', ha='right', va='bottom', fontsize=9, color='#3a3a3a', style='italic')
    plt.gca().xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    plt.xlabel(tempo,fontsize=12)
    plt.ylabel(ylabel,fontsize=12)
    plt.title(titulo,fontsize=15,fontfamily=_FONTE_TITULO,fontweight='bold',pad=12)
    plt.legend(title=legend_title,fontsize=9)
    plt.grid(True,alpha=0.3)
    _rodape_fonte(fonte_dados)
    plt.tight_layout()
    plt.savefig(f"visualizacoes/{nome_arquivo}.{formato}", dpi=200, bbox_inches='tight')
    _a4_series(df, tempo, colunas, titulo, nome_arquivo=nome_arquivo, ylabel=ylabel, fonte_dados=fonte_dados,
               linhas_referencia=linhas_referencia)
    # plt.savefig(f"visualizacoes/{nome_arquivo}.svg")  # descomente para exportar também em SVG
    plt.show()


def serie_observada_projetada(df, tempo, series, titulo, nome_arquivo, ylabel, fonte_dados, ano_base, rotulo_marco='projeção', formato='png'):
    """Série observada (linha cheia) e projetada (tracejada, mesma cor), ligadas no `ano_base` -- apêndice de
    prognóstico (specs/2026-12-09_apendice_prognostico). `series`: {rótulo: (coluna observada, coluna projetada)};
    a coluna projetada traz também o valor do `ano_base`, para as linhas se encontrarem. Base zero (P1)."""
    plt.figure(figsize=(12, 6))
    for i, (rotulo, (col_obs, col_proj)) in enumerate(series.items()):
        cor = _PALETA_CATEGORICA[i % len(_PALETA_CATEGORICA)]
        if col_obs:
            s = df[[tempo, col_obs]].dropna()
            plt.plot(s[tempo], s[col_obs], color=cor, marker='o', ms=3.5, lw=2, label=rotulo)
        if col_proj:
            s = df[[tempo, col_proj]].dropna()
            plt.plot(s[tempo], s[col_proj], color=cor, ls='--', lw=2, label=f'{rotulo} ({rotulo_marco})' if col_obs else rotulo)
    plt.axvline(ano_base, color='#6b6b6b', ls=':', lw=1)
    plt.ylim(bottom=0)
    plt.gca().xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    plt.xlabel(tempo, fontsize=12)
    plt.ylabel(ylabel, fontsize=12)
    plt.title(titulo, fontsize=15, fontfamily=_FONTE_TITULO, fontweight='bold', pad=12)
    plt.legend(fontsize=9)
    plt.grid(True, alpha=0.3)
    _rodape_fonte(fonte_dados)
    plt.tight_layout()
    plt.savefig(f"visualizacoes/{nome_arquivo}.{formato}", dpi=200, bbox_inches='tight')
    _a4_observado_projetado(df, tempo, series, titulo, nome_arquivo=nome_arquivo, ylabel=ylabel,
                            fonte_dados=fonte_dados, ano_base=ano_base, rotulo_marco=rotulo_marco)
    plt.show()
