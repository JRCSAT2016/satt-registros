"""Pruebas de SATT registros (Chromium + Playwright), desde la versión 6.
Uso, desde la raíz del repositorio:  python3 pruebas/probar.py
Comprueba la voz, las horas, el orden, los avisos, el CSV, borrar, la copia y prueba.html.
"""
import json, sys, os
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUEVA = "file://" + os.path.join(REPO, "index.html")
PRUEBA = "file://" + os.path.join(REPO, "prueba.html")
fallos = []

def ok(cond, txt):
    print(("  OK   " if cond else "  FALLO ") + txt)
    if not cond:
        fallos.append(txt)

FRASES = [
    # (frase, acción esperada en la v6)
    ("entrada a Cliente Ejemplo", "entrada"),
    ("salida", "salida"),
    ("paro a almorzar", "pausa"),
    ("me voy a comer", "pausa"),
    ("gasto comida casa 8,5 euros", "gasto"),
    ("fin de jornada", "fin"),
    ("entrada a Bar Café Central", "entrada"),
    ("voy a casa de Antonio Pérez", "entrada"),
    ("entrada a recoger material", "entrada"),
    ("entrada a revisar factura de la cámara", "entrada"),
    ("entrada a Restaurante La Parada", "entrada"),
    ("entrada a la jornada de formación", "entrada"),
    ("entrada a Bar Stop", "entrada"),
    ("me voy a casa", "fin"),
    ("salgo para casa", "fin"),
    ("terminado por hoy", "fin"),
    ("acabo por hoy", "fin"),
    ("estoy comiendo", "pausa"),
    ("voy a almorzar al bar", "pausa"),
    ("salgo a comer", "pausa"),
    ("salida de Bar Café Central", "salida"),
    ("almuerzo", "pausa"),
    ("comida", "pausa"),
    ("descanso", "pausa"),
    ("peaje 3,20 euros", "gasto"),
    ("comida 12 euros", "gasto"),
    ("entrada taller", "entrada"),
    ("voy al taller", "entrada"),
    ("estoy en el taller", "entrada"),
    ("llamada a Pepe", "entrada"),
    ("listo", "salida"),
    ("paro", "fin"),
    ("por hoy", "fin"),
    ("entrada a Supermercado 3 Hermanos", "entrada"),
]

def reloj(pg, minutos):
    pg.evaluate("""(t) => { window.__t = t; window.ahora = function(){ var h=Math.floor(window.__t/60), m=window.__t%60;
        return (h<10?'0':'')+h+':'+(m<10?'0':'')+m; }; }""", minutos)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(accept_downloads=True)

    # ---------- 1. Voz: clasificación v6 y comparación con la v5 ----------
    print("1. Voz")
    pg = ctx.new_page()
    pg.goto(NUEVA)
    for f, esperado in FRASES:
        r = pg.evaluate("(f) => window.clasificarOrden(f)", f)
        ok(r == esperado, f"{f!r} → {r} (esperado {esperado})")
    # ---------- 2. Horas, orden y aviso de días anteriores ----------
    print("2. Horas, orden y avisos")
    pg = ctx.new_page()
    pg.add_init_script("""localStorage.setItem('parteTrabajo_v1', JSON.stringify({mecanico:'P',tema:'dark',frec:{},dias:{
      '2026-12-15': {segs:[{id:'o1',tipo:'visita',nombre:'Ayer abierto',dir:'',rep:'',ini:'17:00',fin:null,precio:'',importe:''}]}
    }}))""")
    pg.goto(NUEVA)
    hoy = pg.evaluate("() => iso(new Date())")
    v = pg.evaluate("""() => { var a={id:'a',tipo:'visita',ini:'23:00',fin:'01:00'}, b={id:'b',tipo:'visita',ini:'10:00',fin:'09:50'};
        return [dur(a), dur(b), horasMal(b)]; }""")
    ok(v == [120, 0, True], f"23:00→01:00 = 120 min; 10:00→09:50 = 0 y marcado ({v})")
    pg.evaluate("""() => { var a=segs(); a.push({id:'x2',tipo:'visita',nombre:'Tarde',dir:'',rep:'',ini:'12:00',fin:'13:00',precio:'',importe:''});
        a.push({id:'x3',tipo:'gasto',nombre:'Peaje',dir:'',rep:'',ini:null,fin:null,precio:'',importe:'3.2'});
        a.push({id:'x1',tipo:'visita',nombre:'Olvidado',dir:'',rep:'',ini:'07:00',fin:'07:30',precio:'',importe:''});
        a.push({id:'x4',tipo:'visita',nombre:'Mal',dir:'',rep:'',ini:'10:00',fin:'09:50',precio:'',importe:''}); save(); render(); }""")
    orden = pg.evaluate("() => segs().map(s => s.id)")
    ok(orden == ['x1','x4','x2','x3'], f"orden por hora y gastos al final ({orden})")
    txt = pg.evaluate("() => document.querySelector('[data-seg=\"x4\"] .sgdur').textContent")
    ok(txt == "revisar", f"el tramo con fin anterior muestra «revisar» ({txt})")
    tot = pg.evaluate("() => totales().min")
    ok(tot == 90, f"el total no suma el tramo mal (90 min: {tot})")
    live = pg.evaluate("() => document.getElementById('live').textContent")
    ok("quedó abierto" in live and "Ayer abierto" in live, "aviso del tramo abierto de un día anterior")
    pg.click("[data-goday]")
    ok(pg.evaluate("() => fechaSel") == "2026-12-15", "«Ir a ese día» abre el día del tramo abierto")
    still = pg.evaluate("() => S.dias['2026-12-15'].segs[0].fin")
    ok(still is None, "el tramo abierto no se cierra solo")
    # Orden por URL con aviso en la franja
    pg2 = ctx.new_page()
    pg2.add_init_script("""localStorage.setItem('parteTrabajo_v1', JSON.stringify({mecanico:'P',tema:'dark',frec:{},dias:{
      '2026-12-15': {segs:[{id:'o1',tipo:'visita',nombre:'Ayer abierto',dir:'',rep:'',ini:'17:00',fin:null,precio:'',importe:''}]}
    }}))""")
    pg2.goto(NUEVA + "?a=in&t=taller")
    franja = pg2.evaluate("() => Array.from(document.querySelectorAll('body > div')).map(d=>d.textContent).join(' | ')")
    ok("Ojo: el 15-12-26 quedó abierto «Ayer abierto»" in franja, "la franja de Siri avisa del día abierto")
    ok(pg2.evaluate("() => location.search") == "", "la URL se limpia tras la orden")

    # ---------- 3. CSV, borrar ----------
    print("3. CSV y borrar")
    pg3 = ctx.new_page()
    pg3.add_init_script("localStorage.setItem('parteTrabajo_v1', JSON.stringify({mecanico:'P',tema:'dark',dias:{},frec:{}}))")
    pg3.goto(NUEVA)
    pg3.evaluate("""() => { var a=segs();
        a.push({id:'c2',tipo:'visita',nombre:'B',dir:'',rep:'',ini:'10:00',fin:'11:30',precio:'35',importe:'52.50'});
        a.push({id:'c1',tipo:'visita',nombre:'A',dir:'',rep:'',ini:'08:00',fin:'09:00',precio:'',importe:''}); save(); render(); }""")
    with pg3.expect_download() as d:
        pg3.click("#btnCSV")
    csv = open(d.value.path(), encoding="utf-8-sig").read().splitlines()
    ok(csv[1].split(";")[3] == '"A"' and csv[2].split(";")[3] == '"B"', "CSV ordenado por hora")
    ok(csv[2].endswith('"1,50";"35";"52,50"'), f"CSV con coma decimal en horas, precio e importe ({csv[2][-24:]})")
    pg3.click('[data-open="c1"]')
    pg3.once("dialog", lambda dlg: dlg.dismiss())
    pg3.click('[data-del="c1"]')
    ok(pg3.evaluate("() => segs().length") == 2, "cancelar el borrado deja el tramo")
    pg3.once("dialog", lambda dlg: dlg.accept())
    pg3.click('[data-del="c1"]')
    ok(pg3.evaluate("() => segs().map(s=>s.id)") == ['c2'], "aceptar el borrado lo quita")

    # ---------- 4. Copia: guardar y recuperar ----------
    print("4. Copia del histórico")
    pg4 = ctx.new_page()
    pg4.add_init_script("""localStorage.setItem('parteTrabajo_v1', JSON.stringify({mecanico:'P',tema:'dark',frec:{'Cliente X':3},dias:{
      '2026-12-10': {segs:[{id:'k1',tipo:'visita',nombre:'Cliente X',dir:'',rep:'',ini:'08:00',fin:'10:00',precio:'',importe:''}]}
    }}))""")
    pg4.goto(NUEVA)
    ok("Sin copia del histórico" in pg4.evaluate("() => document.getElementById('resumen').textContent"), "aviso «Sin copia del histórico»")
    with pg4.expect_download() as d:
        pg4.click('#resumen [data-copia="guardar"]')
    copia = d.value.path()
    datos = json.load(open(copia, encoding="utf-8"))
    ok(datos["app"] == "satt-registros" and "2026-12-10" in datos["datos"]["dias"], "la copia lleva el histórico")
    ok("Sin copia" not in pg4.evaluate("() => document.getElementById('resumen').textContent"), "tras guardar, el aviso desaparece")
    # Recuperar en un navegador vacío
    pg5 = ctx.new_page()
    pg5.add_init_script("""if(!sessionStorage.getItem('ya')){ sessionStorage.setItem('ya','1');
      localStorage.setItem('parteTrabajo_v1', JSON.stringify({mecanico:'Q',tema:'dark',frec:{},dias:{
      '2026-12-10': {segs:[{id:'k9',tipo:'taller',nombre:'Propio',dir:'',rep:'',ini:'11:00',fin:'12:00',precio:'',importe:''}]}}})); }""")
    pg5.goto(NUEVA)
    txt = open(copia, encoding="utf-8").read()
    r1 = pg5.evaluate("(t) => window.fusionarCopia(t)", txt)
    ok(r1["nuevos"] == 1 and r1["ya"] == 0, f"recuperar añade lo que falta ({r1['msg']})")
    ids = pg5.evaluate("() => S.dias['2026-12-10'].segs.map(s=>s.id)")
    ok(ids == ['k1','k9'], f"no pisa lo que ya había y ordena ({ids})")
    ok(pg5.evaluate("() => S.mecanico") == "Q", "no cambia el nombre del mecánico")
    r2 = pg5.evaluate("(t) => window.fusionarCopia(t)", txt)
    ok(r2["nuevos"] == 0 and r2["ya"] == 1, f"recuperar dos veces no duplica ({r2['msg']})")
    r3 = pg5.evaluate("() => window.fusionarCopia('{\"hola\":1}')")
    ok(not r3["ok"], f"rechaza un archivo que no es una copia ({r3['msg']})")
    # Flujo con el botón y el selector de archivo
    pg5.evaluate("() => { calMes=fechaSel.slice(0,7); }")
    pg5.click("#btnHist")
    with pg5.expect_file_chooser() as fc:
        pg5.click('#sheet [data-copia="recuperar"]')
    fc.value.set_files(copia)
    pg5.wait_for_selector("#sheet h3")
    ok("Copia recuperada" in pg5.evaluate("() => document.getElementById('sheet').textContent"), "el botón «Recuperar copia» funciona")

    # ---------- 5. Página de prueba: no toca el parte real ----------
    print("5. prueba.html")
    real = {"mecanico":"Real","tema":"dark","frec":{},"dias":{"2026-12-11":{"segs":[{"id":"r1","tipo":"visita","nombre":"Real","dir":"","rep":"","ini":"08:00","fin":"09:00","precio":"","importe":""}]}}}
    pg6 = ctx.new_page()
    pg6.add_init_script("if(!sessionStorage.getItem('ya')){ sessionStorage.setItem('ya','1'); localStorage.clear(); localStorage.setItem('parteTrabajo_v1', %s); }" % json.dumps(json.dumps(real)))
    pg6.goto(PRUEBA)
    ok("PRUEBA" in pg6.evaluate("() => document.querySelector('.brand').textContent"), "la cabecera dice PRUEBA")
    ok(pg6.evaluate("() => Object.keys(S.dias)").count("2026-12-11") == 1, "la prueba arranca con una copia del parte real")
    pg6.click('[data-tipo="taller"]')
    guardado_real = json.loads(pg6.evaluate("() => localStorage.getItem('parteTrabajo_v1')"))
    ok(guardado_real == real, "el parte real no cambia al fichar en la prueba")
    ok(pg6.evaluate("() => localStorage.getItem('parteTrabajo_prueba')") is not None, "la prueba guarda en su propia clave")
    pg6.click("#btnSiri")
    ok("no copies estas URL" in pg6.evaluate("() => document.getElementById('sheet').textContent"), "el panel Siri avisa en la prueba")
    ok("versión 6" in pg6.evaluate("() => document.getElementById('sheet').textContent"), "marcador de versión 6")

    b.close()

print()
print("FALLOS:", len(fallos))
for f in fallos: print(" -", f)
sys.exit(1 if fallos else 0)
