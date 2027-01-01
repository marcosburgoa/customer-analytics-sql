"""Gera reports/relatorio.html: relatório para executivos, arquivo único e offline.

Entrada: reports/data/*.json (tabelas agregadas exportadas do SQLite) e src/acoes.py.
Saída:   reports/relatorio.html
"""
from __future__ import annotations

import json

from plotly.offline import get_plotlyjs

from src.acoes import ACOES, DESCRICAO, ORDEM
from src.utils import RAIZ, verificar_privacidade

DADOS = RAIZ / "reports" / "data"

MODELO = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Segmentação de clientes: quem vale mais e quem está em risco</title>
<style>
:root{--bg:#f6f7f9;--card:#fff;--texto:#1d2330;--suave:#5d6677;--linha:#e3e6ec;--azul:#0072B2;--laranja:#E69F00;--vermelho:#D55E00;--verde:#009E73}
@media (prefers-color-scheme: dark){:root{--bg:#12151c;--card:#1b202b;--texto:#e8ebf1;--suave:#a2aab9;--linha:#2b3242}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--texto);font:16px/1.55 "Segoe UI",Arial,sans-serif}
header,main,footer{max-width:1100px;margin:0 auto;padding:0 18px}
header{padding-top:28px}
h1{font-size:1.7rem;line-height:1.2;margin:.2rem 0}
h2{font-size:1.25rem;margin:2.2rem 0 .3rem}
.sub{color:var(--suave);margin:0}
.tag{display:inline-block;font-size:.78rem;padding:2px 12px;border-radius:999px;background:var(--azul);color:#fff}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:1rem 0}
.kpi,.card,.painel{background:var(--card);border:1px solid var(--linha);border-radius:12px;padding:14px 16px}
.kpi span{display:block;font-size:.82rem;color:var(--suave)}
.kpi strong{display:block;font-size:1.7rem;line-height:1.2;margin-top:2px}
.kpi small{color:var(--suave)}
.destaque{background:var(--card);border-left:5px solid var(--vermelho);border-radius:10px;padding:12px 16px;margin:1rem 0}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}
.card h3{margin:0 0 2px;font-size:1.05rem}
.card .num{color:var(--azul);font-weight:600;font-size:.92rem;margin:0 0 6px}
.card p{margin:.25rem 0;font-size:.93rem}
.card .perfil{color:var(--suave);font-size:.85rem}
.grafico{width:100%;height:380px}
table{border-collapse:collapse;width:100%;font-size:.9rem;background:var(--card);border-radius:12px;overflow:hidden}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--linha);vertical-align:top}
th{font-size:.78rem;color:var(--suave);text-transform:uppercase;letter-spacing:.04em}
.nota{font-size:.82rem;color:var(--suave)}
.rolagem{overflow-x:auto}
ul{padding-left:1.2rem}li{margin:.3rem 0}
footer{padding-bottom:40px;color:var(--suave);font-size:.85rem}
@media (max-width:640px){.grafico{height:320px}h1{font-size:1.4rem}}
</style>
</head>
<body>
<header>
  <span class="tag">Análise de clientes</span>
  <h1>Quem são os clientes que mais valem e quem está deixando de comprar</h1>
  <p class="sub">__CLIENTES__ clientes e __COMPRAS__ compras, jan/2018 a dez/2024. Dados agregados: nenhum cliente é identificado.</p>
</header>
<main>

<section>
  <h2>Resumo</h2>
  <div class="kpis">
    <div class="kpi"><span>Clientes que pararam de comprar</span><strong>__PARADOS_PCT__%</strong><small>__PARADOS_N__ clientes em risco, hibernando ou perdidos</small></div>
    <div class="kpi"><span>Receita histórica desses clientes</span><strong>R$ __PARADOS_REC__ mi</strong><small>__PARADOS_REC_PCT__% de toda a receita do período</small></div>
    <div class="kpi"><span>Quanto esses clientes ainda compram por ano</span><strong>R$ __PARADOS_ANUAL__ mi</strong><small>média anual dos últimos 24 meses, contra o histórico acima</small></div>
    <div class="kpi"><span>Receita dos 10% melhores clientes</span><strong>__TOP10__%</strong><small>da receita total</small></div>
  </div>
  <div class="destaque"><b>Recomendação principal.</b> Concentrar o esforço de retenção em dois grupos: os <b>Campeões</b> (__CAMP_N__ clientes, __CAMP_REC_PCT__% da receita), para não perdê-los, e os clientes <b>Em risco</b> (__RISCO_N__ clientes, R$ __RISCO_REC__ mi de receita histórica), com uma campanha de reativação <b>medida com grupo de controle</b>. Os <b>Perdidos</b> não justificam investimento individual.</div>
  <p class="nota"><b>Como ler:</b> cada cliente recebeu notas de 1 a 5 em três perguntas (há quanto tempo comprou, quantas vezes comprou e quanto gastou). É a chamada análise RFM (recência, frequência e valor). Combinando as notas, formamos sete grupos de clientes com comportamento parecido.</p>
</section>

<section>
  <h2>Os sete grupos e quanto cada um vale</h2>
  <p class="sub">Percentual de clientes contra percentual da receita histórica. Quando a barra de receita é maior que a de clientes, o grupo rende mais do que seu tamanho.</p>
  <div class="painel"><div id="g-mapa" class="grafico"></div></div>
</section>

<section>
  <h2>Quem são</h2>
  <div class="grade" id="cards"></div>
</section>

<section>
  <h2>Quanto vale o risco</h2>
  <p class="sub">Receita histórica de cada grupo e quanto ele compra por ano, em média, nos últimos 24 meses.</p>
  <div class="painel"><div id="g-risco" class="grafico"></div></div>
  <p>Os clientes <b>Em risco</b> somaram R$ __RISCO_REC__ mi de compras no passado, mas hoje compram R$ __RISCO_ANUAL__ mi por ano. __RISCO_2022__% deles fizeram a última compra em 2022, o que combina com a perda de clientes que a análise de vendas já tinha apontado (40% dos clientes de 2022 não voltaram em 2023). Quanto mais tempo parado, mais difícil reativar.</p>
</section>

<section>
  <h2>O que fazer com cada grupo</h2>
  <div class="rolagem"><table id="tabela-acoes"></table></div>
  <p class="nota">Qualquer campanha deve ter um grupo de controle (clientes do mesmo segmento que não recebem o contato). Sem isso, não se sabe se a compra viria de qualquer forma.</p>
</section>

<section>
  <h2>Concentração da receita</h2>
  <div class="painel"><div id="g-pareto" class="grafico"></div></div>
  <p>Os 10% de clientes que mais compraram geram <b>__TOP10__%</b> da receita; os 20% melhores, <b>__TOP20__%</b>. Perder poucos clientes do topo custa muito mais do que perder muitos do fim da fila.</p>
</section>

<section>
  <h2>Quão firme é esta segmentação?</h2>
  <p>As notas são por quintis, ou seja, relativas ao conjunto de clientes naquele dia. Por isso repetimos a análise com a data de referência de 30/06/2024, já que os últimos meses de 2024 podem estar incompletos na base.</p>
  <ul>
    <li>Entre os clientes <b>ativos</b> (Campeões, Fiéis e Potenciais) em junho, <b>__SENS_ATIVOS__%</b> continuavam ativos em dezembro.</li>
    <li>Entre os <b>parados</b> (Em risco, Hibernando e Perdidos) em junho, <b>__SENS_PARADOS__%</b> continuavam parados.</li>
    <li>Olhando os sete grupos exatos, só <b>__SENS_EXATO__%</b> ficaram no mesmo grupo: as fronteiras entre grupos vizinhos se movem. Por isso, as ações valem para os <b>grandes blocos</b> (ativos, atenção, parados), e o grupo exato serve para priorizar.</li>
  </ul>
</section>

<section>
  <h2>Como foi feito e limitações</h2>
  <ul>
    <li><b>Toda a análise é feita em SQL</b> (SQLite): limpeza, notas, segmentos, perfis e concentração. O Python apenas carrega o arquivo e desenha os gráficos. Os scripts estão na pasta <code>sql/</code> do repositório.</li>
    <li>Base limpa: __LINHAS_FINAIS__ compras, depois de remover duplicatas e compras de valor zero. Todas as regras estão registradas e contadas.</li>
    <li>O valor da compra foi tratado como o <b>total</b> da compra (validado estatisticamente, a confirmar com a empresa). A análise usa receita, não margem.</li>
    <li>Os grupos descrevem comportamento passado; não são previsão. A data de referência é 31/12/2024.</li>
    <li>Grupos com menos de 30 clientes não são exibidos. As 11 verificações de consistência dos dados passaram.</li>
  </ul>
</section>

</main>
<footer>customer-analytics-sql · dados agregados · os números deste relatório vêm das consultas SQL do repositório.</footer>

<script type="application/json" id="dados">__DADOS__</script>
<script>__PLOTLY__</script>
<script>
(function(){
const D = JSON.parse(document.getElementById('dados').textContent);
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const nf = new Intl.NumberFormat('pt-BR');
const mi = v => (v/1e6).toLocaleString('pt-BR',{minimumFractionDigits:1,maximumFractionDigits:1});
const COR = {'Campeões':'#009E73','Fiéis':'#56B4E9','Potenciais':'#0072B2','Precisam de atenção':'#E69F00','Em risco':'#D55E00','Hibernando':'#CC79A7','Perdidos':'#555555'};
const ordem = D.ordem;
const resumo = Object.fromEntries(D.resumo.map(r => [r.segmento, r]));
function base(){return {paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{family:'Segoe UI, Arial, sans-serif',size:13,color:css('--texto')},
  margin:{l:60,r:20,t:14,b:80},xaxis:{gridcolor:css('--linha')},yaxis:{gridcolor:css('--linha')},legend:{orientation:'h',y:-0.25}};}
function plot(id, data, extra){Plotly.react(id, data, Object.assign(base(), extra||{}), {responsive:true,displaylogo:false,displayModeBar:false});}

plot('g-mapa', [
  {x: ordem, y: ordem.map(s => resumo[s].pct_clientes), type:'bar', name:'% dos clientes', marker:{color:'#8aa0b8'}, text: ordem.map(s => resumo[s].pct_clientes.toFixed(0)+'%'), textposition:'outside'},
  {x: ordem, y: ordem.map(s => resumo[s].pct_receita), type:'bar', name:'% da receita', marker:{color: ordem.map(s => COR[s])}, text: ordem.map(s => resumo[s].pct_receita.toFixed(0)+'%'), textposition:'outside'}
], {barmode:'group', yaxis:{title:'%', gridcolor:css('--linha')}, xaxis:{tickangle:-20}});

const vr = Object.fromEntries(D.valor_risco.map(r => [r.segmento, r]));
plot('g-risco', [
  {x: ordem, y: ordem.map(s => vr[s].receita_historica/1e6), type:'bar', name:'Receita histórica (R$ mi)', marker:{color:'#8aa0b8'}},
  {x: ordem, y: ordem.map(s => vr[s].receita_anual_24m/1e6), type:'bar', name:'Compra por ano, últimos 24 meses (R$ mi)', marker:{color:'#D55E00'}}
], {barmode:'group', yaxis:{title:'R$ milhões', gridcolor:css('--linha')}, xaxis:{tickangle:-20}});

plot('g-pareto', [{x: D.pareto_curva.map(r => r.percentil), y: D.pareto_curva.map(r => r.pct_receita_acumulada), type:'scatter', mode:'lines', fill:'tozeroy', line:{color:'#0072B2',width:3},
  hovertemplate:'Os %{x}% melhores clientes: %{y:.0f}% da receita<extra></extra>'}],
  {xaxis:{title:'% dos clientes, do maior para o menor', gridcolor:css('--linha')}, yaxis:{title:'% acumulado da receita', gridcolor:css('--linha'), range:[0,100]}, margin:{l:60,r:20,t:14,b:60}});

// cartões de perfil
const perfil = D.perfil, sat = Object.fromEntries(D.satisfacao.map(r => [r.segmento, r]));
function topo(seg, dim){const l = perfil.filter(p => p.segmento===seg && p.dimensao===dim).sort((a,b)=>b.pct_no_segmento-a.pct_no_segmento); return l[0];}
function pct(seg, dim, cat){const p = perfil.find(p => p.segmento===seg && p.dimensao===dim && p.categoria===cat); return p ? p.pct_no_segmento : null;}
document.getElementById('cards').innerHTML = ordem.map(s => {
  const r = resumo[s], c = topo(s,'Classe socioeconômica'), k = topo(s,'Canal preferido'), g = topo(s,'Categoria principal'), f = pct(s,'Programa de fidelidade','Sim');
  return `<div class="card" style="border-top:4px solid ${COR[s]}"><h3>${s}</h3>
    <p class="num">${nf.format(r.clientes)} clientes (${r.pct_clientes.toFixed(0)}%) · R$ ${mi(r.receita)} mi (${r.pct_receita.toFixed(0)}% da receita)</p>
    <p>${D.descricao[s]}</p>
    <p class="perfil">Compram em média ${r.frequencia_media.toFixed(0)} vezes, ticket de R$ ${nf.format(Math.round(r.ticket_medio))}, última compra há ${nf.format(r.recencia_media_dias)} dias.
    Classe mais comum: ${c?c.categoria:'-'} · canal: ${k?k.categoria:'-'} · categoria: ${g?g.categoria.replace('_',' '):'-'}${f!==null?` · ${f.toFixed(0)}% no programa de fidelidade`:''}${sat[s]?` · satisfação ${sat[s].satisfacao_media.toFixed(1).replace('.',',')}`:''}.</p></div>`;
}).join('');

document.getElementById('tabela-acoes').innerHTML = '<thead><tr><th>Grupo</th><th>Clientes</th><th>O que fazer</th><th>Como medir</th><th>Cuidado</th></tr></thead><tbody>' +
  ordem.map(s => `<tr><td><b>${s}</b></td><td>${nf.format(resumo[s].clientes)}</td><td>${D.acoes[s].acao}</td><td>${D.acoes[s].indicador}</td><td>${D.acoes[s].limite}</td></tr>`).join('') + '</tbody>';
})();
</script>
</body>
</html>
"""


def _ler(nome: str):
    return json.loads((DADOS / f"{nome}.json").read_text(encoding="utf-8"))


def _pt(n: float, casas: int = 0) -> str:
    return f"{n:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar() -> str:
    tabelas = {n: _ler(n) for n in [
        "resumo", "perfil", "satisfacao", "pareto_decis", "pareto_curva", "valor_risco", "ultima_compra_ano",
        "sensibilidade_grupos", "sensibilidade_resumo", "qualidade", "validacoes", "meta"]}
    meta = tabelas["meta"]
    resumo = {r["segmento"]: r for r in tabelas["resumo"]}
    risco = {r["segmento"]: r for r in tabelas["valor_risco"]}
    parados = ["Em risco", "Hibernando", "Perdidos"]

    n_parados = sum(resumo[s]["clientes"] for s in parados)
    rec_parados = sum(resumo[s]["receita"] for s in parados)
    anual_parados = sum(risco[s]["receita_anual_24m"] for s in parados)
    decis = {d["decil"]: d for d in tabelas["pareto_decis"]}
    ult = {(u["segmento"], u["ano"]): u["clientes"] for u in tabelas["ultima_compra_ano"]}
    total_risco = sum(v for (s, _), v in ult.items() if s == "Em risco")

    grupos = {(g["grupo_jun"], g["grupo_dez"]): g["clientes"] for g in tabelas["sensibilidade_grupos"]}

    def fica(g):
        total = sum(v for (a, _), v in grupos.items() if a == g)
        return 100 * grupos.get((g, g), 0) / total

    linhas_finais = next(q["linhas"] for q in tabelas["qualidade"] if q["regra"] == "Final")
    assert all(v["violacoes"] == 0 for v in tabelas["validacoes"]), "Há validações SQL com violações"

    dados = {
        **{k: tabelas[k] for k in ["resumo", "perfil", "satisfacao", "pareto_curva", "valor_risco"]},
        "ordem": ORDEM, "descricao": DESCRICAO, "acoes": ACOES,
    }
    blob = json.dumps(dados, ensure_ascii=False, separators=(",", ":"))
    verificar_privacidade(blob)
    blob = blob.replace("</", "<\\/")

    subst = {
        "__CLIENTES__": _pt(meta["clientes"]), "__COMPRAS__": _pt(meta["compras"]),
        "__PARADOS_PCT__": _pt(100 * n_parados / meta["clientes"]), "__PARADOS_N__": _pt(n_parados),
        "__PARADOS_REC__": _pt(rec_parados / 1e6, 1), "__PARADOS_REC_PCT__": _pt(100 * rec_parados / meta["receita"]),
        "__PARADOS_ANUAL__": _pt(anual_parados / 1e6, 1),
        "__TOP10__": _pt(decis[1]["pct_receita_acumulada"]), "__TOP20__": _pt(decis[2]["pct_receita_acumulada"]),
        "__CAMP_N__": _pt(resumo["Campeões"]["clientes"]), "__CAMP_REC_PCT__": _pt(resumo["Campeões"]["pct_receita"]),
        "__RISCO_N__": _pt(resumo["Em risco"]["clientes"]), "__RISCO_REC__": _pt(resumo["Em risco"]["receita"] / 1e6, 1),
        "__RISCO_ANUAL__": _pt(risco["Em risco"]["receita_anual_24m"] / 1e6, 1),
        "__RISCO_2022__": _pt(100 * ult.get(("Em risco", 2022), 0) / total_risco),
        "__SENS_ATIVOS__": _pt(fica("1 Ativos")), "__SENS_PARADOS__": _pt(fica("3 Parados")),
        "__SENS_EXATO__": _pt(tabelas["sensibilidade_resumo"][0]["pct_permaneceram"]),
        "__LINHAS_FINAIS__": _pt(linhas_finais),
        "__DADOS__": blob, "__PLOTLY__": get_plotlyjs(),
    }
    html = MODELO
    for chave, valor in subst.items():
        html = html.replace(chave, valor)
    destino = RAIZ / "reports" / "relatorio.html"
    destino.write_text(html, encoding="utf-8")
    print(f"Relatório gerado: {destino} ({destino.stat().st_size / 1e6:.1f} MB)")
    return str(destino)


if __name__ == "__main__":
    gerar()
