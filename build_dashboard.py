#!/usr/bin/env python3
"""
projects.json → dashboard.html 재생성 스크립트
대화 끝날 때 projects.json 업데이트 후 이 스크립트 실행
"""
import json
from pathlib import Path
from datetime import date

BASE = Path(__file__).parent
DATA = BASE / "projects.json"
OUT  = BASE / "dashboard.html"

data = json.loads(DATA.read_text())
projects = sorted(data["projects"], key=lambda p: p["priority"])
last_updated = data.get("lastUpdated", str(date.today()))

# KPI 계산
urgent  = sum(1 for p in projects if p["status"] == "urgent")
ongoing = sum(1 for p in projects if p["status"] == "ongoing")
pending = sum(1 for p in projects if p["status"] == "pending")
avg_progress = round(sum(p["progress"] for p in projects) / len(projects))

def card(p):
    badge_cls = {"urgent": "urgent", "ongoing": "ongoing", "pending": "pending"}.get(p["status"], "pending")
    open_items  = "".join(f'<div class="todo-item open"><div class="check"></div><span>{t}</span></div>' for t in p["open"])
    done_items  = "".join(f'<div class="todo-item done"><div class="check">✓</div><span>{t}</span></div>' for t in p["done"])
    files_html  = "".join(f"<span>{f}</span>" for f in p["files"])
    done_section = f'<div class="todo-section"><h4>완료 ({len(p["done"])}개)</h4><div class="todo-list">{done_items}</div></div>' if p["done"] else ""
    return f"""
    <div class="card">
      <div class="card-header">
        <div class="card-meta"><span class="priority">P{p['priority']}</span><div class="card-title">{p['emoji']} {p['title']}</div></div>
        <div class="badge {badge_cls}">{p['statusLabel']}</div>
      </div>
      <p class="desc">{p['desc']}</p>
      <div class="progress-wrap">
        <div class="progress-info">
          <span>진행률</span><span class="pct" style="color:{p['color']}">{p['progress']}%</span>
        </div>
        <div class="progress-bg"><div class="progress-fill" style="width:{p['progress']}%;background:{p['color']}"></div></div>
      </div>
      <div class="todo-section">
        <h4>남은 할일 ({len(p['open'])}개)</h4>
        <div class="todo-list">{open_items}</div>
      </div>
      {done_section}
      <div class="files"><p>📁 파일 위치</p>{files_html}</div>
    </div>"""

cards_html = "\n".join(card(p) for p in projects)

bar_labels = json.dumps([f"{p['emoji']} {p['title'].replace('인천미래 ', '')}" for p in projects], ensure_ascii=False)
bar_data   = json.dumps([p["progress"] for p in projects])
bar_colors = json.dumps([p["color"] + "cc" for p in projects])

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>프로젝트 허브 — 현욱</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
  :root {{
    --bg:#0f1117; --surface:#1a1d27; --surface2:#22263a; --border:#2e3248;
    --text:#e8eaf0; --sub:#8b8fa8; --accent:#6c8eff;
    --red:#ff6b6b; --yellow:#ffd166; --green:#06d6a0; --radius:14px;
  }}
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:var(--bg);color:var(--text);font-family:'Apple SD Gothic Neo','Noto Sans KR',sans-serif;min-height:100vh}}
  header{{padding:28px 40px 20px;border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between}}
  header h1{{font-size:20px;font-weight:700}}
  header p{{color:var(--sub);font-size:12px;margin-top:3px}}
  .wrap{{max-width:1300px;margin:0 auto;padding:28px 40px}}
  .kpi-row{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:28px}}
  .kpi{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:18px 22px}}
  .kpi .val{{font-size:30px;font-weight:800}}
  .kpi .lbl{{font-size:12px;color:var(--sub);margin-top:3px}}
  .chart-row{{display:grid;grid-template-columns:2fr 1fr;gap:18px;margin-bottom:28px}}
  .chart-box{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:22px}}
  .chart-box h3{{font-size:12px;color:var(--sub);margin-bottom:14px;font-weight:600;letter-spacing:.5px;text-transform:uppercase}}
  .cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}
  .card{{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:20px;display:flex;flex-direction:column;gap:12px;transition:transform .15s,border-color .15s}}
  .card:hover{{transform:translateY(-2px);border-color:var(--accent)}}
  .card-header{{display:flex;align-items:flex-start;justify-content:space-between;gap:8px}}
  .card-meta{{display:flex;align-items:center;gap:8px}}
  .priority{{font-size:10px;font-weight:800;background:var(--surface2);color:var(--sub);border-radius:5px;padding:2px 6px;flex-shrink:0}}
  .card-title{{font-size:14px;font-weight:700;line-height:1.4}}
  .badge{{font-size:10px;font-weight:700;padding:3px 9px;border-radius:20px;white-space:nowrap;flex-shrink:0}}
  .badge.urgent{{background:rgba(255,107,107,.15);color:var(--red)}}
  .badge.ongoing{{background:rgba(108,142,255,.15);color:var(--accent)}}
  .badge.pending{{background:rgba(139,143,168,.1);color:var(--sub)}}
  .desc{{font-size:12px;color:var(--sub);line-height:1.6}}
  .progress-wrap{{}}
  .progress-info{{display:flex;justify-content:space-between;font-size:11px;margin-bottom:5px;color:var(--sub)}}
  .pct{{font-weight:700}}
  .progress-bg{{background:var(--surface2);border-radius:99px;height:7px;overflow:hidden}}
  .progress-fill{{height:100%;border-radius:99px}}
  .todo-section h4{{font-size:10px;color:var(--sub);font-weight:600;letter-spacing:.5px;margin-bottom:6px;text-transform:uppercase}}
  .todo-list{{display:flex;flex-direction:column;gap:5px}}
  .todo-item{{display:flex;align-items:flex-start;gap:7px;font-size:12px;line-height:1.5}}
  .check{{width:14px;height:14px;border-radius:4px;border:1.5px solid;flex-shrink:0;margin-top:2px;display:flex;align-items:center;justify-content:center;font-size:8px}}
  .todo-item.done{{color:var(--sub);text-decoration:line-through}}
  .todo-item.done .check{{background:var(--green);border-color:var(--green);color:#000}}
  .todo-item.open .check{{border-color:var(--border)}}
  .files{{background:var(--surface2);border-radius:8px;padding:9px 11px}}
  .files p{{font-size:10px;color:var(--sub);margin-bottom:3px;font-weight:600}}
  .files span{{font-size:10px;color:var(--sub);display:block;line-height:1.8}}
  @media(max-width:1100px){{.cards{{grid-template-columns:repeat(2,1fr)}}.chart-row{{grid-template-columns:1fr}}.kpi-row{{grid-template-columns:repeat(2,1fr)}}}}
  @media(max-width:600px){{.cards{{grid-template-columns:1fr}}.wrap{{padding:16px}}.kpi-row{{grid-template-columns:repeat(2,1fr)}}}}
</style>
</head>
<body>
<header>
  <div>
    <h1>🗂️ 프로젝트 허브</h1>
    <p>현욱 · 최종 업데이트: {last_updated}</p>
  </div>
  <p style="font-size:12px;color:var(--sub)">우선순위 순 정렬</p>
</header>
<div class="wrap">
  <div class="kpi-row">
    <div class="kpi"><div class="val" style="color:var(--red)">{urgent}</div><div class="lbl">🔴 긴급 처리 필요</div></div>
    <div class="kpi"><div class="val" style="color:var(--accent)">{ongoing}</div><div class="lbl">🟡 진행 중</div></div>
    <div class="kpi"><div class="val" style="color:var(--sub)">{pending}</div><div class="lbl">⚪ 준비 중</div></div>
    <div class="kpi"><div class="val" style="color:var(--green)">{avg_progress}<span style="font-size:16px">%</span></div><div class="lbl">전체 평균 진행률</div></div>
  </div>
  <div class="chart-row">
    <div class="chart-box">
      <h3>Project Progress</h3>
      <canvas id="barChart" height="190"></canvas>
    </div>
    <div class="chart-box">
      <h3>Status Overview</h3>
      <canvas id="donutChart" height="190"></canvas>
    </div>
  </div>
  <div class="cards">
{cards_html}
  </div>
</div>
<script>
new Chart(document.getElementById('barChart'),{{
  type:'bar',
  data:{{
    labels:{bar_labels},
    datasets:[{{data:{bar_data},backgroundColor:{bar_colors},borderRadius:6,borderSkipped:false}}]
  }},
  options:{{
    indexAxis:'y',
    plugins:{{legend:{{display:false}},tooltip:{{callbacks:{{label:ctx=>` ${{ctx.raw}}%`}}}}}},
    scales:{{
      x:{{max:100,ticks:{{color:'#8b8fa8',callback:v=>v+'%'}},grid:{{color:'#2e3248'}}}},
      y:{{ticks:{{color:'#e8eaf0',font:{{size:11}}}},grid:{{display:false}}}}
    }}
  }}
}});
new Chart(document.getElementById('donutChart'),{{
  type:'doughnut',
  data:{{
    labels:['🔴 긴급({urgent}개)','🟡 진행중({ongoing}개)','⚪ 준비중({pending}개)'],
    datasets:[{{data:[{urgent},{ongoing},{pending}],backgroundColor:['#ff6b6b','#ffd166','#3a3e55'],borderColor:'#1a1d27',borderWidth:3,hoverOffset:6}}]
  }},
  options:{{cutout:'62%',plugins:{{legend:{{position:'bottom',labels:{{color:'#8b8fa8',font:{{size:11}},padding:14}}}}}}}}
}});
</script>
</body>
</html>"""

OUT.write_text(html, encoding="utf-8")
print(f"✅ dashboard.html 재생성 완료 ({len(projects)}개 프로젝트, 업데이트: {last_updated})")
