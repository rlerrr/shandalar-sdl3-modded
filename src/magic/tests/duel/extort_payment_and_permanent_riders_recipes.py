"""Real paid Extort and four complete permanent compositions; private pilot controls."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='extort_payment_and_permanent_riders';PREFIX='ExtortPaymentAndPermanentRidersRecipe'
PROFILE=Path(__file__).parent/'data/extort_payment_and_permanent_riders_wave9_profiles.json'
KINDS={12895:'tapped_entry',12917:'swamp_mana',13081:'remove_counter',13193:'granted_instances'}
CONTROLS={c:'effect_0' for c in KINDS}
WITNESSES={'Sol Ring','Swamp','Forest','Grizzly Bears','Hill Giant','Surge Node','Plains','Mountain','Island'}
STATIC={'Grizzly Bears','Hill Giant'}
GAPS=['Multiplayer and unavailable separately pending Extort response windows remain unexecuted; actual announcement uses the accepted shared Extort protocol.','Only human0 Extort acceptance is enrolled in the first controls; no autonomous AI optional-choice outcome is an Oracle legality baseline.','Thrull actual charge counter receipt is observed only after paid Surge Node entry. Land/counterless AI target policy and terminal life-payment boundaries require separate supported scenes.','All successful creature/enchantment casts use actual legal main phases. True scheduled-turn aging, untap and main handoff do not replace real history with a phase shortcut.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('complete pinned normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],mana=price(o),fee='{W/B}',clauses=[o['oracle_text']])
def variants(p):return [CONTROLS[p['csvid']]]+matrix_variants(p)
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('complete exact declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('whole profile pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented pin changed: '+n)
   if o[n].get('layout')!='normal':raise ValueError('normal witness required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind'];self.fresh=True
  self.add('Sol Ring','witness',p,'hand')
  if k=='granted_instances':self.add('Grizzly Bears','team',p)
  if k=='tapped_entry':self.add('Grizzly Bears','opponent_entry',q,'hand')
  if k=='swamp_mana':self.add('Swamp','swamp',p)
  if k=='remove_counter':self.add('Surge Node','node',p,'hand')
  for pl in (p,q):
   for i,n in enumerate(('Plains','Mountain','Island')):self.add(n,f'library{pl}_{i}',pl,'library')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return list(self.p['mana'])
 def checks(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money()
  counts=Counter((self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone']!='stack');self.seen|=set(counts)
  for pl in (0,1):
   self.emit('assert_life',player=pl,value=self.life[pl])
   for z in ('hand','battlefield','graveyard','library','exile'):self.emit('assert_zone',player=pl,zone=z,value=sum(n for(who,zone,_),n in counts.items() if who==pl and zone==z))
   for i,c in enumerate(c for c in self.cards.values() if c['owner']==pl and c['zone']=='library'):self.emit('assert_zone_card',player=pl,zone='library',index=i,value=self.rows[c['name']]['csvid'])
  for pl,z,cid in sorted(self.seen):self.emit('assert_zone_multiplicity',player=pl,zone=z,index=cid,value=counts[pl,z,cid])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   if self.typ(c,'Creature'):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.stats(c,prop))
    self.emit('assert_card',ref=ref,property='damage',value=0);self.emit('assert_card',ref=ref,property='plus1_counters',value=c['counters'])
    if ref=='source':self.emit('assert_card',ref=ref,property='sick',value=int(self.fresh))
 def age(self):
  for pl in (0,1):self.fund(pl,[0]*6)
  for _ in range(2):
   self.active=1-self.active;self.emit('advance_scheduled_turn',value=self.active);self.emit('untap_step',player=self.active);self.emit('turn',player=self.active,value=0)
  self.fresh=False
 def paid_extort(self):
  count=2 if self.p['kind']=='granted_instances' else 1
  self.cast('witness',pool=[1,count,0,0,0,0]);self.emit('choose_trigger_source',player=self.owner,ref='source');self.emit('announce_spell',ref='witness');self.emit('assert_unused_choices',value=0);self.settle();self.finish('witness','battlefield');self.pools[self.owner][1]-=count;self.life[self.owner]+=count;self.life[self.foe]-=count;self.checks()
def one_case(name,cid,d,p,v,rows,o):
 if v!=CONTROLS[cid]:raise ValueError('unqualified initial control')
 b=Board(name,p,'effect',0,rows,o);e=b.emit;e('turn',player=0,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6)
 if p['kind']=='remove_counter':b.play('node',destination='battlefield');e('assert_counter',ref='node',counter_kind='charge',value=6)
 b.play('source',destination='battlefield');b.checks();b.paid_extort()
 if p['kind']=='tapped_entry':
  e('turn',player=1,value=0);b.active=1;b.play('opponent_entry',destination='battlefield');b.cards['opponent_entry']['tapped']=True
 elif p['kind']=='swamp_mana':
  e('activate',ref='swamp',value=1);e('assert_choices_consumed');b.cards['swamp']['tapped']=True;b.pools[0][1]+=2;e('assert_stack',value=0)
 elif p['kind']=='remove_counter':
  b.age();e('can_activate',ref='source',value=1);e('choose_target',player=0,ref='node');e('activate',ref='source',value=1);e('assert_choices_consumed');b.life[0]-=2;b.cards['source']['tapped']=True;b.stack=1;e('assert_stack',value=1);e('assert_life',player=0,value=19);e('assert_card',ref='source',property='tapped',value=1);e('assert_counter',ref='node',counter_kind='charge',value=6);e('choose_dialog',player=0,value=0);b.settle();e('assert_counter',ref='node',counter_kind='charge',value=5)
 b.checks()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct actual supported controls required')
 validate_witnesses(o,rows)
 return [one_case(name,cid,d,p,v,rows,o) for v in selected]

# Additive calibrated compositions; the four captured controls use their exact factory.
pilot_case=one_case
WITNESSES|={'Counterspell','Disenchant','Murder','Darksteel Citadel','Primal Rage','Underground Sea','Basilica Screecher','Arbor Armament'}
MATRIX_EXTRA={12895:('artifact_entry_0','artifact_land_0','other_types_0'),12917:('nonbasic_swamp_0','wrong_subtype_0','opponent_swamp_0'),13081:('fresh_0','enemy_charge_0','plus1_0','counterless_0','life_three_0'),13193:('alone_0','new_team_0','intrinsic_0','two_pontiffs_0','one_fee_0')}
MATRIX_GAPS=['Counterless human nonland is legal even though native AI target policy rejects it; only human0 counterless scene is enrolled. No AI-policy eligibility knowns.','Thrull land-only selector and removal above a pending activation remain unexecuted because generic target queries are not source-specific and activate_response/cast_response require a pending spell. Original full Oracle constraints remain pinned.','Human trigger decline is default pass on the actual optional Extort offer, not a nonexistent activation menu. Both-color human hybrid path uses the accepted choose_payment bit vector; AI payments are uniquely funded.']
def matrix_variants(p):return ['effect_1','white_0','both_colors_0','decline_0','unaffordable_0','wrong_fee_0','foe_cast_0','countered_0','replay_0','source_removed_0','source_unfunded_0','source_wrong_color_1']+list(MATRIX_EXTRA[p['csvid']])
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[c for c in self.setup if c['ref']!=ref]
 def build(self):
  super().build();p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m=='source_removed':self.add('Disenchant' if k=='tapped_entry' else 'Murder','removal',q,'hand')
  if m=='foe_cast':self.cards['witness']['player']=q;self.cards['witness']['owner']=q;next(c for c in self.setup if c['ref']=='witness')['player']=q
  if k=='tapped_entry':
   if m in ('artifact_entry','artifact_land','other_types'):self.remove('opponent_entry')
   if m=='artifact_entry':self.add('Sol Ring','opponent_entry',q,'hand')
   if m=='artifact_land':self.add('Darksteel Citadel','artifact_land',q,'hand')
   if m=='other_types':self.add('Primal Rage','other_enchantment',q,'hand');self.add('Forest','other_land',q,'hand')
  if k=='swamp_mana':
   if m in ('nonbasic_swamp','wrong_subtype','opponent_swamp'):
    self.remove('swamp');self.add('Underground Sea' if m=='nonbasic_swamp' else 'Forest' if m=='wrong_subtype' else 'Swamp','swamp',q if m=='opponent_swamp' else p)
   if m not in ('effect','nonbasic_swamp','wrong_subtype','opponent_swamp','source_removed'):
    self.cards['swamp']['tapped']=True;next(c for c in self.setup if c['ref']=='swamp')['state']=['tapped']
  if k=='remove_counter':
   if m=='enemy_charge':self.cards['node']['player']=q;self.cards['node']['owner']=q;next(c for c in self.setup if c['ref']=='node')['player']=q
   if m=='plus1':self.remove('node');self.add('Grizzly Bears','node',p,'hand');self.add('Arbor Armament','armament',p,'hand')
   if m=='counterless':self.remove('node');self.add('Sol Ring','node',p,'hand')
  if k=='granted_instances':
   if m=='alone':self.remove('team')
   if m=='new_team':self.add('Grizzly Bears','new_team',p,'hand');self.add('Sol Ring','second_witness',p,'hand')
   if m=='intrinsic':self.remove('team');self.add('Basilica Screecher','team',p)
   if m=='two_pontiffs':self.add(self.name,'second_source',p,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def instances(self):
  p=self.owner;live=[(r,c) for r,c in self.cards.items() if c['zone']=='battlefield' and c['player']==p]
  return sum(1 for r,c in live if c['name']=='Basilica Screecher')+sum(sum(self.typ(other,'Creature') for _,other in live) if c['name']=='Pontiff of Blight' else 1 for r,c in live if c['name'] in KINDS_NAMES)
 def checks(self):
  super().checks()
  if 'node' in self.cards and self.cards['node']['zone']=='battlefield' and self.cards['node']['name']=='Surge Node':self.emit('assert_counter',ref='node',counter_kind='charge',value=self.cards['node'].get('charge',6))
 def cast_extort(self,ref='witness',*,who=None,mode=None):
  p=self.owner if who is None else who;count=self.instances() if p==self.owner else 0;mode=mode or self.mode;fee=5 if mode=='white' else 1;accepted=mode not in ('decline','unaffordable','wrong_fee','foe_cast','source_removed');budget=1 if mode=='one_fee' else count
  pool=price(self.o[self.cards[ref]['name']]);pool[4 if mode=='wrong_fee' else fee]+=budget if mode not in ('unaffordable','source_removed','foe_cast') else 0
  if mode=='both_colors':pool[5]+=budget
  self.cast(ref,pool=pool)
  cut=len(self.steps)
  if p==0 and count and accepted:self.emit('choose_trigger_source',player=p,ref='source')
  if p==0 and mode=='unaffordable' and count:self.emit('choose_trigger_source',player=p,ref='source')
  if p==0 and mode=='intrinsic':self.emit('choose_trigger_source',player=p,ref='team')
  if p==0 and mode=='two_pontiffs':self.emit('choose_trigger_source',player=p,ref='second_source')
  if p==0 and mode=='both_colors':
   for _ in range(count):self.emit('choose_payment',player=p,value=1<<4)
  self.emit('announce_spell',ref=ref)
  if self.mode=='countered' and accepted and count:
   paid=min(count,budget);self.pools[p][fee]-=paid;self.life[p]+=paid;self.life[1-p]-=paid # Actual Extort resolves during announcement, before Counterspell.
  if self.mode=='countered':self.cast('response',response=True);self.settle(response=True);self.finish('response');self.finish(ref)
  else:self.settle();self.finish(ref,'battlefield')
  if self.mode=='foe_cast' and self.p['kind']=='tapped_entry' and self.cards['source']['zone']=='battlefield':self.cards[ref]['tapped']=True
  if accepted and count and self.mode!='countered':
   paid=min(count,budget);self.pools[p][fee]-=paid;self.life[p]+=paid;self.life[1-p]-=paid
  self.checks();return cut
KINDS_NAMES={'Blind Obedience','Crypt Ghast','Thrull Parasite','Pontiff of Blight'}
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);owner=int(seat);b=MatrixBoard(name,p,mode,owner,rows,o);e=b.emit;k=p['kind'];e('turn',player=owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6)
 if mode=='life_three':e('set_life',player=owner,value=3);b.life[owner]=3
 if k=='remove_counter':
  pl=b.cards['node']['player'];e('turn',player=pl,value=0);b.active=pl;b.play('node',destination='battlefield')
  if mode=='plus1':b.play('armament',target='node');b.cards['node']['counters']=1
  elif mode!='counterless':e('assert_counter',ref='node',counter_kind='charge',value=6)
  e('turn',player=owner,value=0);b.active=owner
 denied=mode in ('source_unfunded','source_wrong_color');due=b.source_price();pool=[0]*6 if mode=='source_unfunded' else [sum(due),0,0,0,0,0] if mode=='source_wrong_color' else due
 b.cast('source',pool=pool,allowed=not denied)
 if denied:
  b.checks();e('require_card',ref='source',property='in_hand',value=1)
 else:
  e('announce_spell',ref='source');b.settle();b.finish('source','battlefield');b.checks()
  if mode=='two_pontiffs':b.play('second_source',destination='battlefield') # Actual existing optional trigger is declined with no spare colored fee.
  if mode=='source_removed':b.play('removal',target='source');b.finish('source')
  if mode=='foe_cast':
   e('turn',player=b.foe,value=0);b.active=b.foe
  cut=b.cast_extort(who=b.foe if mode=='foe_cast' else owner)
  if mode=='new_team':b.cast_extort('new_team');b.cast_extort('second_witness')
  if k=='tapped_entry' and mode in ('effect','artifact_entry','artifact_land','other_types','source_removed'):
   e('turn',player=b.foe,value=0);b.active=b.foe
   if mode=='artifact_land':e('play_land',ref='artifact_land',value=1);b.cards['artifact_land']['zone']='battlefield';b.cards['artifact_land']['tapped']=True
   elif mode=='other_types':
    b.play('other_enchantment',destination='battlefield');e('play_land',ref='other_land',value=1);b.cards['other_land']['zone']='battlefield'
   else:b.play('opponent_entry',destination='battlefield');b.cards['opponent_entry']['tapped']=mode!='source_removed'
  if k=='swamp_mana' and mode in ('effect','nonbasic_swamp','wrong_subtype','opponent_swamp','source_removed'):
   pl=b.cards['swamp']['player'];b.fund(pl,[0]*6)
   if mode=='nonbasic_swamp':e('choose_color',player=pl,value=1)
   e('activate',ref='swamp',value=1);e('assert_choices_consumed');b.cards['swamp']['tapped']=True;b.pools[pl][3 if mode=='wrong_subtype' else 1]=2 if mode in ('effect','nonbasic_swamp') else 1
  if k=='remove_counter' and mode in ('effect','fresh','enemy_charge','plus1','counterless','life_three'):
   if mode=='fresh':e('can_activate',ref='source',value=0)
   else:
    b.age();e('can_activate',ref='source',value=1);e('choose_target',player=owner,ref='node');e('activate',ref='source',value=1);e('assert_choices_consumed');b.life[owner]-=2;b.cards['source']['tapped']=True;b.stack=1;e('assert_stack',value=1);e('assert_life',player=owner,value=b.life[owner]);e('assert_card',ref='source',property='tapped',value=1)
    if mode!='counterless':e('choose_dialog',player=owner,value=0)
    b.settle()
    if mode=='plus1':b.cards['node']['counters']=0
    elif mode!='counterless':b.cards['node']['charge']=5
  b.checks()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def one_case(name,cid,d,p,v,rows,o):return pilot_case(name,cid,d,p,v,rows,o) if v==CONTROLS[cid] else matrix_case(name,cid,d,p,v,rows,o)
