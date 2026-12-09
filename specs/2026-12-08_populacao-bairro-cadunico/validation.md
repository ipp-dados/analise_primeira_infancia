# Validação da rodada

## Simulação em memória — 2026-12-08

Base: CSV territorial do Censo 2022, tabela SIDRA 9606, extrato Ripsa de 24/09/2026, GeoJSON oficial, correspondência RA–CAP do projeto e sete CSVs Sinan de violência familiar. A simulação usou a biblioteca padrão do Python, sem executar o notebook ou baixar dados. Leu os CSVs Sinan após as seis linhas de metadados, excluiu a linha Total e usou zero para anos omitidos pelos arquivos, conforme a grade do pipeline.

### Pesos e diferença censitária

- **166** códigos únicos e coincidentes com a malha oficial. Os pesos somam **1,000000**, de **0,004836%** em Grumari (15) a **5,966333%** em Campo Grande (18.505).
- A soma das idades 0–4 na tabela municipal SIDRA 9606 é **310.648** (54.337 + 55.996 + 63.010 + 66.801 + 70.504). O agregado territorial é **310.157**. A diferença é **491 crianças**, ou **0,1581%** do total SIDRA. O CSV por bairro traz 0–4 em uma única coluna e as fontes locais não trazem uma tabela de conciliação por setor ou idade. A causa específica e a localização das 491 crianças permanecem indeterminadas. Dividir os pesos por 310.648 deixaria uma fração do total Ripsa sem alocação. Usar o próprio total territorial preserva a normalização, sem imputar essas 491 crianças.
- Os **26 anos de 2000 a 2025** foram distribuídos em **4.316 pares bairro–ano por faixa**, com agregações em **33 RAs** e **10 CAPs**. Para 0–4 e 0–5, o maior erro absoluto observado entre a soma dos territórios e o total Ripsa foi **5,82 × 10⁻¹¹ criança**, efeito de representação numérica.

| Ano | Base vigente 0–4 | Ripsa 0–4 | Ripsa 0–5 | Diferença da base para Ripsa 0–5 |
|---|---:|---:|---:|---:|
| 2000 | 310.157 | 497.379 | 598.322 | +92,91% |
| 2011 | 310.157 | 399.485 | 480.648 | +54,97% |
| 2021 | 310.157 | 375.330 | 457.280 | +47,44% |
| 2022 | 310.157 | 361.163 | 439.907 | +41,83% |
| 2023 | 310.157 | 344.963 | 423.739 | +36,62% |
| 2024 | 310.157 | 331.402 | 407.537 | +31,40% |
| 2025 | 310.157 | 320.791 | 393.073 | +26,73% |

### Sensibilidade da violência familiar

Em 2025, foram reproduzidas **1.756** notificações no vínculo mãe e **1.404** no vínculo pai. Com os mesmos numeradores, trocar o Censo fixo pela Ripsa territorial **0–4** reduz as taxas em **3,31%**. Incluir também os **72.282** habitantes estimados de 5 anos eleva o denominador de 320.791 para 393.073 e reduz as taxas em mais **18,39%** em relação ao cenário Ripsa 0–4. A redução combinada é de **21,09%**. O fator é comum aos territórios no mesmo ano, por construção. Em 2025, a ordem das taxas positivas por vínculo em cada nível se mantém, considerando valores antes de arredondar e de reaplicar classes cartográficas.

| Território de exemplo | Pop. vigente | Pop. 0–5 estimada | Mãe, casos | Mãe, taxa por mil vigente → simulada | Pai, casos | Pai, taxa por mil vigente → simulada |
|---|---:|---:|---:|---:|---:|---:|
| Joá (126) | 22 | 27,88 | 11 | 500,00 → 394,53 | 10 | 454,55 → 358,66 |
| RA 26 | 11.204 | 14.199,23 | 209 | 18,65 → 14,72 | 171 | 15,26 → 12,04 |
| CAP 5.2 | 43.986 | 55.745,02 | 531 | 12,07 → 9,53 | 472 | 10,73 → 8,47 |

O exemplo de Joá mostra a sensibilidade de uma taxa com denominador pequeno. A mudança de denominador não equivale a uma mudança na ocorrência registrada.

Para o grupo de outros vínculos em 2021–2025, a soma dos cinco arquivos reproduz **448** registros por vínculo, sujeitos a sobreposição. A população Ripsa estimada de 0–5 soma **2.121.536 crianças-ano** no território municipal, com média de **424.307,2** crianças. A referência fixa dá **1,4444 por mil** para o acumulado. Com a média, o resultado é **1,0558 por mil no período**. Com a soma, é **0,2112 por mil crianças-ano**. São unidades diferentes. A alternativa com média preserva a leitura acumulada e é a proposta para revisão.

## Critérios de aceite

### Revisão da implementação em 09/12/2026

- **Ambiente e testes.** Python 3.12.16 em `.venv/populacao312`. Os cinco testes de `test_populacao_territorial.py` passaram com `python -B -m unittest discover -s specs/2026-12-08_populacao-bairro-cadunico -p test_populacao_territorial.py -v`. Cobrem pesos, diferença censitária, cobertura e fechamento, perda e duplicidade de chaves, grade etária incompleta, população negativa ou ausente, total municipal nulo e o tratamento de denominador zero na taxa vigente.
- **Integração.** Jupytext 1.19.5 converteu `analise.py` de `py:percent` para notebook em memória, preservando tipos e conteúdo das células. As 179 células de código compilaram. A célula de exportação foi executada isoladamente após a importação do pacote e a leitura do extrato Ripsa versionado, com a consulta remota bloqueada.
- **CSV.** Duas execuções da célula produziram bytes idênticos entre si e aos três arquivos existentes em `tabelas_finais/`. Os arquivos têm chaves ano–território únicas e 4.316 linhas de bairro, 858 de RA e 260 de CAP. As agregações de bairro por RA e CAP conferem com os respectivos CSVs. Nos 26 anos e nos três níveis, o fechamento com o extrato Ripsa passou com tolerância absoluta de 10⁻⁶ pessoa. Em 2025, cada nível totaliza 320.791 habitantes de 0–4 e 393.073 de 0–5.
- **Indicadores vigentes.** A revisão do diff confirmou que os cálculos de violência familiar e CadÚnico foram preservados. As novas séries são usadas na célula de exportação. V3 mantém a evidência da simulação de 08/12, com os numeradores e cenários de taxas descritos acima. V5–V6 aguardam D3 e a integração correspondente.

| ID | Critério verificável | Situação |
|---|---|---|
| V1 | 166 chaves territoriais únicas, todas na malha, pesos positivos e soma a até 10⁻¹² de 1; diferença censitária de 491 reproduzida. | Confirmado na implementação e na simulação. |
| V2 | 26 anos nas duas faixas; 166 bairros, 33 RAs, 10 CAPs; diferença máxima de 10⁻⁶ pessoa em cada total anual e nível. | Confirmado na implementação, nos CSVs e na simulação. |
| V3 | Reproduzir 1.756 e 1.404 em 2025 e 448 no grupo de outros vínculos em 2021–2025; reproduzir as taxas de exemplo a duas casas. | Confirmado na simulação de 08/12. |
| V4 | Junções territoriais sem perdas nem duplicações; validar dados faltantes, valores negativos, cobertura de idades e denominador zero. | Confirmado na implementação da série e nos testes. |
| V5 | Conferir que a taxa anual usa o mesmo ano do numerador e a faixa aprovada, que 2026 parcial permanece fora e que a taxa municipal permanece igual. Para períodos acumulados, exibir a unidade aprovada. | Pendente de decisão e implementação. |
| V6 | Conferir tabela, mapa, legenda, fonte e textos com o valor calculado; preservar contagens e vínculo e recalcular taxas depois de somar numeradores e denominadores. | Pendente na implementação. |
| V7 | Testes sintéticos do plano passam e cobertura da ponte, códigos ambíguos e registros sem bairro aparecem na conciliação. | Pendente. |
| V8 | Confirmar partição, data de referência, versão da ponte, regra cadastral e tratamento de ausências. Para julho de 2026, comparar a carga 0–5 com o marco histórico de 200.784 crianças e 178.838 famílias e justificar divergências de fonte ou regra. Conciliar com e sem bairro no universo pertinente, verificar `0–4 ≤ 0–5` e, quando aplicável, `ativos atualizados ≤ ativos ≤ carga`. Validar o grão de criança e a contagem distinta de famílias. | Dependência externa. SQL revisado por leitura, sem execução. |
| V9 | Para cada recorte, conferir `casos + complemento = base` antes da proteção e verificar RA → AP → município e supressão residual. Em toda a entrega e em tabela, mapa, tooltip e download, testar se faixas sobrepostas, cenários, totais ou conjuntos permitem recuperar células abaixo de 20. | Pendente de recebimento e teste. |
| V10 | Na rota direta, confirmar conexão no banco autorizado, sessão somente de leitura, schemas e objetos qualificados, permissões de leitura e partições compatíveis. Validar o kernel com `psycopg` 3. Registrar o diagnóstico sem credenciais ou linhas individuais. Na rota alternativa, registrar qual acesso faltou e validar o extrato pelos critérios V7–V9. | Verificação local de configuração concluída em 08/12. Conexão e permissões ainda não testadas. |
