# Anexo técnico — extração agregada do CadÚnico para o CTPE

## Entrega solicitada

Esta entrega é a alternativa quando a equipe do projeto não puder consultar diretamente todos os objetos necessários. O [plano](plan.md) detalha a rota de leitura direta. Os dois caminhos têm os mesmos requisitos de conciliação e privacidade.

Produzir um dicionário de metadados e tabelas agregadas protegidas para reconciliar o universo da carga e substituir a atribuição de bairro dos Correios nas saídas antigas. Usar **2026-07-10** como partição de referência da comparação histórica, se disponível. Caso tenha sido sobrescrita, informar isso e indicar a partição disponível e a origem do extrato. Uma reextração histórica e uma carga recente devem ser entregues separadamente. Na mesma execução, alinhar a partição de pessoas, famílias e situação cadastral. Registrar a versão da ponte CEP–bairro e da malha.

### Campos de origem

| Situação | Tabela ou dimensão | Campos e uso interno pelo CTPE |
|---|---|---|
| Conhecidos nas consultas | `silver_cadunico_geral` | `id_pessoa`, `id_familia`, `idade`, `grupo_idade`, `data_particao`, `cep`, `sexo`, `raca_cor`, `grupo_renda_pct`, `n_pessoas_familia`. Conferir os dois universos de idade, contar pessoas e famílias distintas e reproduzir os recortes existentes. |
| Conhecidos nas consultas | `silver_cadunico_pessoas` / `silver_cadunico_familias` | `p.id_familia`, `p.idade`, `p.faixa_etaria`, `f.id_familia`, `f.cep`, `f.data_particao`. A consulta de Inclusão e Moradia usa essas tabelas para atribuir o CEP da família. Confirmar como identificar a partição de pessoas caso haja mais de uma disponível. |
| Conhecidos nas consultas | `dim_bridge_ceps_bairros` e malha oficial do IPP | `cep`, `codigo_bairro`. Cruzar com `codbairro` da malha e obter RA e Área de Planejamento (AP). Informar versão e vigência do cruzamento. CAP é Área Programática de Saúde e fica fora da extração mínima do CadÚnico. |
| Registrados historicamente na bronze, a confirmar na carga disponível | `bronze_cadunico` ou fonte oficial equivalente | `estado_cadastral`, `ativo`, `data_ultima_atualizacao` e `data_cadastro`. Confirmar tipo, domínio, unidade cadastral, partição, chave de junção e significado de nulos. `data_cadastro` pode ajudar na auditoria, sem substituir a data de atualização. |

Os identificadores e CEPs acima são usados somente pelo CTPE no processamento interno. A entrega contém apenas resultados agregados e metadados. A consulta de arranjo familiar inclui todos os membros das famílias com ao menos uma criança na faixa. Para reproduzir o recorte publicado, aplicar a regra vigente de uma única adulta no domicílio com idade de adulto a partir de 18 anos, conforme `classifica_arranjo_familiar`. Qualquer uso de parentesco real requer confirmação separada.

### Universos, contagens e formato

- **Faixas:** 0–4 e 0–5 anos completos, com data de referência do cálculo da idade. Auditar a coerência de `idade` com `grupo_idade = '0-5'` na partição de julho. Para junho de 2026, caso seja usada como ponte histórica, verificar o rótulo então vigente `'0-6'` e usar a idade efetiva. A faixa 0–4 é subconjunto de 0–5. Proteger também a diferença entre as duas.
- **Cenários cadastrais:** carga *silver* como entregue, ativos e ativos atualizados. O último cenário depende de confirmar a regra de atividade e a proposta de atualização em até 24 meses, incluindo se a data-limite conta, a referência temporal e o destino de datas ausentes ou futuras. Informar se a carga já aplica cada condição. Quantificar registros excluídos, com atualização desconhecida ou com situação cadastral desconhecida para permitir conciliação segura. Comparar na mesma partição e com a mesma regra de idade. Se a *silver* já excluir registros, a comparação com o universo anterior à carga depende da fonte de origem.
- **Agregação mínima:** município, bairro oficial e os conjuntos protegidos de bairros pequenos em RA, AP ou município. Manter o total municipal diretamente da fonte e contabilizar, na conciliação, CEP ausente, CEP sem correspondência, ponte ambígua e código fora da malha. Atribuir um CEP de referência e no máximo um bairro por família. Se houver divergência, documentar e aplicar somente uma regra confirmada pelo CTPE. Entregar RA e AP completas apenas quando necessárias à conferência e quando a combinação com outras tabelas for segura.
- **Contagens mínimas:** linhas de crianças no grão validado da carga, para reproduzir o indicador, e famílias distintas com ao menos uma criança da faixa. O `id_pessoa` tinha duplicidades e um vazio na *silver* de julho de 2026. O CTPE deve informar a chave confiável de criança, se disponível, e comparar a contagem distinta com a de referência antes de qualquer mudança de método. Para reproduzir a tabela territorial existente, entregar meninas, crianças negras (pretas e pardas) e famílias com uma única pessoa adulta do sexo feminino, com casos, denominador vigente e complemento na unidade pertinente. Os denominadores vigentes são todas as crianças ou todas as famílias do recorte. Aplicar a proteção às três medidas em conjunto, inclusive à coluna de meninas, cujo mapa foi retirado.
- **Colunas da entrega:** `data_particao`, `data_referencia_idade`, `data_referencia_cadastral`, `cenario`, `faixa_etaria`, `indicador`, `unidade`, `nivel_territorial`, `codigo_territorial`, `rotulo_territorial`, `n_criancas`, `n_familias`, `n_casos`, `n_base_valida`, `n_complemento` e `situacao_divulgacao`, conforme aplicável. Fornecer a lista de códigos dos bairros integrantes de cada agrupamento liberado, sem contagens individuais, quando necessária para somar o denominador demográfico ou montar o mapa.
- **Proteção antes da entrega:** agregar com contagens completas internamente. Aplicar RA → AP → município e supressão residual, com o limiar de 20 para contagem, base e numerador ou complemento quando aplicável. Testar recuperação por diferença entre faixas, cenários, totais, categorias, conjuntos territoriais e saídas já públicas. Aplicar proteção complementar ou reter uma das desagregações se a diferença revelar uma célula protegida. Células suprimidas ficam vazias com indicação de supressão. Quantidades de auditoria que não possam ser divulgadas devem ser conferidas pelo CTPE, com registro agregado ou indicação de que o teste passou.

## Proposta SQL para revisão do CTPE

O rascunho abaixo cobre a contagem básica da *silver* de referência e segue a junção da consulta de Inclusão e Moradia. O filtro territorial do município deve ser confirmado com o CTPE antes do uso. A consulta final retorna somente totais municipais de 0–4 e 0–5 e serve para conciliação interna. O CTPE pode usar as CTEs para os demais agregados e aplicar a proteção conjunta antes de exportar. A disponibilidade da partição e o tipo de `data_particao` devem ser conferidos. Ausência da partição deve interromper a entrega.

```sql
WITH parametros AS (
    SELECT DATE '2026-07-10' AS particao
),
familias_cep AS (
    SELECT f.id_familia,
           CASE WHEN count(DISTINCT f.cep) = 1 THEN min(f.cep) END AS cep,
           count(DISTINCT f.cep) AS n_ceps
    FROM silver_cadunico_familias f
    JOIN parametros p ON f.data_particao::date = p.particao
    GROUP BY f.id_familia
),
ponte AS (
    SELECT cep, min(codigo_bairro) AS codigo_bairro,
           count(DISTINCT codigo_bairro) AS n_codigos
    FROM dim_bridge_ceps_bairros
    WHERE codigo_bairro IS NOT NULL
    GROUP BY cep
),
criancas AS (
    SELECT g.id_pessoa, g.id_familia, g.idade,
           CASE WHEN b.n_codigos = 1 THEN b.codigo_bairro END AS codigo_bairro,
           CASE
               WHEN f.n_ceps > 1 THEN 'cep_familiar_conflitante'
               WHEN f.cep IS NULL THEN 'sem_cep_familiar'
               WHEN b.n_codigos > 1 THEN 'ponte_ambigua'
               WHEN b.n_codigos IS NULL THEN 'sem_correspondencia'
               ELSE 'validar_na_malha'
           END AS situacao_bairro
    FROM silver_cadunico_geral g
    JOIN parametros p ON g.data_particao::date = p.particao
    LEFT JOIN familias_cep f ON f.id_familia = g.id_familia
    LEFT JOIN ponte b ON b.cep = f.cep
    WHERE g.grupo_idade = '0-5'
      AND g.idade BETWEEN 0 AND 5
),
faixas (faixa, idade_maxima) AS (
    VALUES ('0-4', 4), ('0-5', 5)
)
SELECT p.particao AS data_particao,
       'silver_entregue' AS cenario,
       x.faixa,
       count(*) AS n_criancas,
       count(DISTINCT c.id_familia) AS n_familias
FROM criancas c
JOIN faixas x ON c.idade <= x.idade_maxima
CROSS JOIN parametros p
GROUP BY p.particao, x.faixa
ORDER BY x.faixa;
```

Para estender o SQL, o CTPE deverá primeiro verificar o grão das linhas, a consistência de idade e família e as duplicidades ou ausências das chaves. Manter `count(*)` para a linha de base. Se uma chave de criança for validada, calcular a contagem distinta como controle e registrar a diferença. Para o agregado territorial, cruzar `codigo_bairro` com a malha oficial, validar códigos, somar contagens no nível desejado e recalcular famílias distintas nesse nível. Conciliar os subconjuntos na unidade correta. Para as variantes cadastrais, juntar dentro do CTPE a fonte confirmada de situação e atualização no nível cadastral aprovado. A condição proposta para o recorte atualizado é atividade confirmada e última atualização entre a data de referência menos `INTERVAL '24 months'` e a própria data de referência, inclusive, sujeita à validação do CTPE e do Léo. Registrar ausências separadamente. Os joins de situação e malha ficam para adaptação após confirmar as chaves, relações e regras vigentes.

Referências internas: [consulta principal](../../analise.py#L482), [carga de membros da família](../../primeira_infancia/cadunico.py#L116), [consulta com a ponte](../../primeira_infancia/cadunico.py#L515), [inventário histórico de campos](../2026-09-23_recortes_cadunico/specification.md#22-tabelas-e-campos-disponíveis) e [regras de privacidade](../constitution.md#6-privacidade-e-dados-sensíveis).
