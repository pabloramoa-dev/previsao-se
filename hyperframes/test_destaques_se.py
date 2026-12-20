import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('destaques_se',Path(__file__).with_name('destaques_se.py'))
se=importlib.util.module_from_spec(spec)
spec.loader.exec_module(se)

def test_regional():
    city=dict(nome='Propriá',max=34)
    original=dict(tipo='resumo',dados=dict(cidades=[city]))
    beat=se.narrate([original])[0]
    assert 'fala' not in original and beat['fala']=='Em Propriá, a máxima prevista é de 34 graus.'
    p=dict(formato='amanha_no_estado',data_previsao='2026-12-12',dur=11,batidas=[beat],
           cenas=[dict(tipo='quadro',batidas=[0],ini=6,id='q')],palavras=[dict(s=6,w='Propriá,')])
    fc=dict(today=dict(locations=[dict(name='Propriá',max_c=35)]),
            tomorrow=dict(date=p['data_previsao'],locations=[dict(name='Propriá',rain_window={'peak_hour':'15:00'})]))
    snap=dict(forecast=fc)
    row=se.cards(p,snap,False)[0]
    assert row['comparison']=='1°C a menos que hoje' and 'tarde' in row['period']
    assert not se.cards(p,snap,True)[0]['comparison']
    assert se.periodo(dict(rain_mm=0))=='Sem chuva prevista'
    assert se.periodo({})=='Horário indefinido'
    p['cenas']=[]
    assert se.enrich('original',p,snap)=='original'
