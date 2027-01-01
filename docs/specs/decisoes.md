# Decisões tomadas durante a execução

## Dados e limpeza
- **Limpeza refeita em SQL** (`sql/01_staging.sql`) com as mesmas regras do projeto `retail-sales-eda`. Conferência cruzada: 1.811.005 compras e R$ 282,2 milhões de receita, idênticos aos do projeto 1.
- **Nome do cliente nunca entra no banco.** O id original vira um código anônimo (`C000001`...), em ordem alfabética do id original.
- **Valores extremos mantidos**, como no projeto 1 (representam 12% da receita).

## Segmentação
- **Quintis com `NTILE(5)`** e desempate por `cliente_id`, para o resultado ser o mesmo a cada execução (há teste para isso). Em frequência há muitos empates; o desempate por id os separa de forma arbitrária, mas estável.
- **Sete segmentos, sem "Outros".** A proposta inicial tinha seis regras e deixava combinações sem grupo (nota de recência 3 com poucas compras, e recência 2 com frequência e valor baixos). Adicionamos **"Precisam de atenção"** (R = 3 e F ≤ 3) e fizemos **"Perdidos"** valer para R ≤ 2, F ≤ 2 e V ≤ 2, de modo que toda combinação cai em um grupo.
- **Data de referência 31/12/2024**, gravada na tabela `parametros` (nunca `date('now')`). Só compras até essa data entram.
- **Todos os clientes têm 2 compras ou mais**, então a frequência mínima observada é 2.

## Robustez
- A comparação com 30/06/2024 mostrou que só 58% dos clientes ficam no **mesmo segmento exato**, porque as notas são relativas (quintis). Em blocos maiores a estabilidade é alta: 68% dos ativos seguem ativos e 81% dos parados seguem parados. Por isso o relatório recomenda ações por **bloco** e usa o segmento exato só para priorizar.
- **"Valor em risco"** foi medido de duas formas: receita histórica do segmento e compra anual média nos últimos 24 meses. Escolhemos não inventar uma "receita perdida", pois exigiria uma premissa de retorno que a base não sustenta.

## Relatório
- HTML único e offline, com Plotly embutido (cerca de 5 MB), no mesmo estilo do projeto 1.
- Grupos com menos de 30 clientes não são gravados no perfil nem exibidos.
- Ações por segmento ficam em `src/acoes.py`; os números vêm sempre das tabelas SQL.
