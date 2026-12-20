from hyperframes.destaques_se import contexto_diario, narrate


def snapshot(partial=False):
    return {'generated_at': '2026-12-20T18:00:00-03:00' if partial else '2026-12-20T06:00:00-03:00',
            'forecast': {'primary_model': 'met_no',
                         'today': {'date': '2026-12-20', 'locations': [dict(id='a', name='Aracaju', max_c=32, rain_mm=8)]},
                         'tomorrow': {'date': '2026-12-21', 'locations': [dict(id='a', name='Aracaju', max_c=35, rain_mm=12)]}}}


def test_comparacao_e_destaques():
    text = contexto_diario(snapshot(), 'antes_de_sair')
    assert '32 graus hoje para 35 graus amanhã' in text
    assert 'calor se destaca em Aracaju' in text
    assert '8 milímetros' in text


def test_dia_parcial_nao_compara_maxima_incompleta():
    assert 'graus hoje para' not in contexto_diario(snapshot(True), 'amanha_no_estado')


def test_dia_parcial_usa_dois_valores_oficiais():
    s = snapshot(True)
    s['forecast']['today']['locations'][0]['inmet'] = {'temp_max': 30}
    assert 'graus hoje para' not in contexto_diario(s, 'amanha_no_estado')
    s['forecast']['tomorrow']['locations'][0]['inmet'] = {'temp_max': 34}
    assert '30 graus hoje para 34 graus amanhã' in contexto_diario(s, 'amanha_no_estado')


def test_sem_dados_ou_datas_distantes_nao_inventa():
    assert contexto_diario({}, 'antes_de_sair') == ''
    s = snapshot()
    s['forecast']['tomorrow']['date'] = '2026-12-23'
    assert 'graus hoje para' not in contexto_diario(s, 'antes_de_sair')


def test_quadro_preserva_cidades_e_recebe_contexto():
    beat = {'tipo': 'resumo', 'dados': {'cidades': [{'nome': 'Aracaju', 'max': 32}]}}
    result = narrate([beat], snapshot(), 'antes_de_sair')[0]
    assert result['dados'] == beat['dados']
    assert 'a máxima prevista é de 32 graus' in result['fala']
    assert '35 graus amanhã' in result['fala']
    assert 'fala' not in beat
