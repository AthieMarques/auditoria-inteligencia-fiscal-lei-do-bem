# 🛡️ Auditoria Preventiva & Inteligência Fiscal — Lei do Bem (Lei 11.196/05)

> **Ecossistema ponta a ponta de Inteligência Artificial Agêntica, Automação de Processos (n8n + MCP), Engenharia de Dados (Python ETL + PostgreSQL) e Business Intelligence (Power BI) aplicado à gestão de incentivos fiscais de PD&I.**

🎥 **[Assista à Demonstração Completa em Vídeo (2m40s) — Agente IA, n8n, Python ETL e Power BI]([https://drive.google.com/drive/u/0/search?q=auditoria](https://drive.google.com/file/d/1KrOpufIWzkSSQWFJ8mQY8Mnx1seT_lrN/view?usp=sharing))**

![Dashboard Executivo Power BI](docs/dashboard_powerbi.png)

---

## 🎯 1. O Problema de Negócio (Visão Executiva)

A **Lei do Bem (Lei nº 11.196/2005)** permite que empresas no regime de Lucro Real deduzam de **60% a 100%** dos dispêndios com Pesquisa, Desenvolvimento e Inovação (PD&I) da base de cálculo do **IRPJ e da CSLL**.

No entanto, na prática corporativa, as empresas enfrentam **três grandes gargalos**:
1. **Risco de Glosa Técnica:** Submeter projetos rotineiros (como atualização de ERP ou manutenção) como se fossem inovação tecnológica, contrariando o **Manual de Frascati** e o **Guia Prático do MCTI**.
2. **Risco de Glosa Contábil e Fiscal:** Lançar compras de equipamentos (ativo imobilizado, como notebooks e servidores) ou benefícios indiretos de RH (vale-alimentação/transporte) como custeio direto, violando o **Art. 17 da Lei 11.196/05** e a **IN RFB nº 1.187/2011**.
3. **Processos Manuais e Descentralizados:** Planilhas de folha de pagamento desconectadas dos pareceres técnicos e das notas fiscais auditadas, dificultando a prestação de contas anual no **FORMP&D**.

### 💡 A Solução Desenvolvida
Construí uma plataforma integrada que atua como um **Auditor Preventivo Digital**:
* **Camada Conversacional (IA):** Um agente especialista no **Microsoft Copilot Studio** avalia projetos pelos 4 pilares do MCTI e audita notas fiscais antes do lançamento contábil.
* **Orquestração e Persistência (MCP + n8n + PostgreSQL):** Via **Model Context Protocol (MCP)**, o agente aciona fluxos automatizados no **n8n**, aplica regras de negócio e grava cada parecer com **número de protocolo rastreável** em banco relacional.
* **Engenharia de Dados e Cálculo Fiscal (Python ETL):** Um pipeline em Python lê a folha de pagamento CLT, calcula o custo-hora real, expurga rubricas não elegíveis e aplica os adicionais legais (dedicação exclusiva e patente concedida).
* **Tomada de Decisão (Power BI):** Um painel executivo consolida a economia tributária estimada (34% de IRPJ/CSLL) e o volume de glosas evitadas.

---

## 🏗️ 2. Arquitetura da Solução (Passo a Passo)

```text
┌─────────────────────────────┐      HTTPS / MCP      ┌─────────────────────────────┐
│  Microsoft Copilot Studio   │ ◄───────────────────► │      Cloudflare Tunnel      │
│ (Agente Consultor Lei Bem)  │                       │    (Ponte Segura Local)     │
└─────────────────────────────┘                       └──────────────┬──────────────┘
                                                                     │
                                                                     ▼
┌─────────────────────────────┐      SQL / ETL        ┌─────────────────────────────┐
│    PostgreSQL (Docker)      │ ◄───────────────────► │        n8n (Docker)         │
│  Base Relacional Auditada   │                       │  Regras Frascati & Glosa NF │
└──────────────┬──────────────┘                       └─────────────────────────────┘
               │
               ▼
┌─────────────────────────────┐      Direct/Import    ┌─────────────────────────────┐
│   Pipeline Python (Pandas)  │ ────────────────────► │      Power BI Desktop       │
│  Cálculo Custo-Hora & IRPJ  │                       │  Dashboard Executivo & DAX  │
└─────────────────────────────┘                       └─────────────────────────────┘
```

### Etapa 1: Infraestrutura Containerizada (Docker + PostgreSQL + n8n)
* Utilizei **Docker Compose** para orquestrar localmente dois serviços isolados e persistentes:
  * **PostgreSQL:** Armazena as tabelas de triagem técnica (`triagem`), auditoria de notas fiscais (`auditoria_notas`), projetos consolidados (`projetos_pdi_consolidado`) e dispêndios de RH (`dispendios_rh_pdi`).
  * **n8n:** Motor de automação responsável por receber requisições autenticadas (`X-API-Key`), processar validações e registrar logs auditáveis no banco.

### Etapa 2: Automação de Regras Fiscais e Protocolo MCP (n8n + Cloudflare)
* Configurei dois fluxos principais no n8n expostos como ferramentas via **Server Trigger (MCP)**:
  1. **Triagem Técnica (Manual de Frascati):** Avalia o escopo técnico em busca de evidências de *incerteza tecnológica* e *desenvolvimento experimental*, bloqueando atividades rotineiras e retornando um protocolo único (`TRI-0001`).
  2. **Auditoria de Notas Fiscais (Art. 17):** Classifica cada despesa em `Aprovada` (custeio elegível, como Cloud GPU sob demanda), `Em Alerta` (consultorias acima de R$ 50 mil que exigem relatório técnico) ou `Glosada` (ativo imobilizado, notebooks, servidores e licenças perpétuas), gerando protocolo (`AUD-0001`).
* **Cloudflare Tunnel:** Estabelece um túnel criptografado (`HTTPS`) para permitir que o Microsoft Copilot Studio comunique-se com o servidor MCP local sem expor portas da rede.

![Fluxo n8n 1](docs/fluxos_n8n1.png)
![Fluxo n8n 2](docs/fluxos_n8n2.png)
![Servidor MCP n8n](docs/fluxos_n8n_mcp3.png)

### Etapa 3: Agente Especialista no Microsoft Copilot Studio
* **Engenharia de Prompt & Governança:** O agente foi instruído a estruturar pareceres nos **4 pilares obrigatórios do FORMP&D/MCTI** (*Objetivo, Elemento Tecnologicamente Novo, Desafios Técnicos e Metodologia*).
* **Prevenção de Alucinações:** Regra estrita proibindo a invenção de números de protocolo caso a ferramenta de banco retorne falha, além de solicitar campos obrigatórios antes de executar chamadas externas.

![Triagem Técnica Copilot Studio - Parte 1](docs/agente_copilot_studio1.png)
![Triagem Técnica Copilot Studio - Parte 2](docs/agente_copilot_studio2.png)
![Auditoria de Notas Copilot Studio - Parte 3](docs/agente_copilot_studio3.png)
![Auditoria de Notas Copilot Studio - Parte 4](docs/agente_copilot_studio4.png)
![Auditoria de Notas Copilot Studio - Parte 5](docs/agente_copilot_studio5.png)

### Etapa 4: Pipeline ETL em Python (`etl_lei_do_bem.py`)
Desenvolvi um script em Python (`pandas` + `sqlalchemy`) que simula o fechamento contábil real da folha CLT:
1. **Regime Efetivamente Incorrido:** Considera apenas salário base, férias/13º efetivamente pagos no mês, **FGTS (8%)** e **INSS Patronal (20%)** para calcular o **Custo-Hora Real CLT** de cada pesquisador.
2. **Expurgo Preventivo (IN RFB 1.187/2011, Art. 5º, § 3º):** Isola e exclui verbas de remuneração indireta (vale-alimentação, vale-transporte e plano de saúde) antes do cálculo do benefício, registrando o valor como *Glosa Evitada em RH*.
3. **Incentivos Adicionais (Art. 19):**
   * **Exclusão Base:** 60% sobre os dispêndios elegíveis.
   * **Adicional de Dedicação Exclusiva (+20%):** Eleva a exclusão para **80%** para pesquisadores dedicados integralmente a PD&I.
   * **Adicional de Patente Concedida (+20%):** Identifica projetos com patente concedida no INPI.
4. **Economia Tributária Líquida:** Calcula o impacto real de **34%** (25% IRPJ + 9% CSLL) sobre a base de exclusão fiscal.

![Execução Pipeline Python ETL](docs/pipeline_python_etl.png)

### Etapa 5: Modelagem e Inteligência Visual (Power BI + DAX)
* **Modelagem Relacional:** Relacionamento `1:*` entre a dimensão de projetos e os dispêndios de RH.
* **Medidas DAX:** Criação de indicadores dinâmicos com `CALCULATE` para consolidar o **Total de Glosas Evitadas** (somando o expurgo preventivo da folha CLT às notas fiscais de ativo imobilizado bloqueadas na triagem).

---

## 🛠️ 3. Stack Tecnológica

| Camada | Ferramentas & Tecnologias |
| :--- | :--- |
| **IA Generativa & Agentes** | Microsoft Copilot Studio, Prompt Engineering, Model Context Protocol (MCP) |
| **Automação & Integração** | n8n, JavaScript (Nodes de Validação), Cloudflare Tunnel, Webhooks/REST |
| **Engenharia de Dados & ETL** | Python 3.12, Pandas, SQLAlchemy, OpenPyXL |
| **Banco de Dados & Infra** | PostgreSQL, SQL, Docker, Docker Compose |
| **Analytics & BI** | Power BI Desktop, DAX, Modelagem Dimensional |

---

## 🚀 4. Como Executar o Projeto Localmente

### Pré-requisitos
* Docker Desktop instalado e em execução
* Python 3.10+ instalado
* Power BI Desktop instalado

### Passo a Passo
1. **Clone o repositório:**
   ```bash
   git clone https://github.com/AthieMarques/auditoria-inteligencia-fiscal-lei-do-bem
   cd auditoria-inteligencia-fiscal-lei-do-bem
   ```


2. **Suba os contêineres (PostgreSQL + n8n):**
   ```bash
   docker-compose up -d
   ```

3. **Instale as dependências Python e execute o pipeline ETL:**
   ```bash
   pip install pandas openpyxl sqlalchemy psycopg2-binary python-dotenv
   python etl_lei_do_bem.py
   ```
   *Este comando gera a planilha `folha_pesquisadores_pdi.xlsx`, aplica as regras da IN RFB 1.187/2011 e popula todas as tabelas no PostgreSQL.*

4. **Abra o Dashboard no Power BI:**
   * Abra o arquivo `Auditoria_Inteligencia_Fiscal_Lei_do_Bem.pbix` no Power BI Desktop e clique em **Atualizar** (*Refresh*) para sincronizar com o banco local (`localhost:5432`).

---

## 👤 Autor

**Athie Marques** — Consultor Técnico de Inovação, Analista de Negócios e Dados  
*Conecte-se comigo no [LinkedIn](https://www.linkedin.com/in/athiê-marques-8a53a7216) para trocarmos experiências sobre IA aplicada a negócios, automação e análise de dados!*

