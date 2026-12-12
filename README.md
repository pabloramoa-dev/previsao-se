# Previsão SE

Pipeline meteorológico de Sergipe para @previsaosergipe. Inclui os 75 municípios, as seis regiões geográficas imediatas e as duas intermediárias do IBGE. A previsão municipal usa as coordenadas das sedes do projeto kelvins/municipios-brasileiros (MIT). A malha municipal em assets/se vem da API oficial do IBGE.

| Horário local | Edição |
| --- | --- |
| 06h | Bira, previsão do dia |
| 10h | Plantão de avisos oficiais do INMET e da Defesa Civil via IDAP |
| 18h | Bia, atualização e previsão de amanhã |

As duas edições apresentam Grande Aracaju e Litoral Norte, Litoral Sul, Baixo São Francisco, Agreste Central, Centro-Sul e Alto Sertão. O rodízio alterna os municípios destacados. O perfil editorial acompanha ressaca e ventos no litoral, cheias no São Francisco, calor, baixa umidade e estiagem no Sertão.

O plantão gera Reel e tenta replicar em Story quando existe aviso oficial elegível. Até dez municípios são narrados pelo nome. Acima disso, a narração informa a quantidade. O vídeo diário usa o quadro regional e o cenário de litoral. A malha está disponível para uso cartográfico.

## Ativação

Valide o CI, a coleta e o plantão simulado. Configure IG_USER_ID e IG_ACCESS_TOKEN da conta profissional, defina EXPECTED_IG_USERNAME=previsaosergipe e rode Token Health. Para publicação com o repositório privado, configure a entrega de mídia por URL acessível à Meta antes de definir AUTOMATION_ENABLED=true. O perfil e o serviço de atendimento a comentários são vinculados separadamente.

## Validação

```bash
python -m scripts.validar_estado
python -m scripts.se.validar_territorio
python scripts/isolation_guard.py
python -m pytest -q
```
