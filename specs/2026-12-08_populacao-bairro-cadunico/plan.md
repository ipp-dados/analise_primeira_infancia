# Plano técnico

## Bloco 1 — Estimativa e violência familiar

D1 e a faixa de D2 foram aprovadas. A seção de população de `analise.py` gera os três CSVs `tabelas_finais/populacao_anual_estimada_{bairro,ra,cap}.csv`, com ano, código do território e as duas faixas. A tabela de bairro inclui a base censitária, o peso e os códigos usados na agregação. A integração aos indicadores aguarda D3, conforme a evidência sobre o denominador vigente registrada na especificação.

1. Ler o CSV territorial do Data.Rio por `codbairro`, o GeoJSON oficial e o extrato municipal da Ripsa. Reutilizar, na implementação futura, `carrega_populacao_ripsa`, `populacao_ripsa` e `carrega_pop_0_4_bairro`. Verificar chaves únicas e presença de ambos os sexos para cada idade e ano. Comparar o SIDRA 9606 com o total territorial e registrar a diferença sem rateá-la.
2. Calcular `peso = pop_0_4_bairro / 310157` e multiplicar pelo total Ripsa de cada ano e faixa. Usar `codbairro → codra → CAP` do GeoJSON e de `_RA_PARA_CAP` em `primeira_infancia/mapas.py`. Conferir o fechamento nos três níveis. Se for necessário disponibilizar contagens inteiras, avaliar um arredondamento com preservação do total municipal antes de adotar.
3. Reusar as definições de vínculos de `primeira_infancia/protecao.py`. Comparar os cenários em 2025 e no acumulado de 2021–2025 com o numerador fixo. Na implementação futura, adequar a junção para ano e código territorial, reutilizar `taxa_por_mil` e conferir as tabelas, mapas, legendas e textos que consomem as saídas. Manter o ano parcial de 2026 fora da série de violência familiar e preservar a taxa municipal atual.

### Inventário de consumidores e escopo da próxima integração

| Recorte | Tabelas, mapas e textos a revisar | Condição |
|---|---|---|
| Anual territorial, mãe, pai e outros em anos fechados | `violencia_familiar_por_{ra,cap}.csv`; colunas anuais de `violencia_familiar_taxa_por_bairro.csv`; mapas anuais de taxa por bairro e RA e seus `tabela_mapa_violencia_familiar_taxa_*.csv`; `violencia_familiar_taxa_top_bairros_2025.csv` e gráfico dos dez bairros. A contagem anual de outros aparece na tabela de CAP para 2025. | D1 define a estimativa e D2 define 0–5 e o contraste 0–4. A adoção do ano correspondente nas taxas vigentes aguarda D3. |
| Acumulado 2021–2025, outros vínculos | Coluna acumulada na tabela de taxas por bairro; mapas e tabelas de taxa de outros por bairro e RA no período; notas correspondentes. | Manter o denominador vigente. A troca exige D3 com unidade aprovada. |
| Municipal e contagens territoriais | Série municipal de taxas já usa Ripsa do mesmo ano em 0–5; séries, tabelas e mapas de contagens por vínculo independem do denominador. | Preservar definições, contagens e exclusão de 2026 parcial. |
| CadÚnico | Razão territorial por bairro atualmente vinculada ao Censo 2022; revisar tabela, mapa, legendas e textos quando houver universo elegível e código oficial. A razão municipal tem lógica própria. | D4 e liberação da fonte. |
| Outros indicadores e produtos | Mapas censitários de população 0–4 representam o Censo observado; indicadores de lesão autoprovocada, violência territorial e demais áreas têm metodologia própria. | Sem migração nesta rodada. |

Quando houver decisão, alinhar títulos, fontes, legendas, unidades e notas de curadoria do notebook com `specs/estrutura_eixos.md`, `website/build/build_site.py`, `relatorio/textos_curados.json` e o capítulo `relatorio/latex/capitulos/04_protecao.tex`, incluindo a tabela de CAP no corpo do PDF. Manter as exclusões dos mapas de taxa por bairro no relatório e reavaliar explicitamente o efeito do denominador no corte de 100 crianças para o gráfico dos dez bairros. A seleção pode mudar mesmo com a ordem das taxas estável sob pesos fixos.

O notebook exibe cenários de 2025 e do acumulado 2021–2025 por bairro, RA e CAP, fora dos arquivos de produção. D1 e D2 respaldam a série demográfica e o contraste de faixa 0–5 e 0–4. A taxa municipal anual já usa o denominador correspondente de 0–5. Contagens anuais e seus mapas podem ser atualizados independentemente de D3, que não altera o numerador. As taxas territoriais oficiais dependem da aprovação da referência temporal em D3.

## Bloco 2 — CadÚnico e preparação para a fonte

### Acesso direto ao CTPE

Solicitar uma conta nominal no **PostgreSQL do CTPE/Siurb** com `CONNECT` no banco indicado pelo CTPE, `USAGE` nos schemas dos objetos liberados e `SELECT` somente nas tabelas ou views autorizadas. Confirmar host, porta, nome do banco, autenticação, VPN ou rede autorizada e exigências de TLS. O repositório não identifica o nome real da base nem comprova o schema atual de todos os objetos. O registro histórico aponta a migração da consulta geral de `ctpe` para `public`; o código usa nomes sem qualificação. Pedir o nome qualificado e o tipo atual de cada relação, além do `search_path` previsto para a conta.

| Necessidade | Objeto e escopo de leitura |
|---|---|
| Necessário para reproduzir os recortes antigos | `public.silver_cadunico_geral` é o último nome documentado. Confirmar no servidor. Ler partição, idade, grupo etário, sexo, raça/cor, renda agrupada, tamanho da família e chaves internas das contagens e junções. |
| Necessário para migrar aos códigos oficiais | `silver_cadunico_familias` para chave de família, CEP e partição e `dim_bridge_ceps_bairros` para CEP e código oficial. Confirmar schemas, vigência da ponte e unicidade antes de usar. A malha oficial e a associação bairro–RA/AP já estão no repositório. |
| Condicional para reproduzir a via de Inclusão e Moradia | `silver_cadunico_pessoas` para chave de família, idade e faixa etária. Requerer os campos adicionais de pessoas e famílias somente se a validação incluir os indicadores já migrados. A consulta geral é a base da migração dos recortes antigos. |
| Condicional para verificar elegibilidade | Preferir uma view aprovada ou auditoria agregada com partição, regra de atividade e de atualização. O objeto histórico é `bronze_cadunico`, mas schema, chave de ligação, unidade cadastral e campos vigentes dependem do CTPE. Se o cruzamento direto for necessário e autorizado, limitar a leitura à chave interna, partição, situação e última atualização. |
| Opcional para conferência | `gold_cadunico_indicadores`, agregado municipal. Confirmar schema, partição e acesso somente se usado para validar totais comparáveis. A documentação histórica menciona `ctpe.gold_cadunico_indicadores`. |

Uma view de leitura com as colunas e partições autorizadas pode substituir cada relação, desde que preserve o grão e a semântica descritos no [anexo](extracao_ctpe.md). Nenhum privilégio de escrita, criação de objetos ou administração é necessário.

### Configuração e verificação prévia

- `analise.py` chama `load_dotenv()`. `connect_db_ctpe` lê `db_name`, `user`, `password_db`, `host` e `port` e usa `postgresql+psycopg` com codificação UTF-8. Receber credenciais pelo canal institucional e usar o ambiente de execução ou o `.env` local ignorado pelo Git. O conector atual não define configuração explícita de TLS; confirmar como aplicar as exigências do CTPE antes de conectar.
- Em 08/12, o `.env.example` lista as cinco chaves, o `.env` está ausente e nenhuma chave foi detectada no ambiente do processo. O Python consultado é 3.14.10, sem `psycopg` e com SQLAlchemy 2.0.49. Preparar e identificar o kernel do projeto, cujo ambiente de referência é Python 3.12, com `python-dotenv==1.2.2`, `SQLAlchemy==2.0.51` e `psycopg[binary]==3.3.4`, conforme `requirements.txt`.
- Em 09/12, no IPP, foi criado o ambiente Conda isolado `.venv/populacao312`, com Python 3.12.16. Para usar seu kernel, iniciar o JupyterLab pelo interpretador desse ambiente a partir da raiz do projeto.
- Com o acesso liberado, verificar conexão e identidade dos objetos em sessão somente de leitura. Conferir banco, `search_path`, nomes qualificados, tipos, permissões e partições; consultar a de 2026-07-10 se disponível. Registrar somente resultados técnicos e agregados, sem URL de conexão, credenciais, chaves ou CEPs.

| Entrada a migrar | Impacto e proposta futura |
|---|---|
| `analise.py`, consulta de `df_original` em `silver_cadunico_geral` e junção com `lista_bairros.csv` | Buscar o código a partir do CEP da família, usando a ponte oficial. A mudança alcança contagens de crianças e famílias, recorte 0–4, mapa de razão CadÚnico/Censo e tabelas gêmeas. Substituir aliases de nomes por junções por código. |
| `carrega_cadunico_familias_0_6` e `atribui_bairro_por_cep(df_familias)` | Preservar a seleção de famílias com criança de 0 a 5 anos. Atribuir um bairro por família antes de calcular os recortes territoriais, incluindo crianças negras e famílias com uma adulta. Deduplicar famílias na unidade pertinente. |
| `carrega_criancas_cadunico_silver` | Referência já implementada para Inclusão e Moradia. Usa `LEFT JOIN` e elimina pares CEP–código repetidos. Validar também se cada CEP tem um único código, pois `DISTINCT` do par não resolve códigos conflitantes. |

### Preparação local da atribuição oficial

A função `concilia_bairros_oficiais_cadunico` recebe em memória a carga geral (`id_pessoa`, `id_familia`, `idade`), o CEP de referência da família (`id_familia`, `cep`), os pares da `dim_bridge_ceps_bairros` (`cep`, `codigo_bairro`) e os códigos `codbairro` da malha. A seleção da mesma partição e a representação textual do CEP são pré-condições da entrada. Usar `_regioes_dos_bairros()` para os códigos oficiais e para as agregações por RA/AP após a validação.

O código preserva uma saída por linha da carga. Pares idênticos são deduplicados. Famílias com CEP conflitante e CEPs com mais de um código são classificados sem escolher uma correspondência. A auditoria conta também CEP ausente, falta de correspondência, código fora da malha, chave de pessoa ausente ou repetida, cobertura da ponte e uso dos bairros na faixa de 0–5. Para 0–4 e 0–5, concilia linhas de crianças e famílias distintas por situação com o respectivo total. Os resultados de auditoria são internos. As saídas existentes continuam usando as rotas atuais.

Após a liberação, conferir o grão e datas das silvers, a cardinalidade da ligação por família, a vigência da ponte, a partição comparável e a interação entre nulos e CEPs conflitantes. Só então usar a atribuição em um consumidor real e aplicar as funções de proteção existentes nas saídas. A regra de elegibilidade, a chave de pessoa confiável e a razão territorial dependem de confirmação.

### Proposta de extração agregada a solicitar ao CTPE

O [anexo da extração CTPE](extracao_ctpe.md) especifica os campos e o SQL de conciliação. Ele distingue a contagem de linhas de crianças usada atualmente da contagem distinta, que depende de uma chave validada na fonte.

- Entregar um dicionário da partição, data de referência da idade e da atualização, tabelas e versão da ponte, regra efetiva de atividade e atualização, limite inclusivo ou exclusivo e tratamento de datas ausentes. Indicar qual CEP é usado e como a fonte trata ambiguidades.
- Entregar, para a mesma partição, contagens de crianças no grão validado da carga e famílias distintas nas faixas 0–4 e 0–5, no município e por código oficial. Produzir totais comparáveis para a carga disponível, para ativos e para ativos atualizados conforme a regra confirmada. Identificar o universo e a regra de cada tabela. Informar separadamente, em agregados compatíveis com a proteção vigente, os registros sem correspondência e os códigos ambíguos, e explicar diferenças de total.
- Para os recortes territoriais existentes, fornecer casos, base válida, complemento e famílias distintas na granularidade autorizada. Registrar os agrupamentos de bairros aplicados e as populações estimadas correspondentes quando necessárias à razão. Usar totais municipais calculados na fonte, pois famílias distintas não devem ser reconstituídas pela soma de estratos que se sobrepõem.
- Solicitar ao CTPE que aplique a proteção de células e documente a conciliação em nível seguro antes da entrega para uso local. Nenhum identificador de pessoa, família, endereço ou CEP individual integra a entrega. Sem definição da carga ou extrato comparável, a confirmação do filtro e a reprodução oficial ficam pendentes.

### Testes sem CTPE

Construir dados sintéticos em memória para idades 0, 4, 5 e 6, famílias com várias crianças, atividade e validade ausentes, datas exatamente no limite e imediatamente fora dele, CEP duplicado no mesmo código, CEP conflitante, CEP ausente e código fora da malha. Testar conservação dos totais, uma atribuição por família, base zero, contagens 19 e 20 e percentuais com numerador ou complemento abaixo de 20. Exercitar a agregação RA → AP → município e supressão residual, inclusive contra recuperação por diferença entre totais, downloads e tooltips.

## Ordem de execução em 2026-12-09

1. Confirmar que o planejamento está registrado em commit e quais decisões já foram aprovadas. Iniciar a série populacional após aprovação de D1, sem depender do CTPE. Conferir V1–V4 usando os insumos locais.
2. Implementar os denominadores da violência familiar e validar V5–V6 depois de aprovadas faixa e referência temporal (D2–D3). Se uma decisão ficar pendente, manter a simulação e a base vigente daquele indicador.
3. Em paralelo com a etapa local, preparar o kernel, verificar o acesso de leitura e executar os testes sintéticos. Conferir V7 e V10. Se a conta ou algum objeto necessário faltar, usar o procedimento de extração do anexo.
4. Com fonte validada, verificar partição, grão, total municipal, cobertura da ponte e o universo cadastral (V8). Migrar a atribuição territorial após aprovação e passar V9 antes de gravar saídas. A razão territorial depende ainda de D4.
