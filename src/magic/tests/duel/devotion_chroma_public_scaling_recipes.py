"""Actual paid Devotion/Chroma effects from whole printed mana symbols."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json,re
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle

FAMILY='devotion_chroma_public_scaling';PREFIX='DevotionChromaPublicScalingRecipe';SEED=9027
PROFILE=Path(__file__).with_name('data')/'devotion_chroma_public_scaling_wave9_profiles.json'
TITAN,CRUX,STALKER,LIGHT,ASPECT,SKY=13748,9847,9896,9818,13668,13808
SOURCES=(TITAN,CRUX,STALKER,LIGHT,ASPECT,SKY)
VARIANTS={TITAN:('reduced_0',),CRUX:('trample_0',),STALKER:('grave_0',),LIGHT:('own_0',),ASPECT:('combat_0',),SKY:('flying_0',)}
GAPS=['Six sparse real paid-effect controls calibrate the native printed-mana-symbol helpers and each distinct scope/output. Whole pinned Oracle/source/witness records remain authoritative; this is not full pilot closure.',
 'Counts are independently derived from actual controlled permanents, each affected creature or true-owned grave cards and their full pinned mana costs. No devotion/chroma/count/stat/history/color field is seeded; counted permanents are non-mana-producers.',
 'Primalcrux pays all six printedG and includes its own six symbols after entry. Its real one-blocker Trample path reuses the captured Avatar of Might transport; arbitrary legal AI damage allocation is not a known rules failure.',
 'Aspect uses actual paid target pump, legal aged creature combat, exact simultaneous damage and genuine cleanup expiry. Skyreaping uses real non-targeted damage to Flying creatures of both controllers with grounded negative witnesses.',
 'Zero/threshold/typed-zone/controller boundaries, actual supporting-card entry/removal/control, held-spell responses, source removal, shortages, counter/replay and color-versus-cost contrasts await these controls.',
 'Hybrid/Phyrexian/copied-face mana-text cases require separate exact source/witness qualification. Empty-grave Stalker must use physical death evidence, not unsupported dead/unentered P-T. No new engine/API bridge, inferred signatures, protocol or AI-policy knowns.']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())

def classify(r,c):
 pin=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r['layout']!='normal':raise ValueError('whole pinned devotion/chroma primary required')
 return dict(csvid=c,model={TITAN:'own_BF_B_symbols_generic_discount',CRUX:'own_BF_G_symbols_characteristic_PT_Trample',STALKER:'own_GY_B_symbols_characteristic_PT',LIGHT:'own_creature_individual_W_symbols_anthem',ASPECT:'own_BF_G_symbols_target_pump_until_EOT',SKY:'own_BF_G_symbols_all_Flying_damage'}[c],printed_cost=r['mana_cost'],base=cost_from_oracle(r),oracle_text=r['oracle_text'],keywords=r['keywords'],power=r.get('power'),toughness=r.get('toughness'))

def variants(s):return list(VARIANTS[s['csvid']])

def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact mana-symbol control scope required')

def spec(d,r):
 pin=profiles()['sources'].get(r.get('name','')) if r else None
 if not pin:raise ValueError('source pin required')
 s=classify(r,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 mana-symbol recipe required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)

def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete six-primary profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])

def mana_symbols(record,color):return sum(color in symbol.split('/') for symbol in re.findall(r'\{([^}]+)\}',record['mana_cost']))

class Board(PaidBoard):
 def build(self):
  self.damage={};self.pt_boost={};p,q,c=self.owner,self.foe,self.csvid
  for a in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'deck_{a}_{i}',n,a,'library')
  if c==TITAN:self.add('pips','Underworld Dreams',p,'battlefield');self.add('bear','Walking Corpse',p,'battlefield')
  elif c==CRUX:self.add('pips','Runeclaw Bear',p,'battlefield');self.add('guard','Grizzly Bears',q,'battlefield')
  elif c==STALKER:
   self.add('grave0','Murder',p,'graveyard');self.add('grave1','Walking Corpse',p,'graveyard');self.add('foreign','Underworld Dreams',q,'graveyard')
  elif c==LIGHT:
   self.add('white','White Knight',p,'battlefield');self.add('black','Walking Corpse',p,'battlefield');self.add('foreign_white','White Knight',q,'battlefield')
  elif c==ASPECT:
   self.add('target','Runeclaw Bear',p,'battlefield');self.add('support','Runeclaw Bear',p,'battlefield');self.add('guard','Hill Giant',q,'battlefield')
  elif c==SKY:
   self.add('pips','Greater Good',p,'battlefield');self.add('ground','Runeclaw Bear',p,'battlefield');self.add('own_air','Phantom Monster',p,'battlefield');self.add('foe_air','Phantom Monster',q,'battlefield');self.add('survivor','Air Elemental',q,'battlefield');self.add('foe_ground','Runeclaw Bear',q,'battlefield')

 def symbols(self,color,player,zone='battlefield'):
  return sum(mana_symbols(self.oracle[obj['name']],color) for obj in self.objects.values() if obj['player']==player and obj['zone']==zone)

 def stats(self,r):
  obj=self.objects[r];rec=self.oracle[obj['name']]
  if r=='source' and self.csvid==CRUX:base=[self.symbols('G',obj['player'])]*2
  elif r=='source' and self.csvid==STALKER:base=[self.symbols('B',obj['player'],'graveyard')]*2
  else:base=[int(rec['power']),int(rec['toughness'])]
  if self.csvid==LIGHT and self.objects['source']['zone']=='battlefield' and obj['player']==self.objects['source']['player']:base=[n+mana_symbols(rec,'W') for n in base]
  return [n+self.pt_boost.get(r,0) for n in base]

 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   self.emit('assert_zone',player=p,zone=0,value=sum(o['player']==p and o['zone'] in ('hand','pending') for o in self.objects.values()))
   for c in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=c,value=counts[c,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,obj in self.objects.items():
   if obj['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
   if 'Creature' in self.oracle[obj['name']]['type_line']:
    power,toughness=self.stats(r);self.observe(r,'power',power);self.observe(r,'toughness',toughness);self.observe(r,'damage',self.damage.get(r,0))

 def advance(self,actor):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.emit('untap_step',player=actor);self.emit('turn',player=actor);self.damage.clear();self.pt_boost.clear()
  for r,obj in self.objects.items():
   if obj['zone']=='battlefield' and obj['player']==actor:self.tapped[r]=False

 def mature(self):self.advance(self.foe);self.advance(self.owner)

 def play(self):
  p,c=self.owner,self.csvid;fee=self.cost('source')
  if c==TITAN:fee[0]=max(0,fee[0]-self.symbols('B',p))
  amount=self.symbols('G',p);self.fund(p,fee)
  if c==ASPECT:self.emit('choose_target',ref='target',player=p)
  self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move('source','pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref='source');self.settle()
  permanent=any(t in self.oracle[self.name]['type_line'] for t in ('Creature','Enchantment','Artifact'))
  self.move('source','battlefield' if permanent else 'graveyard')
  if permanent:self.tapped['source']=False;self.emit('bind_permanent_copy',ref='source',player=p,value=c)
  if c==ASPECT:self.pt_boost['target']=amount
  if c==SKY:
   for r in ('own_air','foe_air','survivor'):
    if amount>=self.stats(r)[1]:self.move(r,'graveyard')
    else:self.damage[r]=amount
  self.state()

 def combat(self,attacker,*,trample=False):
  p,q=self.owner,self.foe;power=self.stats(attacker)[0];guard=self.stats('guard');self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1);self.tapped[attacker]=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block',ref='guard',other=attacker,value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.damage[attacker]=guard[0];self.move('guard','graveyard')
  if trample:self.life[q]-=power-guard[1]
  self.state()

 def run(self):
  self.begin()
  if self.csvid==ASPECT:self.mature()
  self.play()
  if self.csvid==CRUX:self.mature();self.combat('source',trample=True)
  if self.csvid==ASPECT:
   self.combat('target');self.emit('cleanup');self.pt_boost.clear();self.damage.clear();self.state()

def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,o);b.run();return b

def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS if v in CONTROL_VARIANTS[c] else MATRIX_GAPS))))
 return out


CONTROL_VARIANTS={c:tuple(v) for c,v in VARIANTS.items()}
_control_trial=trial
COMMON=('base_0','base_1','short_0','wrong_color_0','counter_0','replay_0')
EXTRA={TITAN:('six_0','excess_0','foe_only_0','grave_only_0','hand_only_0','added_pips_0','removed_pips_0','color_change_0','reduced_1'),
 CRUX:('many_pips_0','foe_only_0','grave_only_0','added_pips_0','removed_pips_0','color_change_0','double_source_0','put_not_cast_0'),
 STALKER:('empty_0','foe_only_0','noncreature_0','generic_0','duplicate_0','added_pips_0','removed_pips_0','dies_after_remove_0'),
 LIGHT:('nonwhite_0','pips_0','added_creature_0','removed_source_0','double_source_0','color_change_0','foreign_control_0'),
 ASPECT:('many_0','foe_target_0','removed_pips_response_0','added_pips_response_0','target_left_0','color_change_0','combat_1'),
 SKY:('one_0','two_0','four_0','foe_only_0','removed_pips_response_0','added_pips_response_0','color_change_0','shroud_0','flying_1')}
VARIANTS={c:CONTROL_VARIANTS[c]+COMMON+EXTRA[c] for c in SOURCES}
MATRIX_GAPS=['Whole pinned Oracle/source/registry remains authoritative. Independent printed symbols drive actual paid costs, live characteristic P-T, per-creature anthem, target pump or nontargeted Flying damage. No native count/stat/color/history field is fabricated.',
 'Public count/controller/zone/pip/floor/colored-fee edges use actual seeded legal cards and supporting-card paid entry, destruction, grave exile or real control transfer. Non-mana-producer witnesses keep intended shortage wallets genuine.',
 'Aspect/Sky held-spell responses use real paid Naturalize, Unsummon or Flash Ambush Viper under the existing spell-parent transport. Resolution-time amount and actual cleanup are asserted; unexecuted tails cannot be known outcomes.',
 'Zero-grave Stalker and final supporting-card exile use physical settled death evidence, not dead/unentered P-T. Reanimation and duplicate sources use real paid effects and exact live-copy bindings.',
 'Purelace, not Lifelace, supplies the white-color witness: pinned Lifelace makes green. The old proposal verbal white-Lifelace draft is explicitly superseded without changing any primary Oracle or captured control.',
 'Normal single-color mana symbols are fully exercised. Hybrid/Phyrexian/copied-face text intersections, arbitrary multi-block damage division and unoffered AI strategies remain held; no protocol/unused/sentinel baseline.']

class MatrixBoard(Board):
 def build(self):
  self.damage={};self.pt_boost={};p,q,c,m=self.owner,self.foe,self.csvid,self.mode;minimal=m=='base'
  for a in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'deck_{a}_{i}',n,a,'library')
  if c==TITAN:
   if not minimal and m not in ('foe_only','grave_only','hand_only','added_pips'):
    for i in range(2 if m=='six' else 3 if m=='excess' else 1):self.add('pips'+str(i),'Underworld Dreams',p,'battlefield')
    if m not in ('six','excess'):self.add('black','Walking Corpse',p,'battlefield')
   if m in ('foe_only','grave_only','hand_only'):
    self.add('pips0','Underworld Dreams',q if m=='foe_only' else p,{'foe_only':'battlefield','grave_only':'graveyard','hand_only':'hand'}[m])
    self.add('black','Walking Corpse',q if m=='foe_only' else p,{'foe_only':'battlefield','grave_only':'graveyard','hand_only':'hand'}[m])
   if m=='added_pips':self.add('black','Walking Corpse',p,'battlefield');self.add('change','Underworld Dreams',p,'hand')
   if m=='removed_pips':self.add('change','Naturalize',p,'hand')
   if m=='color_change':self.add('change','Purelace',p,'hand')
  elif c==CRUX:
   if not minimal and m not in ('foe_only','grave_only'):self.add('pips','Runeclaw Bear',p,'battlefield')
   if m in ('foe_only','grave_only'):self.add('pips','Leatherback Baloth',q if m=='foe_only' else p,'battlefield' if m=='foe_only' else 'graveyard')
   if m=='many_pips':self.add('many','Leatherback Baloth',p,'battlefield');self.add('noncreature','Greater Good',p,'battlefield')
   if m=='added_pips':self.add('change','Leatherback Baloth',p,'hand')
   if m=='removed_pips':self.add('change','Lightning Bolt',p,'hand')
   if m=='color_change':self.add('change','Deathlace',p,'hand')
   if m=='put_not_cast':self.setup[0]=('source',p,ZONES['graveyard'],c,0);self.objects['source']['zone']='graveyard';self.add('raiser','Zombify',p,'hand')
  elif c==STALKER:
   names=['Walking Corpse'] if minimal else [] if m in ('empty','foe_only') else ['Underworld Dreams']*2 if m=='noncreature' else ['Scaled Wurm','Murder'] if m=='generic' else ['Murder']*2 if m=='duplicate' else ['Murder'] if m=='dies_after_remove' else ['Murder','Walking Corpse']
   for i,n in enumerate(names):self.add('grave'+str(i),n,p,'graveyard')
   if m not in ('removed_pips','dies_after_remove'):self.add('foreign','Underworld Dreams',q,'graveyard')
   if m=='added_pips':self.add('change','Murder',p,'hand');self.add('victim','Runeclaw Bear',q,'battlefield')
   if m in ('removed_pips','dies_after_remove'):self.add('ooze','Scavenging Ooze',p,'battlefield')
  elif c==LIGHT:
   if not minimal and m!='nonwhite':self.add('white','White Knight',p,'battlefield')
   self.add('black','Walking Corpse',p,'battlefield');self.add('foreign_white','White Knight',q,'battlefield')
   if minimal or m in ('nonwhite','color_change'):self.add('green','Runeclaw Bear',p,'battlefield')
   if m in ('nonwhite','pips'):self.add('zero','Ornithopter',p,'battlefield')
   if m=='pips':self.add('one','Angelic Wall',p,'battlefield')
   if m=='added_creature':self.add('change','Angelic Wall',p,'hand')
   if m=='removed_source':self.add('change','Naturalize',p,'hand')
   if m=='color_change':self.add('change','Purelace',p,'hand')
   if m=='foreign_control':self.add('trader','Bazaar Trader',p,'battlefield')
  elif c==ASPECT:
   self.add('target','Ornithopter' if minimal else 'Runeclaw Bear',q if m=='foe_target' else p,'battlefield')
   if not minimal:self.add('support','Greater Good',p,'battlefield')
   if m=='many':self.add('many','Leatherback Baloth',p,'battlefield')
   if m=='combat':self.add('guard','Hill Giant',q,'battlefield')
   if m=='color_change':self.add('change','Deathlace',p,'hand')
  elif c==SKY:
   if not minimal and m not in ('one','foe_only'):self.add('pips','Greater Good',p,'battlefield')
   self.add('ground','Walking Corpse' if minimal or m in ('two','foe_only') else 'Runeclaw Bear',p,'battlefield')
   self.add('own_air','Phantom Monster',p,'battlefield');self.add('foe_air','Phantom Monster',q,'battlefield');self.add('survivor','Air Elemental',q,'battlefield');self.add('foe_ground','Runeclaw Bear',q,'battlefield')
   if m=='four':self.add('extra','Runeclaw Bear',p,'battlefield')
   if m=='foe_only':self.add('foreign_pips','Greater Good',q,'battlefield')
   if m=='color_change':self.add('change','Deathlace',p,'hand')
   if m=='shroud':self.add('shroud_air','Sphinx of Jwar Isle',q,'battlefield')
  if m=='double_source':self.add('second_source',self.name,p,'hand')
  if m=='counter':self.add('answer','Counterspell',q,'hand')
  if m=='removed_pips_response':self.add('answer','Naturalize',q,'hand')
  if m=='added_pips_response':self.add('answer','Ambush Viper',p,'hand')
  if m=='target_left':self.add('answer','Unsummon',q,'hand')

 def stats(self,r):
  obj=self.objects[r];rec=self.oracle[obj['name']]
  if obj['name']==self.name and self.csvid==CRUX:base=[self.symbols('G',obj['player'])]*2
  elif obj['name']==self.name and self.csvid==STALKER:base=[self.symbols('B',obj['player'],'graveyard')]*2
  else:base=[int(rec['power']),int(rec['toughness'])]
  if self.csvid==LIGHT:
   sources=sum(o['zone']=='battlefield' and o['name']==self.name and o['player']==obj['player'] for o in self.objects.values());base=[n+sources*mana_symbols(rec,'W') for n in base]
  return [n+self.pt_boost.get(r,0) for n in base]

 def move_source_SBA(self):
  if self.objects['source']['zone']=='battlefield' and self.csvid==STALKER and self.stats('source')[1]<=0:self.move('source','graveyard')

 def settled_effect(self,r,*,target=None,grave=None):
  name=self.objects[r]['name']
  if name in ('Naturalize','Murder','Lightning Bolt') and target:self.move(target,'graveyard')
  if name=='Zombify':self.move(grave,'battlefield');self.tapped[grave]=False;self.emit('bind_permanent_copy',ref=grave,player=self.objects[grave]['player'],value=self.rows[self.objects[grave]['name']]['csvid'])
  if name in ('Purelace','Deathlace'):self.observe(target,'color',32 if name=='Purelace' else 2)

 def witness(self,r,*,target=None,grave=None):
  p=self.objects[r]['player'];self.fund(p,self.cost(r))
  if target:self.emit('choose_target',ref=target,player=p)
  if grave:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[grave]['name']]['csvid'])
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref=r);self.settle();permanent=any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Creature','Enchantment','Artifact'));self.move(r,'battlefield' if permanent else 'graveyard')
  if permanent:self.tapped[r]=False;self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  self.settled_effect(r,target=target,grave=grave);self.move_source_SBA();self.state()

 def play(self,ref='source'):
  p,c,m=self.owner,self.csvid,self.mode;fee=self.cost(ref)
  if c==TITAN:fee[0]=max(0,fee[0]-self.symbols('B',p))
  budget=list(fee)
  if m=='short':budget[next(i for i,n in enumerate(budget) if n)]-=1
  if m=='wrong_color':i=next(i for i,n in enumerate(budget) if i and n);budget[i]-=1;budget[0]+=1
  allowed=m not in ('short','wrong_color');self.fund(p,budget)
  if c==ASPECT and allowed:self.emit('choose_target',ref='target',player=p)
  self.emit('cast',ref=ref,value=int(allowed));self.emit('require_card',ref=ref,prop='in_hand',value=int(not allowed));self.emit('assert_stack',value=int(allowed))
  if not allowed:self.state();return False
  self.pools[p]=list(ZERO);self.move(ref,'pending');self.state();self.emit('announce_spell',ref=ref)
  if m in ('counter','removed_pips_response','added_pips_response','target_left'):
   a=self.objects['answer']['player'];self.fund(a,self.cost('answer'))
   if m=='removed_pips_response':self.emit('choose_target',ref='support' if c==ASPECT else 'pips',player=a)
   if m=='target_left':self.emit('choose_target',ref='target',player=a)
   self.emit('cast_response',ref='answer',value=1);self.emit('require_card',ref='answer',prop='in_hand',value=0);self.pools[a]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.emit('assert_stack',value=0)
   if m=='added_pips_response':self.move('answer','battlefield');self.tapped['answer']=False;self.emit('bind_permanent_copy',ref='answer',player=a,value=self.rows['Ambush Viper']['csvid'])
   else:self.move('answer','graveyard')
   if m=='removed_pips_response':self.move('support' if c==ASPECT else 'pips','graveyard')
   if m=='target_left':self.move('target','hand');self.emit('bind_hand_copy',ref='target',player=self.true_owner['target'],value=self.rows[self.objects['target']['name']]['csvid'])
   if m=='counter':self.move(ref,'graveyard');self.state();return False
  else:self.settle()
  amount=self.symbols('G',p);permanent=any(t in self.oracle[self.name]['type_line'] for t in ('Creature','Enchantment','Artifact'));self.move(ref,'battlefield' if permanent else 'graveyard')
  if permanent:
   self.tapped[ref]=False;self.move_source_SBA()
   if self.objects[ref]['zone']=='battlefield':self.emit('bind_permanent_copy',ref=ref,player=p,value=c,index=int(ref=='second_source'))
  if c==ASPECT and m!='target_left':self.pt_boost['target']=amount
  if c==SKY:
   for r in ('own_air','foe_air','survivor','shroud_air'):
    if r not in self.objects:continue
    if amount>=self.stats(r)[1]:self.move(r,'graveyard')
    else:self.damage[r]=amount
  self.state();return True

 def exile_pips(self):
  self.fund(self.owner,[0,0,0,1,0,0]);self.emit('choose_zone_card',player=self.owner,value=self.rows['Murder']['csvid']);self.emit('activate',ref='ooze',value=1);self.pools[self.owner]=list(ZERO);self.emit('assert_stack',value=1);self.state();self.settle();self.move('grave0','exile');self.move_source_SBA();self.state()

 def transfer_white(self):
  self.mature();self.emit('choose_player',player=self.owner,value=self.foe);self.emit('choose_target',ref='white',player=self.owner);self.emit('activate',ref='trader',value=1);self.tapped['trader']=True;self.emit('assert_stack',value=1);self.settle();self.objects['white']['player']=self.foe;self.emit('bind_permanent_copy',ref='white',player=self.foe,value=self.rows['White Knight']['csvid'],index=1);self.state()

 def run(self):
  self.begin();c,m=self.csvid,self.mode
  if m=='color_change':self.witness('change',target='pips0' if c==TITAN else 'pips' if c in (CRUX,SKY) else 'green' if c==LIGHT else 'support')
  if c==TITAN and m in ('added_pips','removed_pips'):self.witness('change',target='pips0' if m=='removed_pips' else None)
  if m=='put_not_cast':self.witness('raiser',grave='source');return
  if c==ASPECT and m=='combat':self.mature()
  if not self.play():return
  if m=='double_source':self.play('second_source')
  if c==CRUX and m in ('added_pips','removed_pips'):self.witness('change',target='pips' if m=='removed_pips' else None)
  if c==STALKER:
   if m=='added_pips':self.witness('change',target='victim')
   if m in ('removed_pips','dies_after_remove'):self.exile_pips()
  if c==LIGHT:
   if m=='added_creature':self.witness('change')
   if m=='removed_source':self.witness('change',target='source')
   if m=='foreign_control':self.transfer_white()
  if c==ASPECT and m=='combat':self.combat('target')
  if c in (ASPECT,SKY):self.emit('cleanup');self.pt_boost.clear();self.damage.clear();self.state()


def trial(c,n,v,rows,o):
 if v in CONTROL_VARIANTS[c]:return _control_trial(c,n,v,rows,o)
 mode,p=v.rsplit('_',1);b=MatrixBoard(c,n,mode,int(p),rows,o);b.run()
 if mode=='replay':
  blank=('','','',0,0,0,0,0);run=list(b.steps);b.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
 return b
