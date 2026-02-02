## sistema de analise de inventario


### 1. Arquitetura do sistema

1.1 Frontend: Interface Web (HTML5, CSS3, JavaScript Vanilla, Chart.js). Roda no navegador do usuário. Com um painel ADMIN 
1.2 Backend API: FastApi (Python). Serve os dados processados e KPIs.
1.3 Camada de Dados: SQLite + SQLModel (ORM). Armazena o inventário processado.
1.4 ETL (Extração): Scripts Python (Pandas) que leem planilhas Excel e populam o banco.


 O sistema irá tratar os dados de inventario vindo do Excel e migrar para um banco de dados, Tendo um painel de Admin para incluir informações e upar excel dos proximos inventarios. 
    -> O arquivo já seguirá o padrão predefinido para não haver erros
    -> o sistema deverá tratar os dados no Backend 

NO front end:
Ele terá um painel que os usuarios poderam acessar online, nele deve conter os graficos, juntamente com alguns comentarios inclusos pelo usuario admin diretamente no painel admin. 
Os graficos deveram ser interativos e responsivos, com graficos fluidos e atuais.


2. Lógica Passo a Passo
Fase 1: ETL (Processamento de Dados) - 

src/processamento.py
O script foi desenhado para ingerir dados brutos de planilhas Excel não padronizadas e estruturá-los.

Leitura de Produto Acabado (PA):

Itera sobre abas conhecidas: PA_SP e PA_MG.
Itera sobre abas conhecidas: PI_SP e PI_MG
Itera sobre abas conhecidas: MP_SP e MP_MG 
Limpeza: Remove caracteres como 'R$' e espaços de colunas numéricas.
Normalização: Padroniza os nomes das colunas (ex: 'Codigo' vs 'Código') para um modelo único no banco.
Armazenamento: Salva na tabela 

ProdutoAcabado
 com a tag da filial ('SP', 'MG', ou outra filial existente).
Leitura de Custos de Formação:

Lê a aba CUSTO SP.
Tratamento de Encoding: Corrige erros comuns de charset (ex: 'AlumÃ\xadnio' -> 'Aluminio').
Composição: Extrai custos específicos de commodities (Cobre, PVC, Alumínio) para permitir simulações futuras.
Histórico: Salva com uma chave composta (codigo + ID ( Utilizaremos= INV_Mes_Ano( INV_01_2026))) para permitir análise de evolução temporal.
Fase 2: Regras de Negócio e Visualização - 

src/views.py
Aqui reside a inteligência do sistema, transformando dados brutos em informações de negócio.

Consolidação (Joins):

Criar uma tabela a parte e realizar o Joins nela, nome da tabela " pa_class_custo_formacao"
Utilizando o "ID" e o "codigo" iremos realizar o Joins

Une 

ProdutoAcabado -> colunas (data, pedido, NF, Local, Folha, Acodicionamento, lance, metros, quant_total(lance * metros), codigo, descricao)
 com 

Classificacao  -> colunas ( codigo, classificacao)
 (ABC/FMR) pelo código.
Une o resultado com 

CustosFormacao -> colunas ( codigo, p_venda, p_custo, cobre, aluminio, pvc, HEPR )
 usando codigo E ID/referencia.
    N
Logica do cobre, pvc e hepr contido:
        codigo == codigo e id == id:
                quantida * cobre
                quandidade * pvc
                quantidade * hepr
                quantidade * aluminio

Lógica de Valoração (CRÍTICO):

        codigo == codigo e id == id:
                quantidade * p_custo
                quantidade * p_venda

Define o preço unitario e total de cada item.
Regra Geral: Se existe um Custo Formado (Técnico) na tabela de custos, ele tem prioridade sobre o custo contábil( custo contábil =  custo que vem na aba de PA )
Quando não ter um custo definido, informar para ser ajustado manualmento no painel admin:


Lógica Aplicada: Se codigo == codigo e ID == ID  , o sistema realiza o merge na nova tabela 
Resultado: tabelas com os dados concatenados
Cálculo de Valuation:

Valuation = Quantidade * Custo_Unitário

Fase 3: API Backend - 

src/api.py
A API expõe 3 endpoints principais para o frontend:

GET /dados: Retorna o dataset completo (com valuation já calculado) em JSON.
GET /kpis: Realiza agregações no servidor (Somas totais, Custo Médio, Resumo por Filial) para carregar o dashboard rapidamente.
GET /historico: Agrupa o valuation total por data de arquivo para alimentar o gráfico de evolução temporal.
Fase 4: Frontend Interativo - 


O frontend não é apenas passivo; ele possui lógica de reprocessamento local.


 O sistema também irá gerar relatórios de inventario, como por exemplo:

Painel 1 - Nome: Analise geral:

1.1 Resumo de Valor Total do Inventario, incluindo por Filial ( Filial Jandira SP e Varginha MG = total geral)
1.2 grafico pizza com distrubuição de valor e proporção em % por filial
1.3 Comparativo em tabala com os meses valores total e peso do cobre total por mes
1.4 Espaço para comentarios do admin
Indicadores de Performance: Exibir a variação. exemplo:  variação redução de 7% em Jandira e 11% em Varginha.

Painel 2 - Nome: Analise mensal e Anual Geral:

 Grafico 1 = Evolução do valor do inventario ao longo do tempo ( do ultimo ano ) -> Linha de tendencia com a % da variação entre o mes anterior 
 Grafico 2 = Evolução do Ano vigente
 Grafico 3 = Comparativo mensal do valor do inventario com o ano anterior mes a mes 
 
 modelos dos graficos 1,2,3 = grafico de linhas com os meses embaixo, Valores descrito em R$ em baixo do mes. 
 e uma linha comparativa entre o ano anterior e o ano atual.


 Painel 3 - Nome: Analise Geral mensal e anual por Tipo de produto: 


 Grafico 1 = Materia prima valor 
 Grafico 2 = PI Valor 
 Grafico 3 = PA Valor 


 Painel 4 -  Nome: Materia Prima: 

 Grafico 1: Comparativo Matéria - Prima Por Unidade
 Card Principal: Valor Total Geral vs o mês anterior: 
 Card Segudario: Quandidade de cobre vs cobre do mes anterior
         Grafico em modelo de barras com tabela comparando -> cobre vs cobre, Polimeros vs Pilimeros, Embalagens
         Tabela comparando valor e quantidade mes a mes

Painel 5 - Nome: Produto intermediario: 
Card Principal: Valor total por filial e valo total 
Card de comparação com o mes anterior por Filial
        Tabela por setor: Valor, quantidade de cobre e Polimero


Painel 6 -  Nome: Produto acabado
Card com total geral
Card com total de Cobre contido
Card com metragem total
Graficos:
        1. Total por status ( Produto em separação, Faturado e Estoque) Pizza
                1.1 grafico em pizza por status
        2. Top 10 em valor 
        3. Top 10 em Metragem
        4. total Por Classificação ABC/FMR
        5. Valor e metragem agregado em cada Classificação ABC/FMR
        6. Quandidade e valor de lances abaixo de 100 mts
Tabela da base analitica. 


