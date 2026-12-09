# Especificação da população anual por bairro e da preparação do CadÚnico

Rodada aberta em 2026-12-08 na branch `waleska-primeira-infancia-populacao-cadunico`. Documentação de planejamento pronta para commit em 2026-12-08. Início da implementação previsto para 2026-12-09, condicionado ao registro da documentação e às aprovações aplicáveis. Esta rodada parte do [roadmap](../../ROADMAP.md) e da decisão B1 da [rodada de população de referência](../2026-09-24_populacao-referencia/specification.md), que mantém o Censo 2022 como denominador territorial vigente.

## Requisitos confirmados

- **R1.** Distribuir, em simulação, os totais municipais anuais da Ripsa/MS pelas participações fixas dos 166 bairros no Censo 2022 territorial de 0 a 4 anos. Cada peso é a contagem do bairro dividida por 310.157.
- **R2.** Conciliar a série com a Ripsa por ano e faixa. Agregar por código oficial para RA e CAP, somar população e notificações antes de calcular taxas e registrar fonte, faixa e referência temporal.
- **R3.** Comparar o denominador territorial vigente e os cenários simulados para violência familiar, preservando contagens e a definição de cada vínculo. O grupo “outros” segue a soma dos cinco vínculos definidos no código, com possibilidade de sobreposição de registros.
- **R4.** Inventariar a migração do CadÚnico para código oficial e especificar uma extração agregada que dispense acesso direto ao CTPE. Manter os controles de publicação da [constituição](../constitution.md) e da [rodada de privacidade](../2026-09-29_privacidade_cadunico/specification.md).
- **R5.** Se o acesso direto for concedido, usar uma conta nominal de leitura no PostgreSQL do CTPE, com privilégio limitado aos objetos necessários. Verificar partições e cardinalidade das junções antes de calcular indicadores. Processar microdados somente em memória e gravar somente agregados protegidos. Usar a extração agregada se o acesso direto estiver indisponível, incompleto ou restrito pela política da fonte.

## Decisões metodológicas

- **D1.** Usar a opção de pesos fixos para 2000–2025 na malha de 2022. Rotular o resultado como “estimativa derivada, pesos territoriais do Censo 2022 (Data.Rio/IPP) e totais municipais Ripsa/MS”. A série reconstrói os anos na malha de referência e supõe distribuição territorial constante. Manter os valores sem arredondamento para somas e taxas.
- **D2.** Usar 0 a 5 anos no denominador principal da violência familiar, em consonância com o numerador Sinan. Estimar os 5 anos com os mesmos pesos usados para 0 a 4. Exibir 0 a 4 como comparação de sensibilidade. Uma taxa estrita de 0 a 4 exigiria uma nova tabulação do numerador. Uma distribuição própria para 5 anos exigiria uma contagem territorial por idade simples.
- **D3.** Combinar anos fechados com denominadores do mesmo ano. Para o acumulado, preservar a interpretação de notificações no período por mil crianças usando a população média de 2021–2025, com a unidade explícita. Se a finalidade for comparar intensidade anual, usar a soma das populações anuais e rotular a unidade como notificações por mil crianças-ano.
- **D4.** Condicionar a razão territorial do CadÚnico à confirmação do universo elegível e ao código oficial. Para uma partição de 2026, manter 2025 apenas como referência explícita enquanto faltar uma estimativa aprovada para 2026. A razão é uma comparação entre registro administrativo e estimativa demográfica.

Em 09/12/2026, foi comunicada a aprovação de Léo para os pesos fixos do Censo 2022 (D1) e para a faixa de 0 a 5 anos em compatibilidade com o Sinan (D2). Permanecem pendentes a referência temporal da nova taxa (D3) e a razão territorial do CadÚnico (D4).

### Denominador vigente do acumulado 2021–2025

O projeto soma as notificações de outros vínculos de 2021 a 2025 e divide pela população de **0 a 4 anos do Censo 2022**, uma única referência fixa por território. Na RA, soma as populações censitárias dos bairros antes de calcular a taxa por mil. A nota metodológica e o cálculo no [notebook](../../analise.py#L3249) explicitam a defasagem de ano e faixa. A [especificação anterior de Proteção](../2026-09-23_inclusao_dados_protecao/specification.md#L249) documenta o acumulado (D2) e a escolha da base territorial disponível (D9). O [relatório de Proteção](../../relatorio/latex/capitulos/04_protecao.tex#L44) mantém a faixa 0–4 e cita o Censo Data.Rio e o Sinan na figura do acumulado por RA. O histórico registra a implementação em `19d0e9f` e os ajustes das taxas por RA em `3580047`.

A metodologia vigente fica preservada. Para a eventual migração à série anual, a escolha entre população média, ano de referência e crianças-ano continua pendente em D3. A média e a soma das populações anuais aparecem nesta rodada como cenários simulados.

## Dependências externas e escopo

O CTPE precisa confirmar os filtros de atividade e atualização, a data de referência do recadastramento e o tratamento de datas ausentes. Se for aprovado um novo universo, calcular os totais via consulta direta autorizada ou receber a extração agregada equivalente. Uma série com pesos variáveis exigiria correspondência territorial validada entre 2010 e 2022 e fica fora desta rodada. A documentação atual não altera indicadores, scripts, artefatos oficiais ou publicações.

O [anexo da extração CTPE](extracao_ctpe.md) define a entrega agregada e o SQL proposto. Segundo a [constituição](../constitution.md), o planejamento só se encerra após o registro em commit de `specification.md`, `plan.md`, `tasks.md` e `validation.md` na branch de planejamento. A implementação depende desse marco e da aprovação do escopo.
