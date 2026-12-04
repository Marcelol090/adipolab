(() => {
  'use strict';
  const el = id => document.getElementById(id);
  const metrics = [['peso_kg','Peso','kg'],['cintura_cm','Cintura','cm'],['quadril_cm','Quadril','cm'],['coxa_cm','Coxa','cm']];
  const fields = {alimentacao:'Alimentação',medicamento:'Medicamento',gel_pomada:'Gel ou pomada',suplemento:'Suplemento',cha:'Chá',manipulado:'Manipulado',dispositivo:'Dispositivo',intercorrencia:'Intercorrência'};
  const months = Array.from({length:12}, (_,i) => new Intl.DateTimeFormat('pt-BR',{month:'long',timeZone:'UTC'}).format(new Date(Date.UTC(2027,i,1))));
  const titles = months.map(m => m[0].toUpperCase()+m.slice(1));
  const format = new Intl.NumberFormat('pt-BR',{minimumFractionDigits:1,maximumFractionDigits:1});
  const signed = new Intl.NumberFormat('pt-BR',{minimumFractionDigits:1,maximumFractionDigits:1,signDisplay:'exceptZero'});
  const files = ['resumo_anual.csv','medidas_mensais.csv','diario_simulado.csv','verificacao.json'];
  const decoder = new TextDecoder('utf-8',{fatal:true});
  let data;
  let version = 0;
  const node = (tag,text) => Object.assign(document.createElement(tag),{textContent:text});
  const option = (label,value) => new Option(label,value);
  const number = value => value === '' || value == null ? null : Number(value);
  function display(value,unit,delta=false) {
    const n = number(value);
    return n === null ? 'Sem medida' : (delta ? signed : format).format(n)+' '+unit;
  }
  // Read only the four supported entries from the simulation export. Never execute archive content.
  async function unzip(file) {
    if (file.size > 12*1024*1024) throw Error('O limite do pacote é 12 MB.');
    const bytes = new Uint8Array(await file.arrayBuffer());
    const view = new DataView(bytes.buffer);
    const u16 = i => view.getUint16(i,true), u32 = i => view.getUint32(i,true);
    let end = bytes.length-22;
    while (end>=0 && end>=bytes.length-65557 && u32(end)!==0x06054b50) end--;
    if (end<0 || u32(end)!==0x06054b50) throw Error('Arquivo ZIP inválido.');
    let cursor = u32(end+16);
    const out = new Map();
    for (let i=0;i<u16(end+10);i++) {
      if (u32(cursor)!==0x02014b50) throw Error('Índice do ZIP inválido.');
      const size = u32(cursor+20), raw = u32(cursor+24), length = u16(cursor+28);
      const name = decoder.decode(bytes.subarray(cursor+46,cursor+46+length));
      const offset = u32(cursor+42), method = u16(cursor+10);
      cursor += 46+length+u16(cursor+30)+u16(cursor+32);
      if (!files.includes(name)) continue;
      if (out.has(name) || raw>4*1024*1024 || u32(offset)!==0x04034b50) throw Error('Entrada de dados inválida.');
      const start=offset+30+u16(offset+26)+u16(offset+28);
      if (start+size>end || ![0,8].includes(method)) throw Error('Compressão incompatível.');
      let stream=new Blob([bytes.subarray(start,start+size)]).stream();
      if (method===8) stream=stream.pipeThrough(new DecompressionStream('deflate-raw'));
      const chunks=[]; let total=0;
      const reader=stream.getReader();
      for (;;) {
        const {done,value}=await reader.read();
        if (done) break;
        total+=value.length;
        if (total>raw) { await reader.cancel(); throw Error('Tamanho inconsistente.'); }
        chunks.push(value);
      }
      if (total!==raw) throw Error('Arquivo incompleto.');
      out.set(name,decoder.decode(await new Blob(chunks).arrayBuffer()));
    }
    if (out.size!==files.length) throw Error('Selecione o ZIP da simulação com o diário, as medidas e o resumo anual.');
    return out;
  }
  function csv(text) {
    // The AdipoLab exporter uses semicolon-delimited UTF-8 and single-line field values.
    const lines=text.trimEnd().split(/\r?\n/);
    const split=line=>(line+';').match(/(?:"(?:[^"]|"")*"|[^;"]*);/g)?.map(v=>{
      const s=v.slice(0,-1);
      return s.startsWith('"') ? s.slice(1,-1).replaceAll('""','"') : s;
    }) || [];
    const keys=split(lines.shift());
    return lines.map(line=>{
      const cells=split(line);
      if (cells.length!==keys.length) throw Error('Linha de dados incompleta.');
      return Object.fromEntries(keys.map((k,i)=>[k,cells[i]]));
    });
  }
  function dataset(entries) {
    const [years,monthly,daily]=files.slice(0,3).map(name=>csv(entries.get(name)));
    const audit=JSON.parse(entries.get(files[3]));
    const check=(test)=>{if(!test) throw Error('Os registros deste pacote não correspondem a uma simulação anual completa.');};
    const cases=new Map();
    for(const a of years) {
      check(a.cenario && a.descricao && !cases.has(a.cenario));
      cases.set(a.cenario,{annual:a,months:[],days:new Map()});
    }
    check(cases.size>0 && cases.size<=100);
    for(const m of monthly) {
      const c=cases.get(m.cenario), i=Number(m.ciclo)-1;
      check(c && Number.isInteger(i) && i>=0 && i<12 && !c.months[i]);
      for(const [k] of metrics) for(const p of ['', 'variacao_desde_inicio_','variacao_mes_']) check(m[p+k]==='' || Number.isFinite(number(m[p+k])));
      c.months[i]=m;
    }
    const year=Number(daily[0]?.data.slice(0,4));
    check(Number.isInteger(year)&&year>=1900&&year<=2200);
    for(const r of daily) {
      const c=cases.get(r.cenario), m=Number(r.ciclo), day=Number(r.dia_do_ciclo);
      const stamp=new Date(Date.UTC(year,m-1,day)).toISOString().slice(0,10);
      check(c && m>=1 && m<=12 && day>=1 && r.data===stamp && Number(stamp.slice(5,7))===m && !c.days.has(r.data));
      check(Object.keys(fields).every(k=>Object.hasOwn(r,k)) && ['preenchido','sem registro'].includes(r.diario));
      check(r.diario !== 'sem registro' || Object.keys(fields).every(k => !r[k]));
      c.days.set(stamp,r);
    }
    for(const c of cases.values()) {
      check(c.months.filter(Boolean).length===12);
      for(const m of c.months) {
        const days=[...c.days.values()].filter(d=>d.ciclo===m.ciclo);
        check(days.length===new Date(Date.UTC(year,Number(m.ciclo),0)).getUTCDate() && days.length===Number(m.dias) && days.filter(d=>d.diario==='preenchido').length===Number(m.dias_registrados));
      }
      const registered = [...c.days.values()].filter(r => r.diario === 'preenchido').length;
      check(Number(c.annual.dias_registrados) === registered);
      for (const [k] of metrics) {
        const start = number(c.annual[k+'_inicial']);
        const end = number(c.annual[k+'_final']);
        const last = number(c.months[11][k]);
        check(last === null || last === end);
        check(Math.abs(end - start - number(c.annual['delta_'+k])) < 0.000001);
      }
      for(const [k] of metrics) check(['_inicial','_final'].every(s=>Number.isFinite(number(c.annual[k+s]))) && Number.isFinite(number(c.annual['delta_'+k])));
    }
    check(typeof audit.correlacao_min==='number' && typeof audit.correlacao_max==='number' && Array.isArray(audit.genes) && Array.isArray(audit.doadoras));
    return {cases,year,audit};
  }
  function table(headers,rows) {
    const t=document.createElement('table'), h=t.createTHead().insertRow();
    for(const title of headers) h.append(node('th',title));
    const body=t.createTBody();
    for(const values of rows) {
      const r=body.insertRow();
      for(const v of values) r.insertCell().textContent=v;
    }
    return t;
  }
  const current=()=>data.cases.get(el('scenario').value);
  const monthIndex=()=>Number(el('month').value);
  function metricValues() {
    const [key,,unit]=metrics[Number(el('metric').value)], c=current();
    return {unit,values:[number(c.annual[key+'_inicial']),...c.months.map(m=>number(m[key]))]};
  }
  function draw() {
    if(!data) return;
    const canvas=el('chart'),ctx=canvas.getContext('2d'), w=canvas.clientWidth,h=canvas.clientHeight;
    if (!w || !h) return;
    const dpr=window.devicePixelRatio||1;canvas.width=w*dpr;canvas.height=h*dpr;ctx.scale(dpr,dpr);
    const {values,unit}=metricValues(),valid=values.filter(v=>v!==null);
    if(!valid.length) return;
    const style=getComputedStyle(canvas), color=name=>style.getPropertyValue('--app-'+name).trim();
    const lo=Math.min(...valid)-.3, hi=Math.max(...valid)+.3;
    const x=i=>48+i*(w-63)/12, y=v=>14+(hi-v)*(h-46)/(hi-lo);
    ctx.font='12px system-ui';ctx.fillStyle=color('muted');ctx.strokeStyle=color('line');ctx.lineWidth=1;
    for(let i=0;i<3;i++) {
      const v=lo+(hi-lo)*i/2;ctx.beginPath();ctx.moveTo(45,y(v));ctx.lineTo(w-10,y(v));ctx.stroke();ctx.fillText(format.format(v),0,y(v)+4);
    }
    ctx.textAlign='center';
    for(const [i,label] of [[0,'Base'],[3,'Mar'],[6,'Jun'],[9,'Set'],[12,'Dez']]) ctx.fillText(label,x(i),h-5);
    ctx.strokeStyle=color('accent');ctx.lineWidth=2.6;ctx.beginPath();
    values.forEach((v,i)=>{if(v!==null) {if(i===0||values[i-1]===null)ctx.moveTo(x(i),y(v));else ctx.lineTo(x(i),y(v));}});
    ctx.stroke();ctx.fillStyle=color('accent');
    values.forEach((v,i)=>{if(v!==null){ctx.beginPath();ctx.arc(x(i),y(v),i===monthIndex()+1?5:2.7,0,2*Math.PI);ctx.fill();}});
    canvas.setAttribute('aria-label','Trajetória em '+unit+'. Valores na tabela abaixo.');
  }
  function renderDay() {
    const i=monthIndex(), date=el('day').value, r=current().days.get(date);
    if(!r)return;
    el('day-status').textContent=r.diario==='sem registro'?'Dia sem registro.':titles[i]+' · '+r.participacao;
    el('entries').replaceChildren(...Object.entries(fields).map(([k,label])=>{
      const div=document.createElement('div');div.append(node('dt',label),node('dd',r[k]||'Sem informação'));return div;
    }));
  }
  function renderMonth() {
    const c=current(), i=monthIndex(),m=c.months[i],old=Number(el('day').value.slice(-2))||1;
    el('period').textContent=titles[i]+' de '+data.year;
    el('metrics').replaceChildren(...metrics.map(([k,label,unit])=>{
      const a=document.createElement('article');
      const delta=m['variacao_mes_'+k];
      a.append(node('span',label),node('b',display(m[k],unit)),node('small',delta===''?'Variação mensal indisponível':display(delta,unit,true)+' no mês'));return a;
    }));
    const days=[...c.days.values()].filter(r=>Number(r.ciclo)===i+1).sort((a,b)=>a.data.localeCompare(b.data));
    el('day').replaceChildren(...days.map(r=>option(r.dia_do_ciclo.padStart(2,'0')+' / '+String(i+1).padStart(2,'0'),r.data)));
    el('day').selectedIndex=Math.min(old,days.length)-1;
    const progress=document.createElement('progress');progress.max=days.length;progress.value=Number(m.dias_registrados);progress.setAttribute('aria-label','Dias com diário preenchido');
    const events=days.filter(r=>r.intercorrencia && r.intercorrencia!=='nenhuma relatada');
    el('coverage').replaceChildren(node('strong',m.dias_registrados+' / '+days.length),node('span','dias com diário preenchido'),progress,node('p',days.length-Number(m.dias_registrados)+' dias sem registro · '+events.length+' intercorrências registradas'));
    const paused = days.filter(r => r.participacao === 'pausa fictícia').length;
    const unknown = metrics.filter(([key]) => number(m[key]) === null).length;
    const medicine = days.filter(r => r.medicamento === 'uso relatado').length;
    el('coverage').append(node('p', paused+' dias de pausa simulada · '+unknown+' medidas ausentes · '+medicine+' dias com uso de medicamento relatado'));
    for(const event of events){const b=document.createElement('button');b.className='event-link';b.textContent='Consultar dia '+event.dia_do_ciclo;b.onclick=()=>{el('day').value=event.data;renderDay();el('day').focus();};el('coverage').append(b);}
    const {values,unit}=metricValues();
    el('chart-summary').textContent='Medida inicial: '+display(values[0],unit)+' · '+titles[i]+': '+display(values[i+1],unit);
    el('chart-table').replaceChildren(table(['Período','Medida'],values.map((v,j)=>[j===0?'Inicial':titles[j-1],display(v,unit)])));
    renderDay();draw();
  }
  async function openPackage(file) {
    const request=++version;
    try {
      el('notice').textContent='Lendo a simulação…';
      const next=dataset(await unzip(file));
      if(request!==version)return;
      data=next;
      el('scenario').replaceChildren(...[...data.cases].map(([id,c])=>option(id+' · '+c.annual.descricao,id)));
      el('month').replaceChildren(...titles.map((t,i)=>option(t,String(i))));
      el('metric').replaceChildren(...metrics.map((m,i)=>option(m[1],String(i))));
      el('workspace').hidden=false;
      el('package-name').textContent='Pacote de '+data.year+' · '+data.cases.size+' cenários';
      el('compare').replaceChildren(table(['Cenário',...metrics.map(m=>m[1])],[...data.cases.values()].map(c=>[c.annual.descricao,...metrics.map(([k,,unit])=>display(c.annual['delta_'+k],unit,true))])));
      const a=data.audit;
      el('method').textContent='A análise multimodal reuniu RNA e metilação de '+a.doadoras.length+' doadoras em '+a.genes.length+' genes. Nas '+a.permutacoes+' associações possíveis entre perfis e trajetórias, a correlação com o quadril variou de '+format.format(a.correlacao_min)+' a '+format.format(a.correlacao_max)+'.';
      el('notice').textContent='Simulação carregada.';renderMonth();if(el('future-cycle'))showContinuation();
    } catch(err) {
      if(request===version) {
        data = null;
        el('workspace').hidden = true;
        el('package-name').textContent = 'Carregar cenários';
        el('notice').textContent = 'Não foi possível carregar o pacote. '+err.message;
      }
    }
  }

  // This suite checks the three integration controls. None is a human intervention study.
  function reviewModelAudit(report) {
    const cases = ['Projeto', 'Par completo fictício', 'Par incompleto fictício'];
    const arms = ['GF_exposto', 'GF_controle', 'ABD_exposto', 'ABD_controle'];
    if (!Array.isArray(report?.testes) || report.testes.length !== cases.length) {
      throw new Error('São necessários os três casos do teste de integração.');
    }
    return cases.map((name, index) => {
      const test = report.testes.find(item => item?.nome === name);
      if (!test?.entrada) throw new Error('Caso ausente: ' + name);
      const values = arms.map(key => test.entrada[key]);
      const complete = values.every(Number.isFinite);
      if (index === 0 && (!test.entrada.perfil_CellGemma || !test.entrada.evidencia || values.some(v => v !== undefined))) {
        throw new Error('Dados do caso Projeto incompatíveis.');
      }
      if (index > 0 && (!values.every(v => v === null || Number.isFinite(v)) || complete !== (index === 1))) {
        throw new Error('Condições incompatíveis em ' + name + '.');
      }
      const contrast = complete ? (values[0] - values[1]) - (values[2] - values[3]) : null;
      if (complete && !Number.isFinite(contrast)) throw new Error('Contraste fora do intervalo numérico.');
      const answer = test.parsed;
      const ok = test.fim_natural === true && answer?.estimable === complete &&
        answer.contrast === contrast && answer.clinical_efficacy_shown === false;
      return {name, ok, contrast};
    });
  }

  const auditFile = el('audit-file');
  let auditVersion = 0;
  if (auditFile) auditFile.onchange = async () => {
    const id = ++auditVersion;
    const file = auditFile.files[0];
    const result = el('audit-result');
    result.textContent = '';
    if (!file) return;
    try {
      if (file.size > 1024 * 1024) throw new Error('O limite para o relatório é 1 MiB.');
      const rows = reviewModelAudit(JSON.parse(await file.text()));
      if (id !== auditVersion) return;
      const failed = rows.filter(row => !row.ok);
      result.textContent = (rows.length - failed.length) + ' de 3 respostas conferem.' +
        (failed.length ? ' Resposta rejeitada em ' + failed.map(row => row.name).join(', ') + '.' : '') +
        ' O resultado se refere apenas aos controles de integração.';
    } catch (error) {
      if (id === auditVersion) result.textContent = 'Auditoria inválida. ' + error.message;
    }
  };

  el('file').onchange=e=>{const f=e.target.files[0];e.target.value='';if(f)openPackage(f);};
  for(const id of ['scenario','month','metric'])el(id).onchange=renderMonth;
  el('day').onchange=renderDay;
  new ResizeObserver(draw).observe(el('chart'));
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change',draw);
  function showContinuation() {
    if (!data) return;
    const input = el('future-cycle');
    const cycle = Number(input.value);
    if (!input.validity.valid || !Number.isSafeInteger(cycle) || cycle < 13) {
      el('future-period').textContent = 'Informe um ciclo inteiro de 13 a 1200.';
      return;
    }
    const date = new Date(Date.UTC(data.year,cycle-1,1));
    const period = new Intl.DateTimeFormat('pt-BR',{month:'long',year:'numeric',timeZone:'UTC'}).format(date);
    el('future-period').textContent = 'Ciclo '+cycle+' · '+period+' · sem observações neste pacote anual.';
  }
  el('future-cycle')?.addEventListener('input',showContinuation);
  const bundled=document.getElementById('local-package');
  if(bundled)openPackage(new Blob([Uint8Array.from(atob(bundled.textContent.trim()),c=>c.charCodeAt(0))]));
})();
