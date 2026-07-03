import pandas as pd 
import numpy as np
import polars as pl 
import matplotlib.pyplot as plt
from datetime import datetime


ENDERECO_DADOS = r'../Dados/AuxilioBrasil/'

try:
    inicio = datetime.now()
    print(f'Obtendo os dados...')

    lista_arquivos = ['202201_AuxilioBrasil.csv', '202202_AuxilioBrasil.csv', '202203_AuxilioBrasil.csv']

    df_auxilio_brasil = None

    for arquivo in lista_arquivos:
        print(f'\nProcessando os arquivos: {arquivo}')

        df = pl.read_csv(ENDERECO_DADOS + arquivo, separator=';', encoding='iso-8859-1')

        if df_auxilio_brasil is None:
            df_auxilio_brasil = df
        else:
            df_auxilio_brasil = pl.concat([df_auxilio_brasil, df])

        del df

    df_auxilio_brasil = df_auxilio_brasil.with_columns(pl.col('VALOR PARCELA').str.replace(',', '.').cast(pl.Float64))

    print(df_auxilio_brasil.head())
    print(df_auxilio_brasil.shape)

    final = datetime.now()

    print(f'\nIniciando a gravação do arquivo Parquet..')
    df_auxilio_brasil.write_parquet(ENDERECO_DADOS + 'auxilio_brasil.parquet')

    print(f'\n Arquivo salvo com sucesso!!!')
    
    print(f'Tempo de Execução: {final - inicio}')

except Exception as e:
    print(f'Erro ao obter os dados.. {e}')


try:
    print(f'Lendo arquivo Parquet')
    inicio_execucao = datetime.now()
    df_plano_execucao = (
        pl.scan_parquet(ENDERECO_DADOS + 'auxilio_brasil.parquet')
        .select(['NOME MUNICÍPIO', 'VALOR PARCELA'])
        .with_columns([pl.col('NOME MUNICÍPIO').cast(pl.Categorical)])
        .group_by('NOME MUNICÍPIO') 
        .agg(pl.col('VALOR PARCELA').sum()) 
        .sort('VALOR PARCELA', descending=True))

    df_auxilio_brasil = df_plano_execucao.collect()
    print(df_auxilio_brasil)

    final_execucao = datetime.now()
    print(f'\nTotal de tempo gasto {final_execucao - inicio_execucao}')

except Exception as e:
    print(f'Erro ao ler o arquivo Parquet. {e}')