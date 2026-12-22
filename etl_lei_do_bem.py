import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DB_USER = os.getenv("POSTGRES_USER", "admin_pdi")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "senha_segura_pdi")
DB_NAME = os.getenv("POSTGRES_DB", "auditoria_leidobem")
DB_HOST = "localhost"
DB_PORT = "5432"

engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

# 1. GERAR PLANILHA BRUTA DE FOLHA CLT (REGIME INCORRIDO - IN RFB 1.187/2011, ART. 5º)
folha_clt = [
    {"matricula": "CLT-101", "colaborador": "Dra. Camila Mendes", "titulacao": "Doutorado", "cargo": "Arquiteta de IA", "salario_base": 16500.00, "ferias_13_pago_mes": 0.00, "beneficios_remuneracao_indireta": 1450.00, "horas_contratuais_mes": 220, "horas_apontadas_pdi": 220, "exclusivo_pdi": True, "projeto_vinculado": "Motor de Otimização Logística com IA", "mes_ref": "2026-01"},
    {"matricula": "CLT-102", "colaborador": "Me. Rafael Torres", "titulacao": "Mestrado", "cargo": "Cientista de Dados Sênior", "salario_base": 13000.00, "ferias_13_pago_mes": 4333.33, "beneficios_remuneracao_indireta": 1450.00, "horas_contratuais_mes": 220, "horas_apontadas_pdi": 220, "exclusivo_pdi": True, "projeto_vinculado": "Motor de Otimização Logística com IA", "mes_ref": "2026-01"},
    {"matricula": "CLT-103", "colaborador": "Lucas Oliveira", "titulacao": "Pós-Graduação", "cargo": "Engenheiro de Dados Pleno", "salario_base": 9800.00, "ferias_13_pago_mes": 0.00, "beneficios_remuneracao_indireta": 1280.00, "horas_contratuais_mes": 220, "horas_apontadas_pdi": 165, "exclusivo_pdi": False, "projeto_vinculado": "Motor de Otimização Logística com IA", "mes_ref": "2026-01"},
    {"matricula": "CLT-104", "colaborador": "Dr. Henrique Costa", "titulacao": "Doutorado", "cargo": "Pesquisador Criptografia", "salario_base": 18000.00, "ferias_13_pago_mes": 0.00, "beneficios_remuneracao_indireta": 1450.00, "horas_contratuais_mes": 220, "horas_apontadas_pdi": 220, "exclusivo_pdi": True, "projeto_vinculado": "Protocolo Zero-Trust Quântico", "mes_ref": "2026-02"},
    {"matricula": "CLT-105", "colaborador": "Me. Juliana Almeida", "titulacao": "Mestrado", "cargo": "Engenheira de Software", "salario_base": 11200.00, "ferias_13_pago_mes": 3733.33, "beneficios_remuneracao_indireta": 1280.00, "horas_contratuais_mes": 220, "horas_apontadas_pdi": 154, "exclusivo_pdi": False, "projeto_vinculado": "Protocolo Zero-Trust Quântico", "mes_ref": "2026-02"},
    {"matricula": "CLT-106", "colaborador": "Bruno Ferreira", "titulacao": "Graduação", "cargo": "Desenvolvedor Backend", "salario_base": 8200.00, "ferias_13_pago_mes": 0.00, "beneficios_remuneracao_indireta": 1280.00, "horas_contratuais_mes": 220, "horas_apontadas_pdi": 132, "exclusivo_pdi": False, "projeto_vinculado": "Plataforma Edge IoT Industrial", "mes_ref": "2026-03"},
    {"matricula": "CLT-107", "colaborador": "Mariana Santos", "titulacao": "Mestrado", "cargo": "Pesquisadora de Visão Computacional", "salario_base": 12500.00, "ferias_13_pago_mes": 0.00, "beneficios_remuneracao_indireta": 1450.00, "horas_contratuais_mes": 220, "horas_apontadas_pdi": 220, "exclusivo_pdi": True, "projeto_vinculado": "Plataforma Edge IoT Industrial", "mes_ref": "2026-03"},
    {"matricula": "CLT-101", "colaborador": "Dra. Camila Mendes", "titulacao": "Doutorado", "cargo": "Arquiteta de IA", "salario_base": 16500.00, "ferias_13_pago_mes": 5500.00, "beneficios_remuneracao_indireta": 1450.00, "horas_contratuais_mes": 220, "horas_apontadas_pdi": 220, "exclusivo_pdi": True, "projeto_vinculado": "Motor de Otimização Logística com IA", "mes_ref": "2026-03"},
]

arquivo_excel = "folha_pesquisadores_pdi.xlsx"
pd.DataFrame(folha_clt).to_excel(arquivo_excel, index=False)
print(f"[OK] Planilha detalhada de RH (IN RFB 1.187/2011) gerada: {arquivo_excel}")

# 2. PIPELINE ETL: COMPOSIÇÃO DE RUBRICAS CLT, EXPURGO DE REMUNERAÇÃO INDIRETA E CUSTO-HORA
df = pd.read_excel(arquivo_excel)

# Base salarial efetivamente paga/incorrida no mês (Salário + Férias/13º pagos)
base_salarial_incorrida = df["salario_base"] + df["ferias_13_pago_mes"]

# Encargos sociais e trabalhistas obrigatórios (IN RFB 1.187/2011, Art. 5º, I)
df["fgts_8_perc"] = (base_salarial_incorrida * 0.08).round(2)
df["inss_patronal_20_perc"] = (base_salarial_incorrida * 0.20).round(2)

# Custo Total Elegível Mensal (expurga integralmente beneficios_remuneracao_indireta: VA/VR/VT/Saúde - Art. 5º, § 3º)
df["custo_mensal_elegivel_clt"] = (base_salarial_incorrida + df["fgts_8_perc"] + df["inss_patronal_20_perc"]).round(2)

# Cálculo do Custo-Hora Real CLT e Rateio por Horas Apontadas em PD&I
df["custo_hora_clt"] = (df["custo_mensal_elegivel_clt"] / df["horas_contratuais_mes"]).round(2)
df["perc_dedicacao_pdi"] = (df["horas_apontadas_pdi"] / df["horas_contratuais_mes"]).round(4)
df["dispendio_pdi_alocado"] = (df["custo_hora_clt"] * df["horas_apontadas_pdi"]).round(2)
df["glosa_evitada_beneficios"] = (df["beneficios_remuneracao_indireta"] * df["perc_dedicacao_pdi"]).round(2)

# Regra Fiscal Lei 11.196/05 (Art. 19): 60% base + 20% adicional se dedicação exclusiva = 80%
df["aliquota_exclusao_fiscal"] = df["exclusivo_pdi"].apply(lambda x: 0.80 if x else 0.60)
df["valor_exclusao_irpj_csll"] = (df["dispendio_pdi_alocado"] * df["aliquota_exclusao_fiscal"]).round(2)

# Economia tributária líquida (25% IRPJ + 9% CSLL = 34%)
df["economia_tributaria_34_perc"] = (df["valor_exclusao_irpj_csll"] * 0.34).round(2)

df.to_sql("dispendios_rh_pdi", engine, if_exists="replace", index=False)
print("[OK] Tabela 'dispendios_rh_pdi' (IN RFB 1.187/2011 + expurgo de remuneração indireta) carregada.")

# 3. CONSOLIDAR PROJETOS (INCLUINDO REGRA DE PATENTE CONCEDIDA +20% - ART. 19 § 2º)
projetos_extra = [
    ("Protocolo Zero-Trust Quântico", True, "Desenvolvimento Experimental", 95, True, "Algoritmo pós-quântico inédito com patente concedida no INPI (+20% adicional Art. 19 § 2º)."),
    ("Plataforma Edge IoT Industrial", True, "Desenvolvimento Experimental", 82, False, "Arquitetura distribuída de baixa latência para telemetria preditiva em chão de fábrica."),
    ("Portal Interno de Chamados TI", False, "Atividade Rotineira / Não Elegível", 35, False, "Customização de sistema ERP existente sem incerteza tecnológica (não elegível).")
]

with engine.begin() as conn:
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS projetos_pdi_consolidado (
            id SERIAL PRIMARY KEY,
            nome_projeto VARCHAR(255),
            elegivel BOOLEAN,
            classificacao VARCHAR(100),
            pontuacao INT,
            patente_concedida BOOLEAN DEFAULT FALSE,
            parecer TEXT
        );
    """))
    conn.execute(text("TRUNCATE TABLE projetos_pdi_consolidado RESTART IDENTITY;"))
    conn.execute(text("""
        INSERT INTO projetos_pdi_consolidado (nome_projeto, elegivel, classificacao, pontuacao, patente_concedida, parecer)
        VALUES ('Motor de Otimização Logística com IA', TRUE, 'Desenvolvimento Experimental', 85, FALSE, 'Projeto auditado via Copilot Studio (TRI-0001): desafio tecnológico compatível com Lei 11.196/05.');
    """))
    for p in projetos_extra:
        conn.execute(text("""
            INSERT INTO projetos_pdi_consolidado (nome_projeto, elegivel, classificacao, pontuacao, patente_concedida, parecer)
            VALUES (:nome, :eleg, :classif, :pont, :pat, :par)
        """), {"nome": p[0], "eleg": p[1], "classif": p[2], "pont": p[3], "pat": p[4], "par": p[5]})

    # 4. HISTÓRICO COMPLEMENTAR DE NOTAS FISCAIS AUDITADAS (PRESERVANDO AUD-0001)
    notas_extra = [
        ("NF-2026-89", "12.345.678/0001-90", 32000.00, "Aprovada", "Serviços técnicos especializados de modelagem matemática aplicados ao projeto TRI-0001."),
        ("NF-2026-90", "98.765.432/0001-10", 14200.00, "Aprovada", "Consumo de infraestrutura Cloud GPU sob demanda para treinamento de redes neurais."),
        ("NF-2026-91", "45.123.789/0001-55", 64000.00, "Em Alerta", "Consultoria externa acima de R$ 50 mil exige relatório técnico comprobatório de horas."),
        ("NF-2026-92", "33.987.654/0001-22", 29800.00, "Glosada", "Aquisição de servidores físicos (Ativo Imobilizado - Art. 17) e licença perpétua de banco."),
        ("NF-2026-93", "11.222.333/0001-44", 19500.00, "Aprovada", "Protótipos e componentes eletrônicos de consumo para testes laboratoriais IoT.")
    ]
    for nf in notas_extra:
        conn.execute(text("""
            INSERT INTO auditoria_notas (numero_nf, cnpj_fornecedor, valor, status_auditoria, motivo)
            SELECT :nf, :cnpj, :val, :st, :mot
            WHERE NOT EXISTS (SELECT 1 FROM auditoria_notas WHERE numero_nf = :nf);
        """), {"nf": nf[0], "cnpj": nf[1], "val": nf[2], "st": nf[3], "mot": nf[4]})

print("[OK] Projetos (com regra de Patente +20%) e Notas Fiscais consolidados com sucesso!")
