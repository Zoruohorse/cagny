"""Test des deux applications en HTTP local. Dépendances facultatives : playwright, Chromium."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import json, shutil, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
checks=[]; errors=[]
# Mode hors réseau : les requêtes de navigation et fetch sont simulées depuis les fichiers.
offline=os.getenv('CAGNY_OFFLINE_TEST')=='1'
def check(name,condition):
 assert condition,name
 checks.append(name)
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True,executable_path=shutil.which('chromium') or None,args=['--no-sandbox'])
  page=browser.new_page(viewport={'width':1440,'height':1000})
  # Le mode hors réseau injecte le HTML, le CSS et les modules dans une page vide.
  # Les réponses JSON proviennent des fichiers livrés, sans navigation HTTP.
  def load(path):
   if not offline:
    page.goto(base+'/'+path);return
   import re
   relative='index.html' if not path else path.rstrip('/')+'/index.html'
   html=(root/relative).read_text(encoding='utf-8')
   html=re.sub(r'<link rel="stylesheet" href="([^"]+)">',lambda m:'<style>'+((root/relative).parent/m.group(1).split('?')[0]).resolve().read_text(encoding='utf-8')+'</style>',html)
   html=re.sub(r'<script type="module"[^>]*></script>','',html)
   page.goto('about:blank');page.set_content(html)
   if not path:return
   payload={str(f.relative_to(root)):json.loads(f.read_text(encoding='utf-8')) for f in [*(root/'data').glob('*.json'),root/'config/taxonomy.json']}
   page.evaluate(r"""data=>{window.fetch=async p=>{let k=String(p).replace(/^\.\.\/\.\.\//,'').split('?')[0];return {ok:k in data,status:k in data?200:404,json:async()=>data[k]}}}""",payload)
   scripts=['data-loader.js']+(['evolution.js','cards.js'] if 'cards' in path else ['network.js'])
   code='\n'.join((root/'assets/js'/n).read_text(encoding='utf-8') for n in scripts)
   code=re.sub(r'^import .*?;\s*$', '',code,flags=re.M)
   code=re.sub(r'\bexport (?=(?:async )?function|const)', '',code)
   page.evaluate('(async()=>{'+code+'})()')
  page.on('pageerror',lambda e: errors.append(str(e)))
  page.on('response',lambda r: errors.append(f'{r.status}: {r.url}') if r.status>=400 and not r.url.endswith('favicon.ico') else None)
  load('');check('Accueil : deux vues',page.locator('.choice').count()==2)
  load('apps/cards/') if offline else page.locator('.choice').first.click();page.wait_for_selector('.card');check('Vue cartes : 36 fiches',page.locator('.card').count()==36)
  page.locator('[data-stance="opposed"]').click();check('Filtre des positions',0<page.locator('.card').count()<36)
  page.locator('#reset').click();page.locator('[data-cat="porteurs"]').click();check('Filtre catégories',0<page.locator('.card').count()<36)
  page.locator('#reset').click();page.locator('#search').fill('chazelas');check('Recherche',page.locator('.card').count()>0)
  page.locator('[data-id="actor_cagny_chazelas"]').click();check('Fiche modale et preuves',page.locator('#dialog').is_visible() and page.locator('#detail .proof a').count()>0)
  page.locator('#detail [data-open="actor_cagny_sepia"]').click();check('Navigation entre fiches',page.locator('#detail h2').inner_text()=='SEPIA Infrastructure');page.locator('.close').click()
  page.locator('[data-tab="griefs"]').click();check('Synthèse des oppositions',page.locator('#griefs-grid .grief-card').count()==9)
  page.locator('[data-tab="vigilance"]').click();check('Vigilance et sources',page.locator('.vigilance-item').count()==14 and page.locator('.source-item').count()==20)
  page.locator('[data-tab="timeline"]').click();check('Chronologie et repères',page.locator('.fos-milestone').count()==19 and page.locator('#factsGrid .grief-card').count()==13 and page.locator('.fos-future').count()==5)
  page.locator('[data-tab="evolution"]').click();check('Histogramme direct',page.locator('[data-metric="total"]').inner_text()=='21')
  page.locator('[data-scope="all"]').click();check('Périmètre contextuel',page.locator('[data-metric="total"]').inner_text()=='30')
  page.locator('[data-mode="new"]').click();check('Mode nouveaux',page.locator('[data-metric="period"]').inner_text()!= '30')
  page.locator('[data-mode="stance"]').click();check('Ventilation par position',page.locator('[data-category="opposed"]').count()==1)
  page.locator('[data-category="opposed"]').click();check('Légende interactive',page.locator('[data-category="opposed"]').get_attribute('aria-pressed')=='false')
  page.locator('[data-month]').select_option('2026-10');check('Période sélectionnée',page.locator('[data-month]').input_value()=='2026-10')
  page.locator('[data-search]').fill('zzzinconnu');check('Recherche du registre',page.locator('[data-roster-count]').inner_text()=='(0)')
  load('apps/network/') if offline else page.locator('header .switch').click();page.wait_for_selector('.node');check('Réseau : nœuds et liens',page.locator('.node').count()==37 and page.locator('.link').count()==63)
  page.locator('[data-id="actor_cagny_sepia"].node').focus();page.keyboard.press('Enter');check('Panneau acteur et preuves',page.locator('#panel').evaluate('(e)=>e.classList.contains("active")') and page.locator('#details .proof a').count()>0)
  page.locator('#details [data-relation]').first.click();check('Justification du lien',page.locator('#details h2').inner_text()=='Justification du lien' and page.locator('#details .proof a').count()>0)
  page.locator('#close').click();page.locator('#search').fill('chazelas');check('Recherche réseau',0<page.locator('.node:not(.hidden)').count()<37)
  page.locator('#search').fill('');page.locator('#filters input[value="porteurs"]').uncheck();check('Filtre réseau',page.locator('.node:not(.hidden)').count()<37);page.locator('#filters input[value="porteurs"]').check()
  page.mouse.move(900,400);page.mouse.wheel(0,-400);page.wait_for_timeout(100);check('Zoom réseau','scale(' in (page.locator('#svg > g').get_attribute('transform') or ''))
  page.locator('#center').click();check('Recentrage',page.locator('#svg > g').get_attribute('transform')=='')
  page.set_viewport_size({'width':390,'height':844});load('apps/cards/');page.wait_for_selector('.card');check('Mobile : cartes chargées',page.locator('.card').count()==36);page.locator('[data-tab="evolution"]').click();check('Mobile : évolution accessible',page.locator('[data-chart] svg').is_visible())
  check('Absence d’erreur JavaScript dans le test' if offline else 'Absence d’erreur JavaScript / HTTP',not errors)
  browser.close()
finally:
 server.shutdown();server.server_close()
result={'status':'PASS','mode':'browser injection with mocked local JSON fetch' if offline else 'local HTTP server','checks':checks,'errors':errors};print(json.dumps(result,ensure_ascii=False,indent=2))
