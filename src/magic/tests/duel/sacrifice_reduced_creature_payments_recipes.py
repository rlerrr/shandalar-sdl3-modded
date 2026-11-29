"""Real creature sacrifices and two distinct printed alternative-payment laws."""
from functools import lru_cache
from pathlib import Path
import json,re
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidActionBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='sacrifice_reduced_creature_payments';PREFIX='SacrificeReducedCreaturePaymentsRecipe';SEED=9019
PROFILE=Path(__file__).with_name('data')/'sacrifice_reduced_creature_payments_wave9_profiles.json'
MAW,DECIMATOR,MINDBENDER,LURKER,AKKI,MOON,NEZUMI=16029,16072,16078,16141,7534,7536,7537
EMERGE={MAW,DECIMATOR,MINDBENDER,LURKER}
SOURCES={c:'eldritch_moon.c' if c in EMERGE else 'betrayers_of_kamigawa.c' for c in (MAW,DECIMATOR,MINDBENDER,LURKER,AKKI,MOON,NEZUMI)}
VARIANTS={c:('alternate_0',) for c in SOURCES}
PAYERS={AKKI:'Goblin Piker',MOON:'Soratami Cloudskater',NEZUMI:'Ravenous Rats'}
GAPS=['Offering unmatched-colored-versus-generic-offset allocations are held; initial witnesses have explicit same-color component differences. Emerge reduces generic only by sacrificed creature mana value, never colored requirements.','Actual human cost/target/hand dialogs only; no forced unoffered AI sacrifice/menu preference. No injected targets, counters, payment fields, history, cast permissions or internal effects.','No arbitrary separately pausable inner cast-trigger window is exposed. Actual post-announcement effects and subsequent source counter/no-cast-entry contrasts use production boundaries. Generic offturn normal-creature rejection is held because direct mode0 casting bypasses general Sorcery timing; legal Offering offturn positives use a real pending parent.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 p=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not p or p['registry']['csvid']!=c or not exact(r,p['oracle']) or 'Creature' not in r['type_line']:raise ValueError('whole pinned sacrifice-payment creature required')
 fee=re.search(r'Emerge ((?:\{[^}]+\})+)',r['oracle_text']) if c in EMERGE else None
 if c in EMERGE and (not fee or 'Emerge' not in r['keywords']):raise ValueError('printed Emerge fee required')
 if c not in EMERGE and 'Offering' not in r['keywords']:raise ValueError('printed Offering required')
 return dict(csvid=c,model='emerge' if c in EMERGE else 'offering',printed_cost=r['mana_cost'],base=cost_from_oracle(r),emerge_cost=fee[1] if fee else None,emerge_payment=cost_from_oracle(dict(mana_cost=fee[1])) if fee else None,offering_subtype={AKKI:'Goblin',MOON:'Moonfolk',NEZUMI:'Rat',7535:'Fox'}.get(c),oracle_text=r['oracle_text'],power=int(r['power']),toughness=int(r['toughness']),keywords=r['keywords'])
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact sacrifice-payment scope required')
def spec(d,r):
 p=profiles()['sources'].get(r.get('name','')) if r else None
 if not p:raise ValueError('pinned sacrifice-payment source required')
 s=classify(r,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 sacrifice-payment recipe required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete sacrifice-payment profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or oracle[n]['layout']!=('token' if n=='Insect' else 'normal'):raise ValueError('source/witness drift '+n)
  if n in p['sources']:classify(oracle[n],rows[n]['csvid'])

class Board(PaidActionBoard):
 def build(self):
  c,p,q=self.csvid,self.owner,self.foe;self.toughness_boost={}
  for s in (0,1):
   for i,n in enumerate(('Forest','Mountain','Island','Plains')*2):self.add(f'deck_{s}_{i}',n,s,'library')
  self.add('payer','Hill Giant' if c in EMERGE else PAYERS[c],p,'battlefield');self.add('companion','Grizzly Bears',p,'battlefield');self.add('foe_creature','Rumbling Baloth',q,'battlefield')
  if c==MINDBENDER:
   self.add('low','Divination',q,'hand');self.add('high','Hill Giant',q,'hand');self.add('land','Forest',q,'hand');self.add('foe_low','Grizzly Bears',q,'battlefield')
  if c==LURKER:self.add('target','Spellbook',q,'battlefield')
 def observe(self,r,prop,value):
  if prop=='toughness':value+=self.toughness_boost.get(r,0)
  super().observe(r,prop,value)
 def alternative(self):
  s=classify(self.oracle[self.name],self.csvid);payer=self.oracle[self.objects['payer']['name']]
  if s['model']=='emerge':fee=list(s['emerge_payment']);fee[0]=max(0,fee[0]-int(payer['cmc']))
  else:fee=[max(0,a-b) for a,b in zip(s['base'],cost_from_oracle(payer))]
  return fee
 def plan_cast_reward(self):
  if self.csvid==MINDBENDER:
   self.emit('choose_zone_card',player=self.owner,value=self.rows['Divination']['csvid']);self.emit('choose_zone_card',player=self.owner,value=self.rows['Hill Giant']['csvid'])
  elif self.csvid==LURKER:self.emit('choose_target',ref='target',player=self.owner)
 def cast_reward(self):
  c,p,q=self.csvid,self.owner,self.foe
  if c==MAW:self.life[p]+=3;self.life[q]-=3
  elif c==DECIMATOR:
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==p and 'Creature' in self.oracle[o['name']]['type_line']:self.boost[r]=self.boost.get(r,0)+2;self.toughness_boost[r]=self.toughness_boost.get(r,0)+2
  elif c==MINDBENDER:self.move('low','graveyard');self.move('high','graveyard')
  elif c==LURKER:
   self.move('target','library');seat=self.objects['target']['player'];self.library[seat].remove('target');self.library[seat].insert(0,'target')
 def play(self):
  p=self.owner;fee=self.alternative();self.fund(p,fee);self.emit('choose_dialog',player=p,value=0);self.emit('choose_target',ref='payer',player=p);self.plan_cast_reward();self.emit('cast',ref='source',value=1);self.pools[p]=list(ZERO);self.move('payer','graveyard');self.move('source','pending');self.mana('assert_mana',p,self.pools[p]);self.emit('assert_stack',value=1);self.observe('source','in_hand',0)
  self.emit('announce_spell',ref='source');self.cast_reward();self.state();self.settle();self.move('source','battlefield');self.emit('bind_permanent_copy',ref='source',player=p,value=self.csvid);self.state()
 def run(self):
  self.begin();self.play()
  if self.mode=='alternate':
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,v,rows,oracle):
 mode,p=v.rsplit('_',1);b=Board(cid,name,mode,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={num:z for z,num in ZONES.items()};out=[]
 for variant in v:
  b=trial(cid,name,variant,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS+(['Lashweed Emerge reached-admission prefix only: correct reduced wallet and real legal payer; fatal logical-hand guard stops current native refusal before any claimed fee, target, library effect, entry or replay. Original complete intent is held in immutable control-pack.'] if cid==LURKER else []))))
 return out

# Root-approved reached-admission projection. Whole intent stays immutable.
_ORDINARY_CONTROL_TRIAL=trial
class LurkerAdmissionBoard(Board):
 def run(self):
  self.begin();self.fund(self.owner,self.alternative());self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0)
def trial(cid,name,v,rows,oracle):
 if cid!=LURKER:return _ORDINARY_CONTROL_TRIAL(cid,name,v,rows,oracle)
 mode,p=v.rsplit('_',1);b=LurkerAdmissionBoard(cid,name,mode,int(p),rows,oracle);b.run();return b

# Seven calibrated/diagnostic controls above are immutable BODY/FULL references.
_EARLY_TRIAL=trial
EMERGE_SCENES=('alternate_0','base_0','decline_0','short_0','wrong_color_0','floor_0','zero_payer_0','foe_payer_0','wrong_type_0','counter_0','put_not_cast_0','base_1')
VARIANTS[MAW]=EMERGE_SCENES+('protected_opponent_0',)
VARIANTS[DECIMATOR]=EMERGE_SCENES+('trample_0',)
VARIANTS[MINDBENDER]=EMERGE_SCENES+('only_low_0','only_high_0','foe_empty_0')
VARIANTS[LURKER]=('alternate_0','base_0','counter_0','put_not_cast_0','decline_target_0','own_target_0','foreign_owner_0','land_eligibility_0')
OFFERING_SCENES=('alternate_0','base_0','base_1','short_0','foe_payer_0','wrong_type_0')
VARIANTS[AKKI]=OFFERING_SCENES+('attack_team_0','foe_attack_0')
VARIANTS[MOON]=OFFERING_SCENES+('lands_zero_0','lands_one_0','lands_two_0','lands_put_not_play_0','flight_0','air_block_0')
VARIANTS[NEZUMI]=OFFERING_SCENES+('foe_death_0','two_deaths_0','artifact_death_0','land_death_0','regeneration_0','own_death_0','foreign_owner_0','foe_controls_own_0','bounce_0','exile_0','source_removed_0')

class VariantBoard(Board):
 def drop(self,r):
  self.setup=[s for s in self.setup if s[0]!=r];o=self.objects.pop(r)
  if o['zone']=='library':self.library[o['player']].remove(r)
  for ledger in (self.true_owner,self.tapped,self.counters):ledger.pop(r,None)
 def change(self,r,*,name=None,player=None,zone=None,foreign=False):
  o=self.objects[r];o['name']=name or o['name'];o['player']=o['player'] if player is None else player;o['zone']=zone or o['zone'];self.true_owner[r]=1-o['player'] if foreign else o['player']
  self.setup=[(s[0],o['player'],ZONES[o['zone']],self.rows[o['name']]['csvid'],16 if foreign else 0) if s[0]==r else s for s in self.setup]
 def build(self):
  super().build();c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m=='floor':self.change('payer',name='Scaled Wurm')
  elif m=='zero_payer':self.change('payer',name='Memnite')
  elif m=='foe_payer':self.change('payer',player=q)
  elif m=='wrong_type':self.change('payer',name='Spellbook' if c in EMERGE else 'Hill Giant')
  if c==NEZUMI and m=='foe_payer':self.change('payer',name='Nezumi Cutthroat')
  # Independent Offering riders use an ordinary legal full-price main cast
  # with no Offering payer. They never repeat the blocked alternate lookup.
  if c not in EMERGE and m not in ('short','foe_payer','wrong_type'):self.drop('payer')
  if m=='counter':self.add('answer','Counterspell',q,'hand')
  if m=='put_not_cast':self.change('source',zone='graveyard');self.add('raiser','Zombify',p,'hand')
  if m=='protected_opponent':self.add('protection','Witchbane Orb',q,'battlefield')
  if c==MINDBENDER:
   if m=='only_low':self.drop('high')
   elif m=='only_high':self.drop('low')
   elif m=='foe_empty':
    for r in ('low','high','land'):self.change(r,player=p)
  if c==LURKER:
   if m=='own_target':self.change('target',player=p)
   elif m=='foreign_owner':self.change('target',player=q,foreign=True)
   if m=='land_eligibility':self.add('forbidden_land','Forest',q,'battlefield')
  if c==DECIMATOR and m=='trample':self.add('blocker','Runeclaw Bear',q,'battlefield')
  if c==MOON:
   if m.startswith('lands_'):
    self.add('land0','Forest',p,'hand');self.add('land1','Island',p,'hand');self.add('nonland','Spellbook',p,'hand')
    if m=='lands_put_not_play':self.add('observer','Horn of Greed',p,'hand');self.add('third_land','Mountain',p,'hand')
   if m in ('flight','air_block'):self.add('blocker','Air Elemental' if m=='air_block' else 'Rumbling Baloth',q,'battlefield')
  if c==NEZUMI:
   self.victim=None
   if m in ('foe_death','two_deaths','artifact_death','land_death','regeneration','own_death','foreign_owner','foe_controls_own','bounce','exile','source_removed'):
    self.victim='victim';seat=p if m in ('own_death','foreign_owner') else q;self.add('victim','Spellbook' if m=='artifact_death' else 'Forest' if m=='land_death' else 'River Boa' if m=='regeneration' else 'Grizzly Bears',seat,'battlefield',opponent_owned=m in ('foreign_owner','foe_controls_own'))
    if m=='two_deaths':
     self.add('victim2','Runeclaw Bear',q,'battlefield');self.add('action','Pyroclasm',p,'hand')
     self.change('companion',name='Hill Giant')
    else:self.add('action','Unsummon' if m=='bounce' else 'Swords to Plowshares' if m=='exile' else 'Disenchant' if m=='artifact_death' else 'Stone Rain' if m=='land_death' else 'Lightning Bolt' if m=='regeneration' else 'Murder',p,'hand')
    if m=='source_removed':self.add('remove_source','Murder',q,'hand')
 def ordinary(self):return self.csvid not in EMERGE or self.csvid==LURKER or self.mode.startswith('base')
 def wallet(self):
  s=classify(self.oracle[self.name],self.csvid)
  if self.mode in ('short','wrong_color','foe_payer','wrong_type'):
   # Compare to the independently pinned canonical legal payer. An ineligible
   # payer is not assigned a fictional mana value or a valid reduction.
   n='Hill Giant' if self.csvid in EMERGE else PAYERS[self.csvid]
   if self.csvid in EMERGE:fee=list(s['emerge_payment']);fee[0]=max(0,fee[0]-int(self.oracle[n]['cmc']))
   else:fee=[max(0,a-b) for a,b in zip(s['base'],cost_from_oracle(self.oracle[n]))]
   if self.mode=='short':fee[next(i for i,n in enumerate(fee) if n)]-=1
   elif self.mode=='wrong_color':i=next(i for i,n in enumerate(fee) if i and n);fee[i]-=1;fee[0]+=1
   return fee
  if self.mode=='decline':return [a+b for a,b in zip(s['base'],s['emerge_payment'])]
  return list(s['base']) if self.ordinary() else self.alternative()
 def plan_cast_reward(self):
  if self.csvid==MINDBENDER and self.mode!='foe_empty':
   # Observed empty mandatory range: no card is selected. Optional-zone
   # retires when absent; with an actual all-zero observed legal mask its
   # existing native adapter returns -1, matching the ordinary AI empty result.
   if self.mode=='only_high':self.emit('choose_optional_zone',player=self.owner,value=self.rows['Forest']['csvid'])
   if 'low' in self.objects:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects['low']['name']]['csvid'])
   if 'high' in self.objects:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects['high']['name']]['csvid'])
   if self.mode=='only_low':self.emit('choose_optional_zone',player=self.owner,value=self.rows['Forest']['csvid'])
  elif self.csvid==LURKER:
   if self.mode in ('decline_target','land_eligibility'):self.emit('choose_optional_target',ref='target',player=self.owner)
   else:self.emit('choose_target',ref='target',player=self.owner)
 def cast_reward(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==MAW:
   if m!='protected_opponent':self.life[p]+=3;self.life[q]-=3
  elif c==DECIMATOR:
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==p and 'Creature' in self.oracle[o['name']]['type_line']:self.boost[r]=self.boost.get(r,0)+2;self.toughness_boost[r]=self.toughness_boost.get(r,0)+2
  elif c==MINDBENDER and m!='foe_empty':
   for r in ('low','high'):
    if r in self.objects:self.move(r,'graveyard')
  elif c==LURKER and m not in ('decline_target','land_eligibility'):
   self.move('target','library');seat=self.objects['target']['player'];self.library[seat].remove('target');self.library[seat].insert(0,'target')
 def play(self):
  p,q=self.owner,self.foe;wallet=self.wallet();self.fund(p,wallet)
  if self.csvid==MINDBENDER and self.mode in ('only_low','only_high'):self.emit('observe_search_filters',value=1)
  if self.mode in ('short','wrong_color','foe_payer','wrong_type'):
   self.emit('cast',ref='source',value=0);self.emit('assert_stack',value=0);self.observe('source','in_hand',1);self.state();return False
  alt=not self.ordinary() and self.mode!='decline'
  if alt:self.emit('choose_dialog',player=p,value=0);self.emit('choose_target',ref='payer',player=p)
  elif self.mode=='decline':self.emit('choose_dialog',player=p,value=1)
  self.plan_cast_reward();self.emit('cast',ref='source',value=1);cost=self.alternative() if alt else classify(self.oracle[self.name],self.csvid)['base'];self.pools[p]=[a-b for a,b in zip(wallet,cost)]
  if alt:self.move('payer','graveyard')
  self.move('source','pending');self.mana('assert_mana',p,self.pools[p]);self.emit('assert_stack',value=1);self.observe('source','in_hand',0);self.emit('announce_spell',ref='source');self.cast_reward();self.state()
  if self.mode=='counter':
   self.fund(q,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard')
  else:self.settle();self.move('source','battlefield');self.emit('bind_permanent_copy',ref='source',player=p,value=self.csvid)
  if self.mode=='land_eligibility':self.emit('assert_offered_legal_card',ref='forbidden_land',value=0)
  self.state();return self.mode!='counter'
 def reanimate_source(self):
  p=self.owner;self.fund(p,self.cost('raiser'))
  if self.csvid==MINDBENDER:self.emit('observe_search_filters',value=1)
  self.emit('choose_zone_card',player=p,value=self.csvid)
  # Only actual spurious native compatibility-cast selectors are continued.
  # Expected Oracle effects stay absent. Mandatory hand fallbacks are legal
  # and contingent; their absence retires without an unused-choice assertion.
  if self.csvid==MINDBENDER:
   self.emit('choose_optional_zone',player=p,value=self.rows['Divination']['csvid']);self.emit('choose_optional_zone',player=p,value=self.rows['Hill Giant']['csvid'])
  elif self.csvid==LURKER:self.emit('choose_target',ref='target',player=p)
  self.emit('cast',ref='raiser',value=1);self.pools[p]=list(ZERO);self.settle();self.move('raiser','graveyard');self.move('source','battlefield');self.emit('bind_permanent_copy',ref='source',player=p,value=self.csvid);self.state()
 def ready(self):
  for _ in range(2):self.turn_next();self.toughness_boost.clear()
  self.emit('turn',player=self.owner);self.state()
 def simple_combat(self,refs,*,blocker=None,allow_block=True,trample=False):
  self.emit('begin_attackers')
  for r in refs:self.emit('attack',ref=r,value=1);self.tapped[r]=True
  self.emit('finish_attackers');self.settle()
  if self.csvid==AKKI and 'source' in refs:
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and o['player']==self.owner and 'Creature' in self.oracle[o['name']]['type_line']:self.boost[r]=self.boost.get(r,0)+2
  self.emit('begin_blockers')
  if blocker:self.emit('block',ref=blocker,other=refs[-1],value=int(allow_block))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if self.csvid==DECIMATOR and trample:
   self.move(blocker,'graveyard');self.damage['companion']=2;self.life[self.foe]-=9
  elif self.csvid==MOON and allow_block and blocker:
   self.move(blocker,'graveyard');self.move('source','graveyard')
  else:
   damage=sum(int(self.oracle[self.objects[r]['name']]['power'])+self.boost.get(r,0) for r in refs);attacker=self.objects[refs[0]]['player'];self.life[1-attacker]-=damage
  self.state()
 def moon_lands(self):
  p=self.owner;count={'lands_zero':0,'lands_one':1,'lands_two':2,'lands_put_not_play':2}[self.mode];self.fund(p,[1,0,0,0,0,0]);self.emit('can_activate',ref='source',value=1)
  if count:self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid'])
  if count==2:self.emit('choose_zone_card',player=p,value=self.rows['Island']['csvid'])
  else:self.emit('choose_optional_zone',player=p,value=self.rows['Island' if count else 'Forest']['csvid'])
  self.emit('activate',ref='source',value=1);self.pools[p]=list(ZERO);self.settle()
  for r in ('land0','land1')[:count]:self.move(r,'battlefield');self.tapped[r]=True;self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid']);self.observe(r,'tapped',1)
  self.state()
  if self.mode=='lands_put_not_play':
   self.emit('play_land',ref='third_land',value=1);self.move('third_land','battlefield');self.draw(p);self.state()
 def paid_action(self,r,target):
  p=self.objects[r]['player'];self.fund(p,self.cost(r));self.emit('choose_target',ref=target,player=p);self.emit('cast',ref=r,value=1);self.pools[p]=list(ZERO);self.settle();self.move(r,'graveyard')
 def nezumi_action(self):
  m,p,q=self.mode,self.owner,self.foe
  if m=='source_removed':self.paid_action('remove_source','source');self.move('source','graveyard');self.state()
  if m=='two_deaths':
   self.fund(p,self.cost('action'));self.emit('cast',ref='action',value=1);self.pools[p]=list(ZERO);self.settle();self.move('action','graveyard')
   for r in ('victim','victim2'):self.move(r,'graveyard')
   self.damage['source']=2;self.damage['companion']=2;self.damage['foe_creature']=2;self.life[q]-=2
  else:
   if m=='regeneration':
    self.fund(q,[0,0,0,1,0,0]);self.fund(p,self.cost('action'));self.emit('choose_target',ref='victim',player=p);self.emit('choose_regeneration',ref='victim',player=q);self.emit('cast',ref='action',value=1);self.pools[p]=list(ZERO);self.settle();self.move('action','graveyard')
   else:self.paid_action('action','victim')
   if m=='bounce':self.move('victim','hand')
   elif m=='exile':self.move('victim','exile');self.life[q]+=2
   elif m=='regeneration':self.tapped['victim']=True;self.damage['victim']=0;self.pools[q]=list(ZERO)
   else:
    self.move('victim','graveyard')
    if self.objects['victim']['player']==q and m!='source_removed':self.life[q]-=1
  self.state()
 def run(self):
  self.begin();c,m=self.csvid,self.mode
  if c==MOON and m=='lands_put_not_play':self.witness('observer');self.state()
  if c==DECIMATOR and m=='trample':self.ready()
  if m=='put_not_cast':self.reanimate_source();return
  entered=self.play()
  if not entered:return
  if c==DECIMATOR and m=='trample':
   self.simple_combat(['source','companion'],blocker='blocker',trample=True);self.turn_next();self.toughness_boost.clear();self.state()
  elif c==AKKI and m in ('attack_team','foe_attack'):
   self.ready()
   if m=='foe_attack':self.turn_next();self.toughness_boost.clear();self.emit('turn',player=self.foe);self.simple_combat(['foe_creature'])
   else:self.simple_combat(['source','companion']);self.turn_next();self.toughness_boost.clear();self.state()
  elif c==MOON:
   if m.startswith('lands_'):self.moon_lands()
   elif m in ('flight','air_block'):self.ready();self.simple_combat(['source'],blocker='blocker',allow_block=m=='air_block')
  elif c==NEZUMI and self.victim:self.nezumi_action()

def trial(cid,name,v,rows,oracle):
 if v=='alternate_0':return _EARLY_TRIAL(cid,name,v,rows,oracle)
 mode,p=v.rsplit('_',1);b=VariantBoard(cid,name,mode,int(p),rows,oracle);b.run();return b
def typed_action(row,zones):
 if row[0]=='choose_optional_target':return dict(op=row[0],ref=row[1],player=row[4])
 return action(row,zones)
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={num:z for z,num in ZONES.items()};out=[]
 for variant in v:
  gaps=list(GAPS)
  if cid==LURKER and variant=='alternate_0':gaps+=['Lashweed Emerge reached-admission prefix only: correct reduced wallet and real legal payer; fatal logical-hand guard stops current native refusal before any claimed fee, target, library effect, entry or replay. Original complete intent is held in immutable control-pack.']
  b=trial(cid,name,variant,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[typed_action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=gaps)))
 return out

# Original direct BF-target legality draft is immutable in pilot-pack. The
# offered-card observer reads ZONE requests and cannot establish this claim.
VARIANTS[LURKER]=tuple(v for v in VARIANTS[LURKER] if v!='land_eligibility_0')


# Released followers: all earlier definitions/branches and metadata remain exact.
SWARM,SCUTTLER,GRYFF,KITSUNE=16137,16229,16243,7535
FOLLOWERS={SWARM,SCUTTLER,GRYFF,KITSUNE}
EMERGE.update((SWARM,SCUTTLER,GRYFF))
SOURCES.update({c:'eldritch_moon.c' if c!=KITSUNE else 'betrayers_of_kamigawa.c' for c in FOLLOWERS})
PAYERS[KITSUNE]='Silverchase Fox'
VARIANTS[SWARM]=('alternate_0','base_0','base_1','counter_0','put_not_cast_0','fresh_attack_0','token_ground_0','token_air_0')
VARIANTS[SCUTTLER]=EMERGE_SCENES+('sorcery_0','return_decline_0','foe_only_0','type_only_0')
VARIANTS[GRYFF]=EMERGE_SCENES+('flight_0','air_block_0')
VARIANTS[KITSUNE]=('base_0','base_1','short_0','foe_payer_0','wrong_type_0','own_attack_0','foe_attack_0','source_removed_0')
_PILOT_TRIAL=trial

class FollowerBoard(VariantBoard):
 def build(self):
  super().build();c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.insects=[]
  if c==SCUTTLER:
   self.add('recovery','Divination' if m=='sorcery' else 'Lightning Bolt',q if m=='foe_only' else p,'graveyard')
   self.add('grave_land','Forest',p,'graveyard');self.add('grave_creature','Grizzly Bears',p,'graveyard')
   if m=='type_only':self.drop('recovery')
  if c==SWARM and m in ('token_ground','token_air'):self.add('blocker','Rumbling Baloth' if m=='token_ground' else 'Air Elemental',q,'battlefield')
  if c==GRYFF and m in ('flight','air_block'):self.add('blocker','Rumbling Baloth' if m=='flight' else 'Air Elemental',q,'battlefield')
  if c==KITSUNE and m=='source_removed':self.add('remove_source','Murder',q,'hand')
 def ordinary(self):
  if self.csvid==SWARM:return self.mode!='alternate'
  if self.csvid in (SCUTTLER,GRYFF) and self.mode in ('sorcery','return_decline','foe_only','type_only','flight','air_block'):return True
  return super().ordinary()
 def plan_cast_reward(self):
  if self.csvid==SCUTTLER and 'recovery' in self.objects and self.objects['recovery']['player']==self.owner:
   self.emit('choose_optional_zone' if self.mode=='return_decline' else 'choose_zone_card',player=self.owner,value=self.rows[self.objects['recovery']['name']]['csvid'])
 def cast_reward(self):
  c=self.csvid
  if c==SWARM:
   for i in range(2):
    r='insect'+str(i);self.add(r,'Insect',self.owner,'battlefield');self.setup=[s for s in self.setup if s[0]!=r];self.insects.append(r)
    self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows['Insect']['csvid'],index=i)
  elif c==SCUTTLER:
   if 'recovery' in self.objects and self.objects['recovery']['player']==self.owner and self.mode!='return_decline':self.move('recovery','hand')
  elif c==GRYFF:self.draw(self.owner)
 def observe(self,r,prop,value):
  if r.startswith('insect') and prop in ('power','toughness'):value=1
  super().observe(r,prop,value)
 def state(self):
  super().state()
  if self.csvid==SWARM:
   cid=self.rows['Insect']['csvid']
   for prop,value in (('token',1),('color',8),('subtype_Insect',1)):
    if any(self.objects[r]['zone']=='battlefield' for r in self.insects):self.emit('assert_matching_permanents',player=self.owner,index=cid,prop=prop,value=value)
 def reanimate_source(self):
  p=self.owner;self.fund(p,self.cost('raiser'));self.emit('choose_zone_card',player=p,value=self.csvid)
  if self.csvid==SCUTTLER:self.emit('choose_optional_zone',player=p,value=self.rows[self.objects['recovery']['name']]['csvid'])
  self.emit('cast',ref='raiser',value=1);self.pools[p]=list(ZERO);self.settle();self.move('raiser','graveyard');self.move('source','battlefield');self.emit('bind_permanent_copy',ref='source',player=p,value=self.csvid);self.state()
 def one_combat(self,r,*,block=None,allowed=True):
  self.emit('begin_attackers');self.emit('attack',ref=r,value=1);self.tapped[r]=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if block:self.emit('block',ref=block,other=r,value=int(allowed))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if block and allowed:
   self.move(r,'graveyard') if not r.startswith('insect') else self.objects[r].update(zone='ceased')
   if r=='source':self.damage[block]=3
   else:self.damage[block]=1
  else:self.life[self.foe]-=1 if r.startswith('insect') else 3
  self.state()
 def kitsune_combat(self):
  p,q=self.owner,self.foe;self.ready();m=self.mode
  if m in ('foe_attack','source_removed'):
   if m=='source_removed':self.paid_action('remove_source','source');self.move('source','graveyard');self.state()
   self.turn_next();self.emit('turn',player=q);refs=['foe_creature']
  else:refs=['source','companion']
  self.emit('begin_attackers')
  for r in refs:self.emit('attack',ref=r,value=1);self.tapped[r]=True
  if m!='source_removed' and p==0:
   self.emit('choose_trigger_source',ref='source',player=p) # One actually offered combined request; Oracle life still counts both attackers.
  self.emit('finish_attackers');self.settle()
  if m!='source_removed':self.life[p]+=len(refs)
  self.state();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  self.life[p if m in ('foe_attack','source_removed') else q]-=4 if m in ('foe_attack','source_removed') else 7
  self.state()
 def run(self):
  c,m,p=self.csvid,self.mode,self.owner;self.begin()
  if c==SWARM and m=='alternate':
   self.fund(p,self.alternative());self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);return
  if m=='put_not_cast':self.reanimate_source();return
  if not self.play():return
  if c==SWARM and m=='fresh_attack':self.emit('begin_attackers');self.emit('attack',ref='source',value=0);self.emit('finish_attackers');self.settle();self.state()
  elif c==SWARM and m.startswith('token_'):self.ready();self.one_combat('insect0',block='blocker',allowed=True)
  elif c==GRYFF and m in ('flight','air_block'):self.ready();self.one_combat('source',block='blocker',allowed=m=='air_block')
  elif c==KITSUNE and m in ('own_attack','foe_attack','source_removed'):self.kitsune_combat()
  if m=='alternate':
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]

def trial(cid,name,v,rows,oracle):
 if cid not in FOLLOWERS:return _PILOT_TRIAL(cid,name,v,rows,oracle)
 mode,p=v.rsplit('_',1);b=FollowerBoard(cid,name,mode,int(p),rows,oracle);b.run();return b
