import pandas as pd 
import numpy as np
import polars as pl 
import matplotlib.pyplot as plt
from datetime import datetime
# pip install fastparquet # Para ler o arquivo parquet com o pandas, com o polars não precisa desta biblioteca instalada

# Tirar anotação cientifica do valor
pl.Config.set_fmt_float('full')

ENDERECO_DADOS = r'../Dados/'

try:
    print(f'Lendo arquivo Parquet')
    inicio = datetime.now()
    
    #with pl.StringCache(): # depreciado, não é mais usado

    # Leitura preguiçosa
    df_plano_execucao = (pl.scan_parquet(
        ENDERECO_DADOS + 'bolsa_familia.parquet') #Dados

        # Delimitar as Séries 
        .select(['NOME MUNICÍPIO', 'VALOR PARCELA'])

        .with_columns([
                pl.col('NOME MUNICÍPIO').cast(pl.Categorical) # Tecnica para faciliar o agrupamento, cria uma tabela de números, substituindo os nomes das cidades
        ])

        .group_by('NOME MUNICÍPIO') # Agrupamento
        .agg(pl.col('VALOR PARCELA').sum()) # Soma
        .sort('VALOR PARCELA', descending=True) # Ordenar

    )

    df_bolsa_familia = df_plano_execucao.collect()
    print(df_bolsa_familia)

    final = datetime.now()
    print(f'\nTotal de tempo gasto {final - inicio}')


except Exception as e:
    print(f'Erro ao ler o arquivo Parquet. {e}')
