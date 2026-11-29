"""Six paid temporary-reanimation controls, real haste actions and delayed boundaries."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='temporary_reanimation_timing_spells';PREFIX='TemporaryReanimationTimingSpellsRecipe'
PROFILE=Path(__file__).parent/'data/temporary_reanimation_timing_spells_wave9_profiles.json'
KINDS={2605:'top_exile',11455:'enemy_replacement',11661:'phyrexian',14497:'combat_sacrifice',4960:'combat_dual',13534:'upkeep_return'}
CONTROLS={c:'effect_0' for c in KINDS}
DUE={2605:[1,1,0,0,0,0],11455:[2,1,0,0,0,0],11661:[1,1,0,0,0,0],14497:[1,2,0,0,0,0],4960:[4,1,0,0,1,0],13534:[4,1,0,0,0,0]}
WITNESSES={'Fyndhorn Elves','Elvish Mystic','Grizzly Bears','Runeclaw Bear','Armored Cancrix','Ornithopter','Forest','Nameless Inversion','Murder','Plains','Mountain','Island'}
STATIC={'Grizzly Bears','Runeclaw Bear','Armored Cancrix','Ornithopter'}
GAPS=['First six sparse paid controls only; larger matrix is held for actual root input calibration. Whole Oracle is pinned, no source-only or protocol known inferred.','No precise cast-after-the-beginning-of-end-step window, indistinguishable grave-copy picker or prospective Wake19 cap is claimed. Preserve those original intentions for supported future observations.','Human0 source choices only in initial controls; AI optional hand selection or sacrifice preferences are not rules baselines.','Haste is proved by actual immediate tap-mana activation on a freshly returned Elf, including during real Cauldron combat after attacker declaration. No illegal late attacker declaration is used.','Original seeded grave references are zone indices; physical zone receipts precede fresh binding and any returned-object characteristics.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole exact normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source identity mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],control_payment=DUE[c],clauses=[o['oracle_text']])
def variants(p):return [CONTROLS[p['csvid']]]+matrix_variants(p)
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('complete source declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete profile required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented source/witness changed: '+n)
   if o[n].get('layout')!=('token' if n=='Soldier' else 'normal'):raise ValueError('exact supported card layout required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind'];self.fresh=set()
  pl=q if k=='enemy_replacement' else p
  if k=='top_exile':self.add('Grizzly Bears','buried',p,'graveyard')
  self.add('Armored Cancrix' if k=='combat_sacrifice' else 'Fyndhorn Elves','first',pl,'graveyard')
  self.add('Forest','noncreature',pl,'graveyard');self.add('Nameless Inversion','kindred',pl,'graveyard')
  if k=='enemy_replacement':self.add('Elvish Mystic','second',q,'graveyard');self.add(self.name,'source_copy',p,'hand');self.add('Murder','removal',q,'hand')
  if k=='combat_dual':self.add('Elvish Mystic','second',p,'hand');self.add('Ornithopter','attacker',p)
  if k=='combat_sacrifice':self.add('Grizzly Bears','attacker',q)
  if k=='upkeep_return':self.add('Runeclaw Bear','fodder',p)
  for who in (p,q):
   for i,n in enumerate(('Plains','Mountain','Island')):self.add(n,f'library{who}_{i}',who,'library')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return list(DUE[self.p['csvid']])
 def receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money()
  counts=Counter((self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone']!='stack');self.seen|=set(counts)
  for pl in (0,1):
   self.emit('assert_life',player=pl,value=self.life[pl])
   for z in ('hand','battlefield','graveyard','exile','library'):self.emit('assert_zone',player=pl,zone=z,value=sum(n for(who,zone,_),n in counts.items() if who==pl and zone==z))
   for i,c in enumerate(c for c in self.cards.values() if c['owner']==pl and c['zone']=='library'):self.emit('assert_zone_card',player=pl,zone='library',index=i,value=self.rows[c['name']]['csvid'])
  for pl,z,cid in sorted(self.seen):self.emit('assert_zone_multiplicity',player=pl,zone=z,index=cid,value=counts[pl,z,cid])
 def properties(self):
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.stats(c,prop))
   self.emit('assert_card',ref=ref,property='damage',value=c['damage']);self.emit('assert_card',ref=ref,property='plus1_counters',value=c['counters'])
 def returned(self,ref):
  c=self.cards[ref];c.update(zone='battlefield',player=self.owner,tapped=False,damage=0,counters=0,boost=0);self.fresh.add(ref)
 def bind(self,ref):
  c=self.cards[ref];self.emit('bind_permanent',ref=ref,player=c['player'],value=self.rows[c['name']]['csvid'])
 def tap_haste(self,ref):
  self.emit('can_activate',ref=ref,value=1);self.emit('activate',ref=ref,value=1);self.emit('assert_choices_consumed');self.cards[ref]['tapped']=True;self.pools[self.owner][3]+=1;self.emit('assert_stack',value=0);self.money();self.emit('assert_card',ref=ref,property='tapped',value=1)
 def boundary(self,upkeep=False):
  for pl in (0,1):self.fund(pl,[0]*6)
  self.active=1-self.active;self.emit('advance_scheduled_turn',value=self.active)
  for c in self.cards.values():c['damage']=0;c['boost']=0
  if upkeep:self.emit('untap_step',player=self.active);self.emit('upkeep_step',player=self.active);self.emit('turn',player=self.active,value=0)
 def start_combat(self):
  self.active=1 if self.p['kind']=='combat_sacrifice' else 0;self.emit('turn',player=self.active,value=0);self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.cards['attacker']['tapped']=True;self.emit('finish_attackers');self.settle()
 def finish_combat(self):
  self.emit('begin_blockers')
  if self.p['kind']=='combat_sacrifice':self.emit('block',ref='first',other='attacker',value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if self.p['kind']=='combat_sacrifice':self.cards['first']['damage']=2;self.cards['attacker']['zone']='graveyard'
 def source_cast(self):
  k=self.p['kind'];self.fund(0,self.source_price())
  if k=='phyrexian':self.emit('choose_x',player=0,value=0) # Redundant core X transport; callback selects MV1 and actually charges1+B.
  if k=='upkeep_return':self.emit('choose_target',player=0,ref='fodder')
  if k!='top_exile':self.emit('choose_zone_card',player=0,value=self.rows[self.cards['first']['name']]['csvid'])
  if k=='phyrexian':self.emit('choose_number',player=0,value=0)
  self.emit('cast',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=0);self.cards['source']['zone']='stack';self.stack=1;self.pools[0]=[0]*6;self.emit('assert_stack',value=1);self.money()
  if k=='upkeep_return':
   self.cards['fodder']['zone']='graveyard';cid=self.rows['Runeclaw Bear']['csvid'];self.emit('assert_zone_multiplicity',player=0,zone='battlefield',index=cid,value=0);self.emit('assert_zone_multiplicity',player=0,zone='graveyard',index=cid,value=1);self.emit('assert_zone',player=0,zone='battlefield',value=0)
  self.emit('announce_spell',ref='source')
  if k=='combat_dual':self.emit('choose_zone_card',player=0,value=self.rows['Elvish Mystic']['csvid'])
  self.settle();self.finish('source','exile' if k=='upkeep_return' else 'graveyard')
def one_case(name,cid,d,p,v,rows,o):
 if v!=CONTROLS[cid]:raise ValueError('only initial paid control qualified')
 b=Board(name,p,'effect',0,rows,o);e=b.emit;k=p['kind'];e('turn',player=0,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6)
 if k in ('combat_sacrifice','combat_dual'):b.start_combat()
 b.source_cast()
 if k!='upkeep_return':b.returned('first')
 if k=='combat_dual':b.returned('second')
 b.receipts()
 if k!='upkeep_return':
  b.bind('first')
  if k=='combat_dual':b.bind('second')
  b.properties()
  if k=='combat_sacrifice':e('assert_card',ref='first',property='sick',value=1)
  else:b.tap_haste('first')
  if k=='combat_dual':b.tap_haste('second')
  if k=='enemy_replacement':
   b.play('removal',target='first');b.cards['first']['zone']='exile';b.receipts()
   b.fund(0,[2,1,0,0,0,0]);e('choose_zone_card',player=0,value=rows['Elvish Mystic']['csvid']);e('cast',ref='source_copy',value=1);e('assert_choices_consumed');b.cards['source_copy']['zone']='stack';b.stack=1;b.pools[0]=[0]*6;e('assert_stack',value=1);b.money();e('announce_spell',ref='source_copy');b.settle();b.finish('source_copy');b.returned('second');b.receipts();b.bind('second');b.tap_haste('second')
  if k in ('combat_sacrifice','combat_dual'):b.finish_combat();b.receipts();b.properties()
  b.boundary()
  if k=='combat_dual':b.cards['first']['zone']='hand';b.cards['second']['zone']='graveyard'
  elif k=='enemy_replacement':b.cards['second']['zone']='exile'
  else:b.cards['first']['zone']='graveyard' if k=='combat_sacrifice' else 'exile'
  b.receipts();b.properties()
 else:
  b.boundary(upkeep=True);b.receipts();b.boundary(upkeep=True);b.returned('first');b.returned('fodder');b.receipts();b.bind('first');b.bind('fodder');b.properties();e('assert_card',ref='first',property='sick',value=1);e('can_activate',ref='first',value=0)
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct qualified controls required')
 validate_witnesses(o,rows);return [one_case(name,cid,d,p,v,rows,o) for v in selected]

# Full matrix is additive; the calibrated six retain their exact original factory.
pilot_case=one_case
WITNESSES|={'Counterspell',"Tormod's Crypt",'Boomerang','Arbor Armament','Shock','Memnite','Raise the Alarm','Soldier'}
STATIC|={'Memnite'}
EXTRA={2605:('empty_0','top_changed_0','recast_fresh_0'),11455:(),11661:('life_0','zero_0','x_two_0','cancel_0','recast_fresh_0'),14497:('empty_0',),4960:('decline_hand_0','no_hand_0','no_hand_1'),13534:('borrowed_cost_0','reset_cost_0','token_cost_0')}
MATRIX_GAPS=['Lunge AI core-X/phyrexian sizing and Cauldron AI optional-hand acceptance original positive intentions stay unexecuted holds. Only the separate no-hand actor1 Cauldron scene is selected; it does not replace the held optional-action expectation.','Initial failed Encore exile behavior is not normalized: all actual owner-exile expectations remain, including real early death/bounce and delayed exile.','Lunge cancellation uses the actual human optional grave selector, not a cast-return or unused-input workaround. Core-X0 is the previously calibrated redundant transport only; actual selected mana value plus Black or2-life fee stays exact.','Wake empty-grave X0 is a human actual legal-cast intention. If the source rejects it, only that observed admission prefix can be reviewed; no unexecuted timing/effects are claimed.']
def matrix_variants(p):
 cid=p['csvid'];v=['countered_0','grave_removed_0','replay_0','early_death_0','early_bounce_0']
 if cid!=11661:v+=['unfunded_0','wrong_color_1']
 if cid not in (11661,4960):v+=['effect_1']
 return v+list(EXTRA[cid])
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[s for s in self.setup if s['ref']!=ref]
 def build(self):
  super().build();p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.cost_ref='fodder';self.return_ref='first'
  if k=='enemy_replacement':
   self.remove('source_copy');self.remove('second');self.remove('removal')
  if m in ('empty',):
   self.remove('first')
   if k=='top_exile':self.remove('buried')
  if m in ('no_hand',) and k=='combat_dual':self.remove('second')
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m=='grave_removed':self.add("Tormod's Crypt",'crypt',q)
  if m in ('early_death','early_bounce','recast_fresh'):self.add('Murder' if m=='early_death' else 'Boomerang','removal',q,'hand')
  if m=='top_changed':self.add('Runeclaw Bear','top',p);self.add('Murder','response',p,'hand');self.return_ref='top'
  if k=='phyrexian' and m in ('zero','x_two'):
   c=self.cards['first'];c['name']='Memnite' if m=='zero' else 'Grizzly Bears';c['power']=c['toughness']=1 if m=='zero' else 2;next(s for s in self.setup if s['ref']=='first')['name']=c['name']
  if m=='borrowed_cost':self.cards['fodder']['owner']=q;next(s for s in self.setup if s['ref']=='fodder')['state']=['opponent_owned']
  if m=='reset_cost':self.add('Arbor Armament','armament',p,'hand');self.add('Shock','shock',p,'hand')
  if m=='token_cost':self.remove('fodder');self.add('Raise the Alarm','token_spell',p,'hand');self.cost_ref='soldier_0'
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def receipts(self):
  original=self.cards;self.cards={r:c for r,c in original.items() if c['zone']!='gone'};super().receipts();self.cards=original
 def source_price(self):
  due=list(DUE[self.p['csvid']])
  if self.p['kind']=='phyrexian':due[0]=int(self.o[self.cards['first']['name']]['cmc']);due[1]=int(self.mode!='life')
  if self.p['kind']=='combat_sacrifice' and self.mode=='empty':due[0]=0
  return due
 def prepare(self):
  if self.mode=='reset_cost':
   self.play('armament',target='fodder');self.cards['fodder']['counters']=1;self.play('shock',target='fodder');self.cards['fodder']['damage']=2;self.properties()
  if self.mode=='token_cost':self.play('token_spell');self.add_soldiers(self.owner);self.seen.add((self.owner,'graveyard',self.rows['Soldier']['csvid']));self.receipts();self.properties()
 def combat_start(self):
  self.active=self.foe if self.p['kind']=='combat_sacrifice' else self.owner;self.emit('turn',player=self.active,value=0);self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.cards['attacker']['tapped']=True;self.emit('finish_attackers');self.settle()
 def combat_end(self):
  self.emit('begin_blockers');block=self.p['kind']=='combat_sacrifice' and self.cards.get('first',{}).get('zone')=='battlefield'
  if block:self.emit('block',ref='first',other='attacker',value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if self.p['kind']=='combat_sacrifice':
   if block:self.cards['first']['damage']=2;self.cards['attacker']['zone']='graveyard'
   else:self.life[self.owner]-=2
 def cast_source(self):
  k,p,m=self.p['kind'],self.owner,self.mode;denied=m in ('unfunded','wrong_color');cancel=m=='cancel';due=self.source_price();pool=[0]*6 if m=='unfunded' else [sum(due),0,0,0,0,0] if m=='wrong_color' else due;self.fund(p,pool)
  if not denied:
   if k=='phyrexian':self.emit('choose_x',player=p,value=0)
   if k=='upkeep_return' and p==0:self.emit('choose_target',player=p,ref=self.cost_ref)
   if k!='top_exile' and 'first' in self.cards:self.emit('choose_optional_zone' if cancel else 'choose_zone_card',player=p,value=self.rows[self.cards['first']['name']]['csvid'])
   if k=='phyrexian' and not cancel:self.emit('choose_number',player=p,value=int(m=='life'))
  self.emit('cast',ref='source',value=int(not denied and not cancel));self.emit('assert_choices_consumed')
  if denied or cancel:self.emit('require_card',ref='source',property='in_hand',value=1);return False
  self.emit('require_card',ref='source',property='in_hand',value=0);self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6
  if k=='phyrexian' and m=='life':self.life[p]-=2
  self.emit('assert_stack',value=1);self.money()
  if k=='upkeep_return':
   c=self.cards[self.cost_ref];c.update(zone='gone' if c['token'] else 'graveyard',counters=0,boost=0,damage=0,tapped=False);self.emit('assert_zone_multiplicity',player=p,zone='battlefield',index=self.rows[c['name']]['csvid'],value=1 if c['token'] else 0)
   if not c['token']:self.emit('assert_zone_multiplicity',player=c['owner'],zone='graveyard',index=self.rows[c['name']]['csvid'],value=1)
  return True
 def apply_resolution(self):
  k,m=self.p['kind'],self.mode
  if m=='countered' or m=='grave_removed' and k!='top_exile':self.finish('source');return
  self.finish('source','exile' if k=='upkeep_return' else 'graveyard')
  if k!='upkeep_return' and (self.return_ref in self.cards) and self.cards[self.return_ref]['zone']=='graveyard':self.returned(self.return_ref)
  if k=='combat_dual' and 'second' in self.cards and m!='decline_hand':self.returned('second')
 def source_resolution(self):
  p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.emit('announce_spell',ref='source')
  if m=='countered':self.cast('response',response=True);self.settle(response=True);self.finish('response')
  elif m=='grave_removed':
   who=self.cards['first']['owner'];self.emit('choose_player',player=q,value=who);self.emit('activate_response',ref='crypt',value=1);self.emit('assert_choices_consumed');self.cards['crypt']['zone']='graveyard';self.stack=2;self.emit('assert_stack',value=2)
   for c in self.cards.values():
    if c['owner']==who and c['zone']=='graveyard':c['zone']='exile'
   self.settle(response=True)
  elif m=='top_changed':self.cast('response',target='top',response=True);self.settle(response=True);self.finish('response');self.cards['top'].update(zone='graveyard',tapped=False,damage=0,counters=0,boost=0)
  else:
   if k=='combat_dual' and 'second' in self.cards:self.emit('choose_optional_zone' if m=='decline_hand' else 'choose_zone_card',player=p,value=self.rows[self.cards['second']['name']]['csvid'])
   self.settle()
  self.apply_resolution()
 def fresh_actions(self):
  ref=self.return_ref;c=self.cards.get(ref)
  if not c or c['zone']!='battlefield' or self.p['kind']=='upkeep_return':return
  self.bind(ref);self.properties()
  if self.p['kind']=='combat_sacrifice':self.emit('assert_card',ref=ref,property='sick',value=1)
  elif c['name'] in ('Fyndhorn Elves','Elvish Mystic'):self.tap_haste(ref)
  else:
   self.emit('begin_attackers');self.emit('attack',ref=ref,value=1);c['tapped']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=c['power']
  if self.p['kind']=='combat_dual' and self.cards.get('second',{}).get('zone')=='battlefield':self.bind('second');self.tap_haste('second')
 def ordinary_removal(self):
  if self.mode not in ('early_death','early_bounce','recast_fresh') or self.cards.get(self.return_ref,{}).get('zone')!='battlefield':return
  ref=self.return_ref;c=self.cards[ref];self.play('removal',target=ref);c.update(zone='exile' if self.p['kind']=='enemy_replacement' else 'graveyard' if self.mode=='early_death' else 'hand',tapped=False,damage=0,counters=0,boost=0);self.receipts()
  if self.mode=='recast_fresh':
   self.emit('bind_hand',ref=ref,player=c['owner'],value=self.rows[c['name']]['csvid']);self.play(ref,destination='battlefield');c.update(tapped=False,damage=0,counters=0,boost=0);self.emit('can_activate',ref=ref,value=0)
 def delays(self):
  k,m=self.p['kind'],self.mode
  if k=='upkeep_return':
   self.boundary(upkeep=True);self.receipts();self.boundary(upkeep=True)
   if m not in ('countered','grave_removed'):
    if self.cards['first']['zone']=='graveyard':self.returned('first')
    if self.cards[self.cost_ref]['zone']=='graveyard':self.returned(self.cost_ref)
   self.receipts()
   for ref in ('first',self.cost_ref):
    if self.cards[ref]['zone']=='battlefield':self.bind(ref);self.emit('assert_card',ref=ref,property='sick',value=1)
   self.properties()
   if self.cards['first']['zone']=='battlefield':self.emit('can_activate',ref='first',value=0)
   self.ordinary_removal();self.receipts();return
  self.ordinary_removal()
  if k in ('combat_dual','combat_sacrifice'):self.combat_end();self.receipts();self.properties()
  self.boundary()
  if m!='recast_fresh':
   c=self.cards.get(self.return_ref)
   if c and c['zone']=='battlefield':c['zone']='hand' if k=='combat_dual' else 'graveyard' if k=='combat_sacrifice' else 'exile'
  if k=='combat_dual' and self.cards.get('second',{}).get('zone')=='battlefield':self.cards['second']['zone']='graveyard'
  self.receipts();self.properties()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);owner=int(seat);b=MatrixBoard(name,p,mode,owner,rows,o);b.emit('turn',player=owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare()
 if p['kind'] in ('combat_dual','combat_sacrifice'):b.combat_start()
 if b.cast_source():
  cut=len(b.steps);b.source_resolution();b.receipts();b.fresh_actions();b.delays()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 else:b.receipts();b.properties()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def one_case(name,cid,d,p,v,rows,o):return pilot_case(name,cid,d,p,v,rows,o) if v==CONTROLS[cid] else matrix_case(name,cid,d,p,v,rows,o)
