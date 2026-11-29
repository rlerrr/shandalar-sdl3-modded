"""Actual paid RulesEngine casts from owned graveyard and exile."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle

FAMILY='self_zone_creature_cast_payments';PREFIX='SelfZoneCreatureCastPaymentsRecipe';SEED=9024
PROFILE=Path(__file__).with_name('data')/'self_zone_creature_cast_payments_wave9_profiles.json'
PHOENIX,SCOURGE,CRAWLER,PROWLER,SQUEE,ETERNAL=10233,15538,12191,14583,18516,16091
SOURCES=(PHOENIX,SCOURGE,CRAWLER,PROWLER,SQUEE,ETERNAL)
VARIANTS={PHOENIX:('grave_0',),SCOURGE:('grave_0','grave_1'),CRAWLER:('grave_0',),PROWLER:('grave_0',),SQUEE:('grave_0','exile_0'),ETERNAL:('exile_1',)}
WUBRG=[0,1,1,1,1,1]
GAPS=['Sparse native-menu paid-effect controls calibrate six distinct whole-card contracts before the full matrix. Source Oracle/registry and all printed riders remain pinned.',
 'The native Phoenix mode is RETURN_TO_PLAY_MODIFIED rather than CAST. Correct Oracle still requires a graveyard cast; a real paid Secrets of the Dead provides independent draw/library evidence. No cast event is synthesized or silently replaced with entry.',
 'Creature self-casts use the actual RulesEngine24922 prepare/bind/menu/activate path; cast_graveyard intentionally supports only Instant/Sorcery. Actual native menus and costs are supplied, not a forged permission or prepayment.',
 'Both sacrifice cost seats use two distinct, interchangeable controlled Walking Corpses; human actual TARGETs are supplied, AI automatic selection is not forced. No arbitrary AI identity claim.',
 'Eternal Scourge belongs to seat1 so its opposing targeted Growth is a genuinely chosen human0 action. Its own paid hand/exile casting uses actual AI1 menu/cost presentation, with no assumed opponent pump strategy.',
 'Independent normal-fee/type/color/budget/qualifier/removal/Flying/cannot-block/unblockable/opponent-ability/replay/ownership contrasts await these controls. Generic offturn Sorcery rejection, artificial mid-helper pauses and unsupported commander flags remain held. No inferred known failures.']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())

def classify(r,c):
 pin=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r['layout']!='normal' or 'Creature' not in r['type_line']:raise ValueError('whole pinned self-zone creature required')
 return dict(csvid=c,model={PHOENIX:'grave_WUBRG_two_entry_counters',SCOURGE:'grave_BB_sacrifice_two_creatures',CRAWLER:'grave_controlled_Zombie_B',PROWLER:'grave_black_or_green_permanent_2U',SQUEE:'grave_or_exile_1RR',ETERNAL:'exile_3_opponent_target_exile'}[c],printed_cost=r['mana_cost'],base=cost_from_oracle(r),grave_fee=list(WUBRG) if c==PHOENIX else [0,2,0,0,0,0] if c==SCOURGE else cost_from_oracle(r),power=r['power'],toughness=r['toughness'],keywords=r['keywords'],oracle_text=r['oracle_text'])

def variants(s):return list(VARIANTS[s['csvid']])

def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact self-zone control scope required')

def spec(d,r):
 pin=profiles()['sources'].get(r.get('name','')) if r else None
 if not pin:raise ValueError('source pin required')
 s=classify(r,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 self-zone declaration required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)

def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses','runtime_effects'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete self-zone profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])
 if set(p['runtime_effects'])!={'RulesEngine'}:raise ValueError('actual RulesEngine runtime identity required')
 r=p['runtime_effects']['RulesEngine']['registry']
 from generate_cases import registry
 if r['csvid']!=24922 or r not in registry() or r['handler']!='manalinkeh_card_rules_engine':raise ValueError('RulesEngine identity drift')

class Board(PaidBoard):
 def build(self):
  p,q=self.owner,self.foe
  if self.mode=='grave':
   row=self.setup[0];self.setup[0]=(row[0],row[1],ZONES['graveyard'],row[3],row[4]);self.objects['source']['zone']='graveyard'
  for s in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'deck_{s}_{i}',n,s,'library')
  self.add('observer','Secrets of the Dead',p,'hand')
  if self.csvid==SCOURGE:
   for i in range(2):self.add('payer'+str(i),'Walking Corpse',p,'battlefield')
  if self.csvid==CRAWLER:self.add('qualifier','Walking Corpse',p,'battlefield')
  if self.csvid==PROWLER:self.add('qualifier','Phyrexian Reclamation',p,'battlefield')
  if self.mode=='exile':self.add('exiler','Giant Growth' if self.csvid==ETERNAL else 'Swords to Plowshares',q,'hand')

 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   for c in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=c,value=counts[c,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    self.observe(r,'power',int(rec['power'])+self.counters[r]);self.observe(r,'toughness',int(rec['toughness'])+self.counters[r]);self.observe(r,'damage',0)
   if r=='source' and self.csvid==PHOENIX:self.emit('assert_counter',ref=r,prop='plus1',value=self.counters[r])

 def plain(self,ref,*,target=None):
  p=self.objects[ref]['player'];self.fund(p,self.cost(ref))
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=ref,value=1);self.emit('require_card',ref=ref,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(ref,'pending');self.emit('assert_stack',value=1);self.emit('announce_spell',ref=ref);self.settle();rec=self.oracle[self.objects[ref]['name']]
  if ref=='exiler':
   # Opponent Growth triggers Eternal's own exile first and then fizzles.
   # Swords actually exiles Squee and gains its controller printed power2.
   self.move('source','exile')
   if self.csvid==SQUEE:self.life[self.owner]+=int(self.oracle[self.name]['power'])
  permanent=any(t in rec['type_line'] for t in ('Creature','Artifact','Enchantment'));self.move(ref,'battlefield' if permanent else 'graveyard');self.tapped[ref]=False
  if permanent:self.emit('bind_permanent_copy',ref=ref,player=p,value=self.rows[rec['name']]['csvid'])
  self.state()

 def run(self):
  self.begin();p,c=self.owner,self.csvid
  # Production sees the real declared grave card, or the genuine hand source
  # before its actual cast/exile; no source copy or rules flag is injected.
  self.emit('prepare_graveyard_abilities');self.emit('bind_internal_effect',ref='rules',player=p,value=24922)
  self.plain('observer')
  if self.mode=='exile':self.plain('source');self.plain('exiler',target='source')
  self.emit('turn',player=p);self.current=p;fee=self.cost('source') if self.mode=='exile' else classify(self.oracle[self.name],c)['grave_fee'];self.fund(p,fee)
  self.emit('require_can_activate',ref='rules',value=1);self.emit('choose_dialog',player=p,value=1)
  if c==SCOURGE and p==0:
   for i in range(2):self.emit('choose_target',ref='payer'+str(i),player=p)
  self.emit('activate',ref='rules',value=1);self.pools[p]=list(ZERO)
  if c==SCOURGE:
   for i in range(2):self.move('payer'+str(i),'graveyard')
  # Phoenix's native pending object is an activation, while the printed
  # expectation remains a cast. Secrets provides actual independent evidence.
  self.settle();self.move('source','battlefield');self.tapped['source']=False;self.counters['source']=2 if c==PHOENIX and self.mode=='grave' else 0;self.emit('bind_permanent_copy',ref='source',player=p,value=c)
  if self.mode=='grave':self.draw(p)
  self.state()

def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,o);b.run();return b

def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS))))
 return out

CONTROL_VARIANTS={c:tuple(v) for c,v in VARIANTS.items()}
COMMON=('hand_0','hand_1','short_0','wrong_color_0','cancel_0','foreign_only_0','replay_0')
EXTRA={PHOENIX:('grave_1','normal_fee_grave_0','flying_0','put_not_cast_0'),
 SCOURGE:('one_payer_0','noncreature_payer_0','foe_payers_0','mixed_payers_0','foreign_payers_0','flying_0','normal_fee_grave_0','put_not_cast_0'),
 CRAWLER:('no_qualifier_0','foe_qualifier_0','hand_qualifier_0','wrong_subtype_0','removed_qualifier_0','cannot_block_0'),
 PROWLER:('green_permanent_0','no_qualifier_0','foe_qualifier_0','colorless_land_0','removed_qualifier_0','cannot_block_0','unblockable_0'),
 SQUEE:('grave_1','exile_1','recast_0'),ETERNAL:('own_target_0','opponent_ability_1')}
VARIANTS={c:CONTROL_VARIANTS[c]+(COMMON if c!=ETERNAL else ('hand_0','hand_1','short_1','colored_payment_1','cancel_1','grave_denied_1','replay_1'))+EXTRA[c] for c in SOURCES}
_control_trial=trial

class MatrixBoard(Board):
 def build(self):
  m,c,p,q=self.mode,self.csvid,self.owner,self.foe;self.bonus=0
  self.origin='hand' if m in ('hand','own_target','opponent_ability') else 'exile' if m=='exile' or c==ETERNAL and m!='grave_denied' else 'grave'
  self.mode=self.origin;super().build();self.mode=m
  def change(r,*,name=None,seat=None,zone=None,foreign=False):
   i=next(i for i,s in enumerate(self.setup) if s[0]==r);old=self.setup[i];n=name or self.objects[r]['name'];a=old[1] if seat is None else seat;z=old[2] if zone is None else ZONES[zone];self.setup[i]=(r,a,z,self.rows[n]['csvid'],16 if foreign else 0);self.objects[r]=dict(name=n,player=a,zone=next(k for k,v in ZONES.items() if v==z));self.true_owner[r]=1-a if foreign else a
  def drop(r):
   if r in self.objects:self.setup[:]=[s for s in self.setup if s[0]!=r];del self.objects[r]
  if m=='hand':
   for r in ('qualifier','payer0','payer1'):drop(r)
  if m=='foreign_only':change('source',seat=q)
  if m=='one_payer':drop('payer1')
  if m=='noncreature_payer':change('payer1',name='Spellbook')
  if m=='foe_payers':
   for i in range(2):change('payer'+str(i),seat=q)
  if m=='mixed_payers':change('payer1',name='Grizzly Bears')
  if m=='foreign_payers':
   for i in range(2):change('payer'+str(i),foreign=True)
  if m=='normal_fee_grave' and c==SCOURGE:
   for i in range(2):drop('payer'+str(i))
  if m=='no_qualifier':drop('qualifier')
  if m=='foe_qualifier':change('qualifier',seat=q)
  if m=='hand_qualifier':change('qualifier',zone='hand')
  if m=='wrong_subtype':change('qualifier',name='Child of Night')
  if m=='green_permanent':change('qualifier',name='Fecundity')
  if m=='colorless_land':change('qualifier',name='Forest')
  if m=='removed_qualifier':self.add('remove','Lightning Bolt' if c==CRAWLER else 'Disenchant',q,'hand')
  if m=='put_not_cast':self.add('raiser','Zombify',p,'hand')
  if m in ('flying','cannot_block','unblockable'):self.add('combatant','Runeclaw Bear',q,'battlefield')
  if m=='recast':self.add('exiler','Swords to Plowshares',q,'hand')
  if m=='own_target':self.add('own_spell','Giant Growth',p,'hand')
  if m=='opponent_ability':self.add('pinger','Prodigal Sorcerer',q,'battlefield')

 def state(self):
  start=len(self.steps);super().state()
  if self.bonus:
   for i in range(start,len(self.steps)):
    s=self.steps[i]
    if s[0]=='assert_card' and s[1]=='source' and s[3] in ('power','toughness'):self.steps[i]=(*s[:5],s[5]+self.bonus,*s[6:])

 def prepare(self):
  self.begin();self.emit('prepare_graveyard_abilities');self.emit('bind_internal_effect',ref='rules',player=self.owner,value=24922);self.plain('observer')

 def reach_origin(self):
  if self.origin=='exile':self.plain('source');self.plain('exiler',target='source')

 def fee(self):
  return self.cost('source') if self.origin=='exile' else classify(self.oracle[self.name],self.csvid)['grave_fee']

 def denied(self):
  p,m=self.owner,self.mode;fee=list(self.fee())
  if m=='short':fee[next(i for i,v in enumerate(fee) if v)]-=1
  if m=='wrong_color':i=next(i for i,v in enumerate(fee) if i and v);fee[i]-=1;fee[0]+=1
  if m=='normal_fee_grave':fee=self.cost('source')
  self.emit('turn',player=p);self.fund(p,fee);self.emit('can_activate',ref='rules',value=0);self.emit('activate',ref='rules',value=0);self.emit('assert_stack',value=0);self.state()

 def pay(self,*,cancel=False,colored=False):
  p,c=self.owner,self.csvid;self.emit('turn',player=p);self.current=p;self.fund(p,[0,0,0,0,3,0] if colored else self.fee());self.emit('require_can_activate',ref='rules',value=1);self.emit('choose_dialog',player=p,value=0 if cancel else 1)
  if c==SCOURGE and p==0 and not cancel:
   for i in range(2):self.emit('choose_target',ref='payer'+str(i),player=p)
  self.emit('activate',ref='rules',value=0 if cancel else 1)
  if cancel:self.emit('assert_stack',value=0);self.state();return
  self.pools[p]=list(ZERO)
  if c==SCOURGE:
   for i in range(2):self.move('payer'+str(i),'graveyard')
  self.settle();self.move('source','battlefield');self.tapped['source']=False;self.counters['source']=2 if c==PHOENIX and self.origin=='grave' else 0;self.emit('bind_permanent_copy',ref='source',player=p,value=c)
  if self.origin=='grave':self.draw(p)
  self.state()

 def remove_qualifier(self):
  q=self.foe;self.fund(q,self.cost('remove'));self.emit('choose_target',ref='qualifier',player=q);self.emit('cast',ref='remove',value=1);self.emit('require_card',ref='remove',prop='in_hand',value=0);self.pools[q]=list(ZERO);self.settle();self.move('remove','graveyard');self.move('qualifier','graveyard');self.state()

 def reanimate(self):
  p=self.owner;self.fund(p,self.cost('raiser'));self.emit('choose_zone_card',player=p,value=self.csvid);self.emit('cast',ref='raiser',value=1);self.emit('require_card',ref='raiser',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.settle();self.move('raiser','graveyard');self.move('source','battlefield');self.counters['source']=0;self.tapped['source']=False;self.emit('bind_permanent_copy',ref='source',player=p,value=self.csvid);self.state()

 def advance(self,actor):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.emit('untap_step',player=actor);self.emit('turn',player=actor)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==actor:self.tapped[r]=False

 def combat(self):
  p,q=self.owner,self.foe
  if self.mode=='cannot_block':
   self.advance(q);self.emit('begin_attackers');self.emit('attack',ref='combatant',value=1);self.tapped['combatant']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block',ref='source',other='combatant',value=0);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[p]-=2
  else:
   self.advance(q);self.advance(p);self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block',ref='combatant',other='source',value=0);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=int(self.oracle[self.name]['power'])+self.counters['source']
  self.state()

 def opponent_ability(self):
  p,q=self.owner,self.foe;self.plain('source');self.advance(q);self.emit('choose_target',ref='source',player=q);self.emit('activate',ref='pinger',value=1);self.tapped['pinger']=True;self.settle();self.move('source','exile');self.state();self.advance(p);self.origin='exile';self.pay()

 def run(self):
  self.prepare();m=self.mode
  if m=='hand':self.plain('source');return
  if m=='own_target':self.plain('source');self.bonus=3;self.plain('own_spell',target='source');return
  if m=='opponent_ability':self.opponent_ability();return
  if m=='put_not_cast':self.reanimate();return
  self.reach_origin()
  if m=='removed_qualifier':self.remove_qualifier()
  if m in ('short','wrong_color','foreign_only','normal_fee_grave','one_payer','noncreature_payer','foe_payers','no_qualifier','foe_qualifier','hand_qualifier','wrong_subtype','colorless_land','removed_qualifier','grave_denied'):self.denied();return
  self.pay(cancel=m=='cancel',colored=m=='colored_payment')
  if m in ('flying','cannot_block','unblockable'):self.combat()
  if m=='recast':self.plain('exiler',target='source');self.origin='exile';self.pay()

def trial(c,n,v,rows,o):
 if v in CONTROL_VARIANTS[c]:return _control_trial(c,n,v,rows,o)
 mode,p=v.rsplit('_',1);b=MatrixBoard(c,n,mode,int(p),rows,o);b.run()
 if mode=='replay':
  run=list(b.steps);blank=('','','',0,0,0,0,0);b.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
 return b
