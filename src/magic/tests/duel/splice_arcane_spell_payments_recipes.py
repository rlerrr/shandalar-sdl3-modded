"""Actual human Splice, retained card and real carrier/cost/target context."""
from functools import lru_cache
from pathlib import Path
import json,re
from death_counter_trigger_recipes import exact
from spell_additional_payment_effects_recipes import Board as PaidBoard,action,TOKEN_NAMES
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record
from recipes import cost_from_oracle
FAMILY='splice_arcane_spell_payments';PREFIX='SpliceArcaneSpellPaymentsRecipe';SEED=9015
PROFILE=Path(__file__).with_name('data')/'splice_arcane_spell_payments_wave9_profiles.json'
BREATH,VORTEX,EVER,RAY,GORYO,WHISPER,BREACH,TORRENT=7164,7184,7637,7217,7479,7489,7409,7583
SOURCES={BREATH:'champions_of_kamigawa.c',VORTEX:'champions_of_kamigawa.c',EVER:'saviors_of_kamigawa.c',RAY:'champions_of_kamigawa.c',GORYO:'betrayers_of_kamigawa.c',WHISPER:'betrayers_of_kamigawa.c',BREACH:'champions_of_kamigawa.c',TORRENT:'betrayers_of_kamigawa.c'}
COMMON=('normal_0','normal_1','splice_0','decline_0','counter_0')
VARIANTS={BREATH:COMMON+('expiry_0',),VORTEX:COMMON+('fizzle_0',),EVER:COMMON+('nonarcane_0',),RAY:COMMON+('fizzle_0','walker_0','carrier_color_0'),GORYO:COMMON+('departure_0','nonlegend_only_0'),WHISPER:COMMON+('no_swamp_0','short_cost_0','black_only_0'),BREACH:COMMON+('put_decline_0','indestructible_0'),TORRENT:COMMON+('nonbasic_0','short_cost_0')}
GAPS={str(c):['Native splice_onto_arcane returns before offering AI splice. Original actor1 positive-splice drafts stay held; ordinary actor1 cast/effect controls are distinct and never claimed as splice substitutes. Human single eligible-source menu is explicit; no arbitrary multi-source order, guessed enum, protocol/unused or optional AI strategy known.'] for c in SOURCES}
GAPS[str(EVER)]+=['The absent normal mana cost is not0. Normal funded cast rejection and real human splice cover the printed contract; no free-cast permission is fabricated.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,cid):
 pin=profiles()['sources'].get(record.get('name',''))
 if cid not in SOURCES or not pin or pin['registry']['csvid']!=cid or not exact(record,pin['oracle']):raise ValueError('whole pinned Splice card required')
 found=re.search(r'Splice onto Arcane ((?:\{[^}]+\})+)',record['oracle_text']);kind='exile_grave4' if cid==WHISPER else 'sacrifice_Mountain2' if cid==TORRENT else 'mana'
 if 'Splice' not in record.get('keywords',[]) or (kind=='mana' and not found):raise ValueError('printed Splice required')
 return dict(csvid=cid,printed_cost=record['mana_cost'],normal_payment=cost_from_oracle(record) if record['mana_cost'] else None,splice_kind=kind,splice_payment=cost_from_oracle(dict(record,mana_cost=found[1])) if found else list(ZERO),splice_clause=next(s for s in record['oracle_text'].splitlines() if s.startswith('Splice onto Arcane')),oracle_text=record['oracle_text'],keywords=record['keywords'],colors=record['colors'])
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact bounded human-Splice variants required')
def spec(d,record):
 pin=profiles()['sources'].get(record.get('name','')) if record else None
 if not pin:raise ValueError('pinned source required')
 s=classify(record,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=record['oracle_text']:raise ValueError('whole version2 Splice card required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses','runtime_tokens'} or set(SOURCES)!={v['registry']['csvid'] for v in p['sources'].values()}:raise ValueError('complete source profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or v['registry']['kind']!='card' or oracle[n]['layout']!='normal':raise ValueError('source/witness drift: '+n)
  if n in p['sources']:classify(oracle[n],v['registry']['csvid'])
 if set(p['runtime_tokens'])!=TOKEN_NAMES or any(not exact(rows.get(n),v['registry']) for n,v in p['runtime_tokens'].items()):raise ValueError('zero-only compatibility identity drift')
class Board(PaidBoard):
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.spliced=m not in ('normal','black_only','nonlegend_only');self.accepted=self.spliced and m not in ('decline','short_cost','nonarcane');self.cost_refs=[];self.protected=False
  self.deck(p,['Forest','Island','Mountain','Plains','Forest','Island'])
  if self.spliced:self.add('carrier','Ancestral Recall' if m=='nonarcane' else 'Reach Through Mists',p,'hand')
  if m=='counter':self.add('counter','Counterspell',q,'hand')
  if m in ('fizzle','departure'):self.add('bounce','Unsummon',q,'hand')
  if c==BREATH:
   self.add('target','Wall of Stone',p,'battlefield');self.add('unprotected','Grizzly Bears',q,'battlefield');self.add('fallout','Volcanic Fallout',q,'hand')
  elif c==VORTEX:self.add('target','Grizzly Bears',p if m=='splice' else q,'battlefield',opponent_owned=m=='splice')
  elif c==RAY:
   self.add('target','Jace Beleren' if m=='walker' else 'Silver Knight' if m=='carrier_color' else 'Wall of Stone',q,'battlefield')
   if m=='walker':self.loyalty['target']=3
  elif c==GORYO:
   self.add('target','Grizzly Bears' if m=='nonlegend_only' else 'Isamaru, Hound of Konda',p,'graveyard');self.add('foreign','Isamaru, Hound of Konda',q,'graveyard')
   if m!='nonlegend_only':self.add('nonlegend','Grizzly Bears',p,'graveyard')
  elif c==WHISPER:
   self.add('target','Drudge Skeletons' if m=='black_only' else 'Wall of Stone',q,'battlefield');self.add('swamp','Swamp',q if m=='no_swamp' else p,'battlefield')
   for i,n in enumerate(['Forest','Island','Mountain','Plains'][:3 if m=='short_cost' else 4]):
    ref='cost'+str(i);self.add(ref,n,p,'graveyard');self.cost_refs.append(ref)
   if m=='short_cost':self.add('foreign_cost','Plains',q,'graveyard')
  elif c==BREACH:
   self.add('target','Darksteel Myr' if m=='indestructible' else 'Grizzly Bears',p,'hand');self.add('observer','Beast Whisperer',p,'hand')
  elif c==TORRENT:
   self.add('target','Wall of Stone',q,'battlefield')
   for i,n in enumerate(['Volcanic Island','Mountain'] if m=='nonbasic' else ['Mountain','Forest'] if m=='short_cost' else ['Mountain','Mountain']):
    ref='cost'+str(i);self.add(ref,n,p,'battlefield',opponent_owned=m=='nonbasic' and i==0);self.cost_refs.append(ref)
   if m=='nonbasic':self.add('icy','Icy Manipulator',p,'battlefield')
   if m=='short_cost':self.add('foreign_cost','Mountain',q,'battlefield')
 def state(self):
  super().state()
  if self.csvid==EVER and self.objects['source']['zone']=='hand':self.observe('source','color',4)
 def main_ref(self):return 'carrier' if self.spliced else 'source'
 def budget(self):
  s=classify(self.oracle[self.name],self.csvid)
  if not self.spliced:return list(s['normal_payment'] if s['normal_payment'] is not None else [2,0,2,0,0,0])
  base=cost_from_oracle(self.oracle[self.objects['carrier']['name']]);return [a+b for a,b in zip(base,s['splice_payment'])]
 def primary_inputs(self):
  c,p=self.csvid,self.owner
  if c in (BREATH,VORTEX,WHISPER,TORRENT):self.emit('choose_target',ref='target',player=p)
  elif c==RAY:
   if self.mode=='normal' and p==0:self.emit('choose_player',player=p,value=self.foe)
   else:self.emit('choose_target',ref='target',player=p)
  elif c==GORYO:self.emit('choose_zone_card',player=p,value=self.rows[self.objects['target']['name']]['csvid'])
 def costs_and_inputs(self):
  if not self.accepted:return
  p=self.owner
  if self.csvid==WHISPER:
   for r in self.cost_refs:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  elif self.csvid==TORRENT:
   for r in self.cost_refs:self.emit('choose_target',ref=r,player=p)
  self.primary_inputs()
 def model_cost(self):
  if self.accepted and self.csvid in (WHISPER,TORRENT):
   for r in self.cost_refs:self.move(r,'exile' if self.csvid==WHISPER else 'graveyard')
 def resolution_inputs(self):
  if self.mode in ('counter','fizzle') or (self.spliced and not self.accepted):return
  if self.csvid==BREATH:self.emit('choose_color',player=self.owner,value=4)
  elif self.csvid==BREACH:
   if self.mode=='put_decline':self.emit('choose_zone',player=self.owner,value=-1)
   else:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects['target']['name']]['csvid'])
 def primary_effect(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==BREATH:self.protected=True
  elif c==VORTEX:self.move('target','hand')
  elif c==EVER:self.draw(p)
  elif c==RAY:
   if m=='normal' and p==0:self.life[self.foe]-=2
   elif m=='walker':self.loyalty['target']-=2
   else:
    self.damage['target']=2
    if int(self.oracle[self.objects['target']['name']]['toughness'])<=2:self.move('target','graveyard')
  elif c in (GORYO,BREACH):
   if m=='put_decline':return
   self.move('target','battlefield');self.tapped['target']=False;self.emit('bind_permanent_copy',ref='target',player=p,value=self.rows[self.objects['target']['name']]['csvid'],index=0)
  elif c==WHISPER:
   if m!='no_swamp':self.move('target','graveyard')
  elif c==TORRENT:self.damage['target']=4
 def play(self):
  p,q=self.owner,self.foe;r=self.main_ref();budget=self.budget();self.fund(p,budget)
  denied=(self.csvid==EVER and not self.spliced) or self.mode in ('black_only','nonlegend_only')
  if denied:self.emit('cast',ref=r,value=0);self.emit('assert_stack',value=0);self.state();return False
  if self.spliced:
   if self.mode=='decline':self.emit('choose_dialog',player=p,value=0)
   elif self.accepted:self.emit('choose_dialog',player=p,value=1);self.costs_and_inputs()
   if self.mode=='nonarcane':self.emit('choose_player',player=p,value=p)
  else:self.primary_inputs()
  self.emit('cast',ref=r,value=1);self.move(r,'pending');self.model_cost()
  spent=self.budget() if not self.spliced or self.accepted else cost_from_oracle(self.oracle[self.objects[r]['name']]);self.pools[p]=[a-b for a,b in zip(budget,spent)]
  self.emit('assert_stack',value=1);self.observe(r,'in_hand',0)
  if self.spliced:self.observe('source','in_hand',1)
  self.state();self.emit('announce_spell',ref=r);self.resolution_inputs()
  if self.mode in ('counter','fizzle'):
   self.fund(q,[0,0,2 if self.mode=='counter' else 1,0,0,0])
   if self.mode=='fizzle':self.emit('choose_target',ref='target',player=q)
   child='counter' if self.mode=='counter' else 'bounce';self.emit('cast_response',ref=child,value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move(child,'graveyard')
   if self.mode=='fizzle':self.move('target','hand')
  else:
   self.finish()
   if self.spliced:self.draw(p,3 if self.mode=='nonarcane' else 1)
   if not self.spliced or self.accepted:self.primary_effect()
  self.move(r,'graveyard');self.emit('assert_stack',value=0);self.state();return self.mode not in ('counter','fizzle') and (not self.spliced or self.accepted)
 def paid_spell(self,r,*,target=None):
  p=self.objects[r]['player'];self.fund(p,cost_from_oracle(self.oracle[self.objects[r]['name']]))
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.pools[p]=list(ZERO);self.move(r,'pending');self.emit('announce_spell',ref=r);self.finish();self.move(r,'graveyard')
 def observer(self):
  p=self.owner;self.fund(p,cost_from_oracle(self.oracle['Beast Whisperer']));self.emit('cast',ref='observer',value=1);self.pools[p]=list(ZERO);self.move('observer','pending');self.emit('announce_spell',ref='observer');self.finish();self.move('observer','battlefield');self.state()
 def protection_damage(self):
  self.paid_spell('fallout');self.life[0]-=2;self.life[1]-=2;self.damage['target']=0 if self.protected else 2;self.damage['unprotected']=2;self.move('unprotected','graveyard');self.state()
 def next_end(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_turn');self.current=1-self.current
 def creature_lifecycle(self):
  if self.mode=='put_decline':return
  if self.mode=='departure':
   self.paid_spell('bounce',target='target');self.move('target','hand');self.state();self.next_end();self.state();return
  self.emit('begin_attackers');self.emit('attack',ref='target',value=1);self.tapped['target']=True;self.emit('finish_attackers');self.finish();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.finish();self.emit('end_combat');self.life[self.foe]-=int(self.oracle[self.objects['target']['name']]['power']);self.state();self.next_end();self.move('target','exile' if self.csvid==GORYO else 'graveyard');self.state()
 def run(self):
  self.begin()
  if self.csvid==BREACH:self.observer()
  if self.csvid==TORRENT and self.mode=='nonbasic':
   self.fund(self.owner,[1,0,0,0,0,0]);self.emit('choose_target',ref='cost0',player=self.owner);self.emit('activate',ref='icy',value=1);self.pools[self.owner]=list(ZERO);self.tapped['icy']=True;self.finish();self.tapped['cost0']=True;self.state()
  effect=self.play()
  if self.csvid==BREATH and self.mode not in ('counter',):
   if self.mode=='expiry':self.next_end();self.emit('untap_step',player=self.current);self.emit('upkeep_step',player=self.current);self.finish();self.emit('turn',player=self.current);self.protected=False
   self.protection_damage()
  if effect and self.csvid in (GORYO,BREACH):self.creature_lifecycle()
  if self.mode=='splice':
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,variant,rows,oracle):
 mode,p=variant.rsplit('_',1);b=Board(cid,name,mode,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);zones={k:n for n,k in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};out=[]
 for variant in v:
  b=trial(cid,name,variant,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[str(cid)])))
 return out

# Exact calibrated55 above; two stat followers use the same actual carrier.
PILOT_IDS=frozenset(SOURCES)
MIGHT,INVERSION=7286,7394
SOURCES.update({MIGHT:'champions_of_kamigawa.c',INVERSION:'champions_of_kamigawa.c'})
for cid in (MIGHT,INVERSION):
 VARIANTS[cid]=COMMON+('expiry_0','foe_target_0','combat_0','layer_0')
 GAPS[str(cid)]=['Same actual human Splice/normal spell and retained-card/carrier context. Actor1 positive splice remains an original held draft because the native helper offers none; actor1 ordinary cast is a separate scene. Temporary stat values and real combat/layering use independently pinned printed2/5 Armored Cancrix.']
class StatFollowerBoard(Board):
 def build(self):
  m,p,q=self.mode,self.owner,self.foe;self.spliced=m!='normal';self.accepted=self.spliced and m!='decline';self.cost_refs=[];self.protected=False;self.pump={};self.swapped=False
  self.deck(p,['Forest','Island','Mountain','Plains','Forest','Island'])
  if self.spliced:self.add('carrier','Reach Through Mists',p,'hand')
  if m=='counter':self.add('counter','Counterspell',q,'hand')
  self.add('target','Armored Cancrix',q if m=='foe_target' else p,'battlefield')
  if m=='combat':self.add('blocker','Grizzly Bears',q,'battlefield')
  if m=='layer':self.add('growth','Giant Growth',p,'hand')
 def primary_inputs(self):self.emit('choose_target',ref='target',player=self.owner)
 def primary_effect(self):
  if self.csvid==MIGHT:self.pump['target']=(2,2)
  else:self.swapped=True
 def observe(self,r,prop,value):
  if r=='target' and prop in ('power','toughness'):
   if self.swapped:value=int(self.oracle[self.objects[r]['name']]['toughness' if prop=='power' else 'power'])
   value+=self.pump.get(r,(0,0))[0 if prop=='power' else 1]
  super().observe(r,prop,value)
 def run(self):
  if self.mode!='combat':
   super().run()
   if self.mode=='expiry':self.next_end();self.pump.clear();self.swapped=False;self.state()
   elif self.mode=='layer':
    self.paid_spell('growth',target='target');old=self.pump.get('target',(0,0));self.pump['target']=(old[0]+3,old[1]+3);self.state()
   return
  self.begin()
  for _ in range(2):
   for p in (0,1):self.fund(p,ZERO)
   self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current)
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=False
  self.emit('turn',player=self.owner);self.play();self.emit('begin_attackers');self.emit('attack',ref='target',value=1);self.tapped['target']=True;self.emit('finish_attackers');self.finish();self.emit('begin_blockers');self.emit('block',ref='blocker',other='target',value=1);self.emit('advance_combat');self.emit('combat_damage');self.finish();self.emit('end_combat');self.damage['target']=2;self.move('blocker','graveyard')
  if self.csvid==INVERSION:self.move('target','graveyard')
  self.state()
def trial(cid,name,variant,rows,oracle):
 mode,p=variant.rsplit('_',1);b=(StatFollowerBoard if cid in (MIGHT,INVERSION) else Board)(cid,name,mode,int(p),rows,oracle);b.run();return b
