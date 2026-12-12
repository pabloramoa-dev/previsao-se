"""Camada complementar para o quadro regional existente de Sergipe."""
import html
import json
import re
import unicodedata
from pathlib import Path

def norm(s):
    return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()).strip()

def periodo(l):
    labels=['madrugada','manhã','tarde','noite']
    rows={int(r['time'][11:13]):r['precipitation'] for r in l.get('hourly') or [] if r.get('precipitation') is not None}
    if len(rows)==24:
        # Precipitação horária acumulada na hora anterior. Não inventar a última hora.
        totals=[sum(rows[h] for h in range(i+1,min(i+7,24))) for i in range(0,24,6)]
        if max(totals)>0:
            best=[label for label,v in zip(labels,totals) if abs(v-max(totals))<.001]
            return 'Chuva · '+' e '.join(best) if len(best)<=2 else 'Chuva ao longo do dia'
    peak=(l.get('rain_window') or {}).get('peak_hour')
    if peak: return 'Chuva · '+labels[int(peak[:2])//6]
    if l.get('rain_mm')==0 and not l.get('rain_probability_pct'): return 'Sem chuva prevista'
    return 'Chuva sem hora definida' if (l.get('rain_mm') or 0)>0 else 'Horário indefinido'

def cards(p,snap,partial):
    fc=snap['forecast']
    night=p['formato']=='amanha_no_estado'
    target=fc.get('tomorrow' if night else 'today') or {}
    if target.get('date')!=p['data_previsao']: return []
    locations={norm(l['name']):l for l in target['locations']}
    today={norm(l['name']):l for l in fc['today']['locations']}
    out=[]
    for j,c in enumerate(p['cenas']):
        if c['tipo']!='quadro': continue
        cities=p['batidas'][c['batidas'][0]]['dados']['cidades']
        end=p['cenas'][j+1]['ini'] if j+1<len(p['cenas']) else p['dur']
        start=max(c['ini']+.45,4.95)
        words=[w for w in p['palavras'] if c['ini']<=w['s']<end]
        text=[norm(w['w']) for w in words]
        entries=[]
        for i,city in enumerate(cities):
            name=norm(city['nome'])
            loc=locations.get(name)
            if not loc: continue
            temp=city.get('max')
            old=today.get(name,{})
            ref=old.get('max_c') if night else None
            if partial and night: ref=(old.get('inmet') or {}).get('temp_max')
            comparison=''
            if temp is not None and ref is not None:
                delta=round(temp)-round(ref)
                comparison=f'{abs(delta)}°C a '+('mais' if delta>0 else 'menos')+' que hoje' if delta else 'Máxima igual à de hoje'
            parts=name.split()
            time=next((w['s'] for k,w in enumerate(words) if text[k:k+len(parts)]==parts),None)
            entries.append(dict(row=i,city=city['nome'],time=time,period=periodo(loc),comparison=comparison))
        if not entries or end-start<.85: continue
        mentioned=sorted([e for e in entries if e['time'] is not None],key=lambda e:e['time'])
        if len(mentioned)==len(entries) and all(b['time']-a['time']>1 for a,b in zip(mentioned,mentioned[1:])):
            entries=mentioned
            times=[start]+[e['time'] for e in entries[1:]]
        else:
            times=[start+(end-start)*i/len(entries) for i in range(len(entries))]
        for entry,t,z in zip(entries,times,times[1:]+[end]):
            if z-t>.48: out.append(dict(entry,scene=c['id'],start=t,end=z))
    return out

def enrich(page,p,snap,partial=False):
    items=cards(p,snap,partial)
    if not items: return page
    art=json.loads(Path(__file__).with_name('efeitos.json').read_text())
    def img(key,style):
        return f'<img alt="" class="se-{key}" style="position:absolute;{style}" src="data:image/png;base64,{art[key]}">'
    icon=img('halo','width:160px;left:-16px;top:0;mix-blend-mode:screen;opacity:.33')+img('sun','width:102px;left:8px;top:21px')
    content=[]
    for k,v in enumerate(items):
        rain=v['period'].startswith('Chuva')
        detail=img('cloud','width:174px;left:-7px;top:42px')+f'<div class="se-drops" style="position:absolute;left:9px;top:104px">{art["rain"]}</div>' if rain else ''
        content.append(f"""<div id="se{k}" style="opacity:0;position:absolute;z-index:312;left:510px;top:1228px;width:493px;height:212px;background:#0e1d2c;border:4px solid #285571;border-radius:24px;font:700 33px BarlowCB,sans-serif;color:white;display:flex;align-items:center;padding:10px 8px 10px 158px">
        {icon if rain or v['period']=='Sem chuva prevista' else img('cloud','width:150px;left:0;top:52px')}{detail}
        <div style="line-height:1.16"><div style="color:#ffd166">{html.escape(v['city'])}</div><div style="color:#91dcff">{v['period']}</div><div style="font-size:29px">{v['comparison']}</div></div></div>""")
    js="""
    const frames=ANGLES;
    ITEMS.forEach((it,i)=>{
      const el=document.getElementById("se"+i), row=qa(it.scene,".qd-linha")[it.row];
      const t=it.start, d=it.end-t, step=Math.min(.42,d*.32)/16;
      tl.to(el,{opacity:1,duration:.13},t);
      tl.to(el,{opacity:0,duration:.13},it.end-.13);
      tl.to(row,{boxShadow:'inset 0 0 0 3px #ffd166',duration:.12},t);
      tl.to(row,{boxShadow:'inset 0 0 0 0px transparent',duration:.12},it.end-.12);
      const sun=el.querySelector('.se-sun'), drops=el.querySelector('.se-drops');
      if(sun)tl.to(sun,{rotation:55,duration:d,ease:'none'},t);
      if(drops)tl.fromTo(drops,{y:-12,opacity:.5},{y:12,opacity:1,duration:.38,repeat:Math.max(0,Math.floor(d/.38)-1),ease:'none'},t);
      for(let a=1;a<=16;a++){
        const motion={svgOrigin:ombro,duration:step,ease:'none'};
        tl.to('#ap-bracoD',{...motion,rotation:frames[a]*.89},t+(a-1)*step);
        tl.to('#ap-bracoD',{...motion,rotation:frames[16-a]*.89},it.end-(17-a)*step);
      }
    });
    """.replace('ANGLES',json.dumps(art['angles'])).replace('ITEMS',json.dumps([{k:v[k] for k in ('scene','row','start','end')} for v in items]))
    return page.replace('<div id="bancada"',''.join(content)+'<div id="bancada"').replace('if (dado) {','if (dado && c.tipo !== "quadro") {').replace('window.__timelines["main"] = tl;',js+'window.__timelines["main"] = tl;')

def narrate(beats):
    """Tempo de leitura para cada linha, com a mesma ordem e máximas do quadro."""
    result=[]
    for beat in beats:
        rows=(beat.get('dados') or {}).get('cidades') if beat.get('tipo')=='resumo' else None
        if rows and all(isinstance(r.get('max'),(float,int)) and r.get('nome') for r in rows):
            text=' '.join(f"{r['nome']}, {round(r['max'])} graus." for r in rows)
            beat=dict(beat,fala=text,legenda=text)
        result.append(beat)
    return result
