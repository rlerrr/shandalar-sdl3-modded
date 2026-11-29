"""Real public-state creature discounts with independently printed mana fees."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle

FAMILY='public_state_creature_cost_reductions';PREFIX='PublicStateCreatureCostReductionsRecipe';SEED=9025
PROFILE=Path(__file__).with_name('data')/'public_state_creature_cost_reductions_wave9_profiles.json'
HOPE,MIGHT,WILL,WOE,TREE,SERPENT=975,4797,4798,4799,12189,16878
SOURCES=(HOPE,MIGHT,WILL,WOE,TREE,SERPENT)
VARIANTS={c:('reduced_0','reduced_1') if c==HOPE else ('reduced_0',) for c in SOURCES}
GAPS=['Seven sparse paid-cast controls calibrate all six genuine cost dispatchers before a full matrix. Whole Oracle/source/witness records remain authoritative.',
 'Hope reaches its actual controller life3 with five paid Lightning Bolts and one paid Shock, all chosen by Human0. For Source1 the human opponent deals the damage; no unoffered AI self-harm, set_life or fake history is supplied.',
 'Real qualifying battlefield/graveyard/hand cards provide the other public states. No cached count, trap, reduction or mana-spend receipt is injected.',
 'Full-price/boundary/wrong-color/short resources, state transitions, controller/type/zone negatives, counter/replay, Flying/Trample/Fear, Hope multiple-block legality and Woe tap-destroy/no-regeneration remain explicit later matrix intentions. Arbitrary many-block damage allocation and unsupported AI regeneration policy stay held. No inferred known failures.']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())

def classify(r,c):
 p=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],r) or r['layout']!='normal' or 'Creature' not in r['type_line']:raise ValueError('whole pinned public-state reducer required')
 base=cost_from_oracle(r);amount=7 if c==TREE else 5 if c==SERPENT else 6
 return dict(csvid=c,model={HOPE:'own_life_at_most_three',MIGHT:'opponent_creatures_minus_own_at_least_four',WILL:'opponent_empty_hand',WOE:'both_graves_ten_creatures',TREE:'own_grave_creature_count',SERPENT:'own_grave_instant_or_sorcery_count'}[c],printed_cost=r['mana_cost'],base=base,control_discount=amount,reduced_control_fee=[max(0,base[0]-amount),*base[1:]],power=r['power'],toughness=r['toughness'],keywords=r['keywords'],oracle_text=r['oracle_text'])

def variants(s):return list(VARIANTS[s['csvid']])

def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact public-state control scope required')

def spec(d,r):
 p=profiles()['sources'].get(r.get('name','')) if r else None
 if not p:raise ValueError('source pin required')
 s=classify(r,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 public-state declaration required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)

def validate_witnesses(o,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete six-source public-state profile required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(o[n],rows[n]['csvid'])

class Board(PaidBoard):
 def build(self):
  p,q=self.owner,self.foe
  for s in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'deck_{s}_{i}',n,s,'library')
  if self.csvid==HOPE:
   for i in range(5):self.add('bolt'+str(i),'Lightning Bolt',0,'hand')
   self.add('shock','Shock',0,'hand')
  elif self.csvid==MIGHT:
   for i in range(4):self.add('enemy'+str(i),'Runeclaw Bear',q,'battlefield')
  elif self.csvid==WOE:
   for s in (0,1):
    for i in range(5):self.add(f'grave_{s}_{i}','Walking Corpse',s,'graveyard')
  elif self.csvid==TREE:
   for i in range(7):self.add('grave_'+str(i),'Walking Corpse',p,'graveyard')
  elif self.csvid==SERPENT:
   for i,n in enumerate(('Giant Growth','Divination','Giant Growth','Divination','Giant Growth')):self.add('grave_'+str(i),n,p,'graveyard')

 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   self.emit('assert_zone',player=p,zone=0,value=sum(o['player']==p and o['zone'] in ('hand','pending') for o in self.objects.values()))
   for c in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=c,value=counts[c,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    self.observe(r,'power',int(rec['power']));self.observe(r,'toughness',int(rec['toughness']));self.observe(r,'damage',0)

 def hope_history(self):
  for r in ('bolt0','bolt1','bolt2','bolt3','bolt4','shock'):
   self.fund(0,self.cost(r));self.emit('choose_player',player=0,value=self.owner);self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[0]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1);self.emit('announce_spell',ref=r);self.settle();self.move(r,'graveyard');self.life[self.owner]-=2 if r=='shock' else 3;self.state()
  self.emit('assert_life',player=self.owner,value=3)

 def run(self):
  self.begin()
  if self.csvid==HOPE:self.hope_history()
  s=classify(self.oracle[self.name],self.csvid);self.fund(self.owner,s['reduced_control_fee']);self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[self.owner]=list(ZERO);self.move('source','pending');self.emit('assert_stack',value=1);self.state();self.emit('announce_spell',ref='source');self.settle();self.move('source','battlefield');self.tapped['source']=False;self.emit('bind_permanent_copy',ref='source',player=self.owner,value=self.csvid);self.state()

def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,o);b.run();return b

def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS if v in CONTROL_VARIANTS[c] else MATRIX_GAPS))))
 return out


# The seven captured controls retain their original implementation and FULL rows.
CONTROL_VARIANTS={c:tuple(v) for c,v in VARIANTS.items()}
_control_trial=trial
COMMON=('normal','boundary','short','wrong_color','counter','replay')
EXTRA={HOPE:('flying','air_block','multiblock','foe_low'),MIGHT:('trample','own_counts','lose_discount'),
 WILL:('flying','air_block','own_hand','gain_discount','lose_discount'),
 WOE:('fear_green','fear_black','fear_artifact','destroy','own_destroy','fresh','tapped','target_left'),
 TREE:('excess','foe_grave','other_zone','gain_discount','lose_discount','ground'),
 SERPENT:('excess','foe_grave','other_zone','gain_discount','lose_discount','ground')}
VARIANTS={c:CONTROL_VARIANTS[c]+tuple(f'{m}_{p}' for m in COMMON+EXTRA[c] for p in (0,1))+ (('no_regeneration_1',) if c==WOE else ()) for c in SOURCES}
MATRIX_GAPS=[
 'Whole pinned Oracle remains authoritative; all discounts use actual public life, battlefield, hand or graveyard state. Mana funding is a wallet, never a prepayment or injected reduction.',
 'Both seats exercise independently colored fees, insufficient wallets, threshold and controller/type/zone scopes, actual responses, and replay. Raw CAN_CAST is not used as an affordability oracle.',
 'Flying/Fear/Trample have real blocker declarations and combat damage. Hope declares two genuine blockers through the production shadow path; arbitrary many-block damage division is not exposed and is held.',
 'Woe uses real paid entry, turn aging, tap/target activation, pending target movement and a Human0 paid Wrap in Vigor shield. No forced AI regeneration or synthetic shield is used.',
 'Generic off-turn creature casting rejection through bare cast and arbitrary choices among AI mana allocations are outside this contract. No inferred signatures or AI-policy/unused-choice knowns.'
]

class MatrixBoard(Board):
 def build(self):
  self.damage={};p,q,c,m=self.owner,self.foe,self.csvid,self.mode
  for a in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'deck_{a}_{i}',n,a,'library')
  normal=m=='normal';boundary=m=='boundary'
  if c==HOPE:
   recipient=q if m=='foe_low' else p
   self.damage_recipient=recipient
   if not normal:
    for i in range(4 if boundary else 5):self.add('bolt'+str(i),'Lightning Bolt',0,'hand')
    for i in range(2 if boundary else 1):self.add('shock'+str(i),'Shock',0,'hand')
  elif c==MIGHT:
   enemy=0 if normal else 3 if boundary else 5 if m=='own_counts' else 4
   for i in range(enemy):self.add('enemy'+str(i),'Runeclaw Bear',q,'battlefield')
   if boundary:self.add('type_decoy','Spellbook',q,'battlefield')
   if m=='own_counts':self.add('own_count','Runeclaw Bear',p,'battlefield')
   if m=='lose_discount':self.add('change','Lightning Bolt',p,'hand')
  elif c==WILL:
   if normal or boundary or m=='gain_discount':self.add('hand_fact','Spellbook' if m=='gain_discount' else 'Forest',q,'hand')
   if m=='own_hand':self.add('own_hand_fact','Forest',p,'hand')
   if m=='lose_discount':self.add('change','Reach Through Mists',q,'hand')
  elif c==WOE:
   count=0 if normal else 9 if boundary else 10
   for i in range(count):self.add('grave'+str(i),'Walking Corpse',p if i%2==0 else q,'graveyard')
   if boundary:self.add('type_decoy','Spellbook',p,'graveyard')
  elif c in (TREE,SERPENT):
   maximum=7 if c==TREE else 5
   count=0 if normal else maximum-1 if boundary or m=='gain_discount' else maximum+3 if m=='excess' else maximum
   seat=q if m=='foe_grave' else p;zone='exile' if m=='other_zone' else 'graveyard'
   for i in range(count):self.add('grave'+str(i),'Walking Corpse' if c==TREE else ('Giant Growth' if i%2==0 else 'Divination'),seat,zone)
   # Same physical count of nonqualifying cards proves the type filter.
   if boundary:
    self.add('nonqualifier','Spellbook' if c==TREE else 'Walking Corpse',p,'graveyard')
   if m=='gain_discount':
    self.add('change','Lightning Bolt',p,'hand')
    if c==TREE:self.add('growth_victim','Runeclaw Bear',p,'battlefield')
   if m=='lose_discount':self.add('change','Zombify' if c==TREE else 'Scavenging Ooze',p,'hand' if c==TREE else 'battlefield')
  if m=='counter':self.add('answer','Counterspell',q,'hand')
  if m in ('flying','air_block','trample','ground','fear_green','fear_black','fear_artifact'):
   self.add('guard','Wind Drake' if m=='air_block' else 'Walking Corpse' if m=='fear_black' else 'Silver Myr' if m=='fear_artifact' else 'Runeclaw Bear',q,'battlefield')
  if m=='multiblock':
   for i in range(2):self.add('attacker'+str(i),'Runeclaw Bear',q,'battlefield')
  if m in ('destroy','own_destroy','fresh','tapped','target_left','no_regeneration'):
   self.add('victim','Runeclaw Bear',p if m=='own_destroy' else q,'battlefield')
   if m=='tapped':self.add('victim2','Grizzly Bears',q,'battlefield')
   if m=='target_left':self.add('answer','Unsummon',q,'hand')
   if m=='no_regeneration':self.add('shield','Wrap in Vigor',q,'hand')

 def state(self):
  start=len(self.steps);super().state()
  for i in range(start,len(self.steps)):
   s=self.steps[i]
   if s[0]=='assert_card' and s[3]=='damage':self.steps[i]=(*s[:5],self.damage.get(s[1],0),*s[6:])

 def paid(self,r,*,target=None,recipient=None,grave=None):
  a=self.objects[r]['player'];self.fund(a,list(ZERO) if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}' else self.cost(r))
  if target:self.emit('choose_target',ref=target,player=a)
  if recipient is not None:self.emit('choose_player',player=a,value=recipient)
  if grave:self.emit('choose_zone_card',player=a,value=self.rows[self.objects[grave]['name']]['csvid'])
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[a]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1);self.emit('announce_spell',ref=r);self.settle()
  permanent=any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Creature','Artifact','Enchantment','Planeswalker'))
  self.move(r,'battlefield' if permanent else 'graveyard')
  if permanent:self.tapped[r]=False;self.emit('bind_permanent_copy',ref=r,player=a,value=self.rows[self.objects[r]['name']]['csvid'])

 def history(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==HOPE and m!='normal':
   for r in [r for r in self.objects if r.startswith(('bolt','shock'))]:
    self.paid(r,recipient=self.damage_recipient);self.life[self.damage_recipient]-=3 if r.startswith('bolt') else 2;self.state()
  if c==MIGHT and m=='lose_discount':self.paid('change',target='enemy0');self.move('enemy0','graveyard');self.state()
  if c==WILL and m=='gain_discount':self.emit('turn',player=q);self.paid('hand_fact');self.emit('turn',player=p);self.state()
  if c==WILL and m=='lose_discount':self.paid('change');self.draw(q);self.state()
  if c==TREE and m=='gain_discount':self.paid('change',target='growth_victim');self.move('growth_victim','graveyard');self.state()
  if c==SERPENT and m=='gain_discount':self.paid('change',recipient=q);self.life[q]-=3;self.state()
  if c==TREE and m=='lose_discount':
   r='grave0';self.paid('change',grave=r);self.move(r,'battlefield');self.tapped[r]=False;self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid']);self.state()
  if c==SERPENT and m=='lose_discount':
   self.fund(p,[0,0,0,1,0,0]);self.emit('choose_zone_card',player=p,value=self.rows[self.objects['grave0']['name']]['csvid']);self.emit('activate',ref='change',value=1);self.pools[p]=list(ZERO);self.emit('assert_stack',value=1);self.state();self.settle();self.move('grave0','exile');self.state()

 def actual_fee(self):
  p,q,c=self.owner,self.foe,self.csvid;base=list(classify(self.oracle[self.name],c)['base'])
  def count(seat,zone,types):return sum(o['player']==seat and o['zone']==zone and any(t in self.oracle[o['name']]['type_line'] for t in types) for o in self.objects.values())
  if c==HOPE:discount=6 if self.life[p]<=3 else 0
  elif c==MIGHT:discount=6 if count(q,'battlefield',('Creature',))-count(p,'battlefield',('Creature',))>=4 else 0
  elif c==WILL:discount=6 if not any(o['player']==q and o['zone']=='hand' for o in self.objects.values()) else 0
  elif c==WOE:discount=6 if sum(count(a,'graveyard',('Creature',)) for a in (0,1))>=10 else 0
  else:discount=count(p,'graveyard',('Creature',) if c==TREE else ('Instant','Sorcery'))
  base[0]=max(0,base[0]-discount);return base

 def source_cast(self):
  fee=self.actual_fee();budget=list(fee);m,p=self.mode,self.owner
  if m=='short':budget[next(i for i,v in enumerate(budget) if v)]-=1
  if m=='wrong_color':i=next(i for i,v in enumerate(budget) if i and v);budget[i]-=1;budget[0]+=1
  self.fund(p,budget);allowed=m not in ('short','wrong_color');self.emit('cast',ref='source',value=int(allowed));self.emit('require_card',ref='source',prop='in_hand',value=int(not allowed));self.emit('assert_stack',value=int(allowed))
  if not allowed:self.state();return False
  self.pools[p]=[a-b for a,b in zip(budget,fee)];self.move('source','pending');self.state();self.emit('announce_spell',ref='source')
  if m=='counter':
   self.fund(self.foe,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.emit('require_card',ref='answer',prop='in_hand',value=0);self.pools[self.foe]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard');self.emit('assert_stack',value=0);self.state();return False
  self.settle();self.move('source','battlefield');self.tapped['source']=False;self.emit('bind_permanent_copy',ref='source',player=p,value=self.csvid);self.state();return True

 def advance(self,actor):
  for a in (0,1):self.fund(a,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.damage.clear();self.emit('untap_step',player=actor);self.emit('turn',player=actor)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==actor:self.tapped[r]=False

 def combat(self):
  p,q,m=self.owner,self.foe,self.mode
  if m=='multiblock':
   self.advance(q);self.emit('begin_attackers')
   for r in ('attacker0','attacker1'):self.emit('attack',ref=r,value=1);self.tapped[r]=True
   self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
   for r in ('attacker0','attacker1'):self.emit('block',ref='source',other=r,value=1)
   self.observe('source','blocking_count',2);self.state();return
  self.advance(q);self.advance(p);self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  legal=m not in ('flying','fear_green');self.emit('block',ref='guard',other='source',value=int(legal));self.observe('guard','blocking_count',int(legal));self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  power=int(self.oracle[self.name]['power'])
  if legal:
   self.damage['source']=int(self.oracle[self.objects['guard']['name']]['power']);guard_toughness=int(self.oracle[self.objects['guard']['name']]['toughness']);self.move('guard','graveyard')
   if m=='trample':self.life[q]-=max(0,power-guard_toughness)
  else:self.life[q]-=power
  self.state()

 def woe_ability(self):
  p,q,m=self.owner,self.foe,self.mode
  if m=='fresh':self.emit('can_activate',ref='source',value=0);self.emit('activate',ref='source',value=0);self.state();return
  self.advance(q);self.advance(p)
  if m=='no_regeneration':self.paid('shield');self.state()
  self.fund(p,ZERO);self.emit('can_activate',ref='source',value=1);self.emit('choose_target',ref='victim',player=p);self.emit('activate',ref='source',value=1);self.tapped['source']=True;self.emit('assert_stack',value=1);self.observe('victim','in_play',1);self.state()
  if m=='target_left':
   self.fund(q,self.cost('answer'))
   # Real ability-parent response transport, as in accepted Arcum/Wayfarer scenes.
   if p==1:self.emit('choose_priority',ref='answer',player=q)
   self.emit('choose_target',ref='victim',player=q)
   if p==0:self.emit('cast',ref='answer',value=1);self.emit('require_card',ref='answer',prop='in_hand',value=0);self.emit('assert_stack',value=2)
   self.settle();self.pools[q]=list(ZERO);self.move('answer','graveyard');self.move('victim','hand');self.emit('bind_hand_copy',ref='victim',player=q,value=self.rows[self.objects['victim']['name']]['csvid'])
  else:self.settle();self.move('victim','graveyard')
  self.state();self.emit('can_activate',ref='source',value=0)
  if m=='tapped':self.emit('activate',ref='source',value=0);self.state()

 def run(self):
  self.begin();self.history()
  if not self.source_cast():return
  if self.mode in ('flying','air_block','trample','ground','fear_green','fear_black','fear_artifact','multiblock'):self.combat()
  elif self.mode in ('destroy','own_destroy','fresh','tapped','target_left','no_regeneration'):self.woe_ability()


def trial(c,n,v,rows,o):
 if v in CONTROL_VARIANTS[c]:return _control_trial(c,n,v,rows,o)
 mode,p=v.rsplit('_',1);b=MatrixBoard(c,n,mode,int(p),rows,o);b.run()
 if mode=='replay':
  blank=('','','',0,0,0,0,0);run=list(b.steps);b.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
 return b
