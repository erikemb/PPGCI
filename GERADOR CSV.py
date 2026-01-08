import pandas as pd
import os
import csv

def formatar_periodo(texto):
    """Converte '01/10/2024 a 30/09/2025' para 'outubro de 2024 a setembro de 2025'"""
    meses_pt = {
        '01': 'janeiro', '02': 'fevereiro', '03': 'março', '04': 'abril',
        '05': 'maio', '06': 'junho', '07': 'julho', '08': 'agosto',
        '09': 'setembro', '10': 'outubro', '11': 'novembro', '12': 'dezembro'
    }
    try:
        if pd.isna(texto) or ' a ' not in str(texto):
            return texto
        partes = str(texto).split(' a ')
        novo_periodo = []
        for p in partes:
            data_limpa = p.strip()
            if '/' in data_limpa:
                partes_data = data_limpa.split('/')
                m = partes_data[1]
                a = partes_data[2]
                novo_periodo.append(f"{meses_pt.get(m, m)} de {a}")
            else:
                novo_periodo.append(data_limpa)
        return " a ".join(novo_periodo)
    except:
        return texto

def gerar_arquivos():
    # --- ALTERAÇÃO AQUI: Busca qualquer arquivo .xls ou .xlsx na pasta ---
    print("Buscando arquivos na pasta...")
    arquivos_na_pasta = [f for f in os.listdir('.') if f.endswith(('.xls', '.xlsx'))]
    
    if not arquivos_na_pasta:
        print("ERRO: Nenhum arquivo .xls ou .xlsx foi encontrado na pasta.")
        input("\nPressione Enter para sair...")
        return

    # Seleciona o primeiro arquivo encontrado
    arquivo_entrada = arquivos_na_pasta[0]
    print(f"Arquivo identificado: {arquivo_entrada}")
    # ----------------------------------------------------------------------

    print(f"A processar: {arquivo_entrada}...")

    # 2. Carregar Excel (ignora as 8 linhas iniciais)
    # Se for .xls usa 'xlrd', se for .xlsx usa 'openpyxl'
    engine = 'xlrd' if arquivo_entrada.lower().endswith('.xls') else 'openpyxl'
    
    try:
        df = pd.read_excel(arquivo_entrada, skiprows=8, engine=engine)
    except Exception as e:
        print(f"Erro ao ler o Excel: {e}")
        input("\nPressione Enter para sair...")
        return
    
    # 3. Limpeza de dados
    df = df.dropna(subset=['NOME_PARTICIPANTE'])
    df = df[~df['NOME_PARTICIPANTE'].astype(str).str.contains(r'^\*', na=False)]
    df = df.replace(';', ' ', regex=True)

    # 4. Formatações
    df['PERÍODO_PARTICIPAÇÃO'] = df['PERÍODO_PARTICIPAÇÃO'].apply(formatar_periodo)
    df['CARGA_HORARIA TOTAL'] = df['CARGA_HORARIA TOTAL'].astype(str).str.replace('.0', '', regex=False) + " horas"

    # Mapeamento de colunas
    df = df.rename(columns={
        'TIPO_PARTICIPAÇÃO*': 'TIPO_PARTICIPACAO',
        'NÚMERO_REGISTRO': 'NUMERO_REGISTRO',
        'COORDENADOR_PROJETO': 'SERVIDOR_COORDENADOR',
        'CARGA_HORARIA TOTAL': 'CARGA_HORARIA',
        'PERÍODO_PARTICIPAÇÃO': 'PERIODO_PARTICIPACAO',
        'TÍTULO_PROJETO': 'NOME_PRO_PROJETO'
    })

    # Ajuste de segurança: caso a coluna mude de nome no seu Excel
    if 'TÍTULO_PROJETO' in df.columns:
         df = df.rename(columns={'TÍTULO_PROJETO': 'NOME_PROJETO'})
    else:
         df = df.rename(columns={'TÍTULO_PROJETO': 'NOME_PROJETO'}) # Mantém o original se já mapeado acima

    # --- CONFIGURAÇÃO DE COLUNAS ---
    colunas_coord = [
        'NOME_PARTICIPANTE', 'EMAIL_PARTICIPANTE', 'NUMERO_REGISTRO', 
        'CARGA_HORARIA', 'PERIODO_PARTICIPACAO'
    ]
    # Adiciona NOME_PROJETO se existir
    if 'NOME_PROJETO' in df.columns: colunas_coord.append('NOME_PROJETO')

    colunas_colab = [
        'NOME_PARTICIPANTE', 'EMAIL_PARTICIPANTE', 'TIPO_PARTICIPACAO', 
        'NUMERO_REGISTRO', 'SERVIDOR_COORDENADOR', 'CARGA_HORARIA', 
        'PERIODO_PARTICIPACAO'
    ]
    if 'NOME_PROJETO' in df.columns: colunas_colab.append('NOME_PROJETO')

    # Separar os dados
    df_coord = df[df['TIPO_PARTICIPACAO'].str.contains('Coordenador', case=False, na=False)][colunas_coord]
    df_colab = df[~df['TIPO_PARTICIPACAO'].str.contains('Coordenador', case=False, na=False)][colunas_colab]

    # 5. SALVAR CSV (PADRÃO ANSI / LATIN-1 / CP1252)
    save_config = {
        'index': False,
        'sep': ';',
        'encoding': 'cp1252',
        'quoting': csv.QUOTE_NONE,
        'escapechar': '\\',
        'lineterminator': '\r\n'
    }

    try:
        # Usa o nome do arquivo original para criar o nome do CSV de saída (opcional)
        nome_base = os.path.splitext(arquivo_entrada)[0]
        
        df_coord.to_csv(f'{nome_base} - COORDENADOR.csv', **save_config)
        df_colab.to_csv(f'{nome_base} - COLABORADOR.csv', **save_config)
        
        print("\n" + "="*40)
        print("SUCESSO! Ficheiros gerados corretamente.")
        print(f"- Criado: {nome_base} - COORDENADOR.csv")
        print(f"- Criado: {nome_base} - COLABORADOR.csv")
        print("="*40)
    except Exception as e:
        print(f"Erro ao salvar: {e}")

    input("\nProcesso finalizado. Pressione Enter para fechar...")

if __name__ == "__main__":
    print("@erikemb")
    gerar_arquivos()