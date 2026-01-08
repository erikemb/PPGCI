import re
import os
import time  # Necessário para o pause

# Nome do arquivo que você baixou
arquivo_html = 'SGCE - Sistema de Gestão de Certificados Eletrônicos da PRPPG.html'

def extrair_lista_validacao(termo_busca=""):
    try:
        if not os.path.exists(arquivo_html):
            print(f"Erro: O arquivo '{arquivo_html}' não foi encontrado na pasta.")
            return

        with open(arquivo_html, 'r', encoding='utf-8') as f:
            html = f.read()

        table_match = re.search(r'<table[^>]+id="data_table"[^>]*>(.*?)</table>', html, re.DOTALL)
        if not table_match:
            print("Tabela não encontrada no arquivo.")
            return

        table_body = table_match.group(1)
        linhas = re.findall(r'<tr[^>]*>(.*?)</tr>', table_body, re.DOTALL)
        
        resultados = []
        for linha in linhas[1:]:
            colunas = re.findall(r'<td[^>]*>(.*?)</td>', linha, re.DOTALL)
            if len(colunas) >= 8:
                nome = re.sub('<[^>]+>', '', colunas[2]).strip()
                titulo = re.sub('<[^>]+>', '', colunas[1]).strip()
                link_match = re.search(r'href="(https?://[^"]+/validar/[^"]+)"', colunas[7])
                link_validar = link_match.group(1) if link_match else "N/A"

                if termo_busca.lower() in titulo.lower() or termo_busca == "":
                    resultados.append(f"{nome} - {link_validar}")

        if resultados:
            print(f"\nSucesso! {len(resultados)} links encontrados.\n")
            for r in resultados:
                print(r)
        else:
            print("\nNenhum registro encontrado.")

    except Exception as e:
        print(f"Erro: {e}")

# --- EXECUÇÃO ---
print("@erikemb - Extrator de Links")
busca = input("Digite o título do projeto (ou Enter para tudo): ")
extrair_lista_validacao(busca)

# --- PAUSE DE 60 SEGUNDOS COM CONTADOR ---
print("\n" + "="*50)
print("O programa será fechado automaticamente em 60 segundos.")
print("Aproveite para copiar os links acima.")
print("="*50)

for i in range(60, 0, -1):
    print(f"Fechando em: {i}s...  ", end="\r") # O 'end=\r' faz o número atualizar na mesma linha
    time.sleep(1)

print("\nEncerrado.")