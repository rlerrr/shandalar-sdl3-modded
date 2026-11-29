"""Six actual paid single-target public-count controls; Oracle defines counts."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='public_count_damage_spells';PREFIX='PublicCountDamageSpellsRecipe'
PROFILE=Path(__file__).parent/'data/public_count_damage_spells_wave9_profiles.json'
KINDS={5567:'both_named',16104:'own_named',7494:'own_Arcane',11674:'own_grave_artifact',16573:'own_artifact',7643:'target_hand',3183:'both_named',1164:'target_hand'}
CONTROLS={5567:'effect_0',16104:'effect_1',7494:'effect_0',11674:'effect_1',16573:'effect_0',7643:'effect_1',3183:'effect_0',1164:'effect_0'}
WITNESSES={'Forest','Plains','Mountain','Island','Armored Cancrix','Fortress Crab','Grizzly Bears','Memnite','Sol Ring','Reach Through Mists','Lightning Bolt'}
STATIC={'Armored Cancrix','Fortress Crab','Grizzly Bears','Memnite'}
GAPS=['Sparse actual positive controls only. Real count responses/prevention/fizzle/negative target and replay intentions remain unexecuted until root calibrates these6. No source-only or unused-choice knowns.','Any-target primaries initially use a creature; selected player controls use Gaze and player-or-planeswalker Salvo. Actual entered planeswalker, other target classes and both-seat full mirrors await calibration.','Arcane sources have no printed splice ability. Initial hand contains no splice-enabled cards, so source wrapper has no optional splice menu; no AI choice is invented. Arbitrary other-card splice/Flame Burst-Pardic Firecat compositions remain outside these controls.','No raw can_cast, typed-property sentinel, pending damage-object response or terminal result is substituted for actual paid cast/resolve/independent physical outcomes.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('exact complete normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source identity mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],mana=price(o),target_scope='player' if c in (7643,1164) else 'player_or_walker' if c==11674 else 'creature' if c in (16104,16573) else 'any',clauses=[o['oracle_text']])
def variants(p):return [CONTROLS[p['csvid']]]+matrix_variants(p)
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('complete exact declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented source/witness changed: '+n)
   if o[n].get('layout')!='normal':raise ValueError('normal exact source/witness required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind'];self.player_target=k in ('own_grave_artifact','target_hand')
  if not self.player_target:self.add('Fortress Crab' if k=='own_artifact' else 'Armored Cancrix','victim',q)
  if k in ('both_named','own_named'):
   self.add(self.name,'own_match',p,'graveyard');self.add(self.name,'foe_match1',q,'graveyard')
   if k=='own_named':self.add(self.name,'foe_match2',q,'graveyard')
   self.add('Forest','wrong_grave',p,'graveyard')
  elif k=='own_Arcane':
   for i in range(2):self.add('Reach Through Mists','own_Arcane'+str(i),p,'graveyard')
   self.add('Reach Through Mists','foe_Arcane',q,'graveyard');self.add('Lightning Bolt','non_Arcane',p,'graveyard')
  elif k=='own_grave_artifact':
   self.add('Memnite','artifact_creature',p,'graveyard');self.add('Sol Ring','artifact',p,'graveyard');self.add('Sol Ring','foe_artifact',q,'graveyard');self.add('Forest','wrong_grave',p,'graveyard')
  elif k=='own_artifact':
   self.add('Memnite','artifact_creature',p);self.add('Sol Ring','artifact',p,tapped=True);self.add('Sol Ring','foe_artifact',q,tapped=True);self.add('Sol Ring','grave_artifact',p,'graveyard');self.add('Grizzly Bears','nonartifact',p)
  elif k=='target_hand':
   for i in range(2):self.add('Forest','foe_hand'+str(i),q,'hand')
  for pl in (0,1):
   for i,n in enumerate(('Plains','Mountain','Island')):self.add(n,'library'+str(pl)+'_'+str(i),pl,'library')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return list(self.p['mana'])
 def computed(self):
  p,k=self.owner,self.p['kind'];cards=list(self.cards.values())
  if k=='both_named':return 2+sum(c['zone']=='graveyard' and c['name']==self.name for c in cards)
  if k=='own_named':return 2+sum(c['zone']=='graveyard' and c['owner']==p and c['name']==self.name for c in cards)
  if k=='own_Arcane':return sum(c['zone']=='graveyard' and c['owner']==p and 'Arcane' in self.o[c['name']]['type_line'].split() for c in cards)
  if k=='own_grave_artifact':return sum(c['zone']=='graveyard' and c['owner']==p and self.typ(c,'Artifact') for c in cards)
  if k=='own_artifact':return 3+sum(c['zone']=='battlefield' and c['player']==p and self.typ(c,'Artifact') for c in cards)
  return sum(c['zone']=='hand' and c['owner']==self.foe for c in cards)
 def receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money()
  counts=Counter((self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone']!='stack');self.seen|=set(counts)
  for pl in (0,1):
   self.emit('assert_life',player=pl,value=self.life[pl])
   for z in ('hand','battlefield','graveyard','exile','library'):self.emit('assert_zone',player=pl,zone=z,value=sum(n for(who,zone,_),n in counts.items() if who==pl and zone==z))
   for i,c in enumerate(c for c in self.cards.values() if c['owner']==pl and c['zone']=='library'):self.emit('assert_zone_card',player=pl,zone='library',index=i,value=self.rows[c['name']]['csvid'])
  for pl,z,cid in sorted(self.seen):self.emit('assert_zone_multiplicity',player=pl,zone=z,index=cid,value=counts[pl,z,cid])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   if self.typ(c,'Creature'):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.stats(c,prop))
    self.emit('assert_card',ref=ref,property='damage',value=c['damage']);self.emit('assert_card',ref=ref,property='plus1_counters',value=0)
def one_case(name,cid,d,p,v,rows,o):
 if v!=CONTROLS[cid]:raise ValueError('calibrate actual positive control first')
 seat=int(v.rsplit('_',1)[1]);b=Board(name,p,'effect',seat,rows,o);e=b.emit;e('turn',player=seat,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.receipts()
 if b.player_target:e('choose_player',player=seat,value=b.foe)
 b.cast('source',target=None if b.player_target else 'victim');e('require_card',ref='source',property='in_hand',value=0);e('announce_spell',ref='source');amount=b.computed();b.settle();b.finish('source')
 if b.player_target:b.life[b.foe]-=amount
 else:
  victim=b.cards['victim'];victim['damage']=amount
  if amount>=b.stats(victim,'toughness'):victim.update(zone='graveyard',damage=0,counters=0,boost=0,tapped=False)
 b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct declared controls required')
 validate_witnesses(o,rows);return [one_case(name,cid,d,p,v,rows,o) for v in selected]

# Calibrated controls are literal; additions model only real independent actions.
pilot_case=one_case
WITNESSES|={'Counterspell','Boomerang',"Ranger's Guile",'Safe Passage',"Tormod's Crypt",'Disenchant','Ancestral Recall','Jace Beleren','Runeclaw Bear'}
STATIC|={'Runeclaw Bear'}
COMMON=('unfunded_0','wrong_color_1','countered_0','replay_0','zero_0','count_down_0','prevention_0','own_target_0')
EXTRA={5567:('opponent_only_0','repeat_0'),16104:('opponent_only_0','repeat_0'),7494:('opponent_only_0','count_up_0'),11674:('artifact_creature_only_0','count_up_0','walker_0'),16573:('artifact_creature_only_0','noncreature_only_0','borrowed_artifact_0'),7643:('count_up_0',),3183:('opponent_only_0','repeat_0'),1164:('count_up_0',)}
MATRIX_GAPS=['The original six calibrated controls retain their exact metadata and BODY/FULL. Matrix actions are additive, with real own main for Salvo and real response stack for Instant actions.','No printed splice ability exists on Ire/Gaze. Arcane wrapper executes normally; no eligible splice hand cards or fabricated source dialog. Other-card splice and Flame Burst/Pardic Firecat compositions remain explicitly unselected.','No forced illegal creature/player/walker targeting or raw can_cast-policy query as a rules failure. Exact player-shroud late-fizzle and pending damage-object windows remain held; real Safe Passage before parent resolution proves prevention.','Terminal player damage/empty-library loss and multiplayer are not selected. No raw type/history/counter callback setters or AI-preference/unused-choice knowns.']
def matrix_variants(p):
 out=['effect_'+str(1-int(CONTROLS[p['csvid']][-1]))]+list(COMMON)+list(EXTRA[p['csvid']])
 if p['target_scope'] in ('any','creature'):out+=['target_removed_0','target_hexproof_0','lethal_0']
 if p['target_scope']=='any':out+=['player_0','walker_0']
 return out
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[c for c in self.setup if c['ref']!=ref]
 def replace(self,ref,name):
  c=self.cards[ref];c.update(name=name,power=int(self.o[name].get('power','0')),toughness=int(self.o[name].get('toughness','0')));next(x for x in self.setup if x['ref']==ref)['name']=name
 def build(self):
  super().build();p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.target_player=q;self.walker=m=='walker';self.loyalty=3
  if m=='player':self.remove('victim');self.player_target=True
  if self.walker:
   self.remove('victim');self.player_target=False;self.add('Jace Beleren','victim',q,'hand')
   if k=='both_named':self.remove('own_match');self.remove('foe_match1') # Base2 keeps actual loyalty3 alive.
  if m=='own_target':
   if self.player_target:
    self.target_player=p
    if k=='target_hand':
     for i in range(2):self.add('Forest','own_hand'+str(i),p,'hand')
   else:
    self.cards['victim'].update(player=p,owner=p);next(x for x in self.setup if x['ref']=='victim')['player']=p
  if m=='lethal':self.replace('victim','Runeclaw Bear')
  if m=='zero':
   refs={'both_named':('own_match','foe_match1'),'own_named':('own_match','foe_match1','foe_match2'),'own_Arcane':('own_Arcane0','own_Arcane1'),'own_grave_artifact':('artifact_creature','artifact'),'own_artifact':('artifact_creature','artifact'),'target_hand':('foe_hand0','foe_hand1')}[k]
   for ref in refs:self.remove(ref)
  if m=='opponent_only':
   for ref in (('own_match',) if k in ('both_named','own_named') else ('own_Arcane0','own_Arcane1')):self.remove(ref)
  if m=='artifact_creature_only':self.remove('artifact')
  if m=='noncreature_only':self.remove('artifact_creature')
  if m=='borrowed_artifact':
   self.cards['artifact_creature']['owner']=q;next(c for c in self.setup if c['ref']=='artifact_creature')['state']=['opponent_owned']
  if m=='repeat':self.add(self.name,'source_copy',p,'hand');self.add('Armored Cancrix','second_victim',q)
  if m=='count_up' and k=='own_grave_artifact':self.add('Memnite','additional_artifact',p)
  if m in ('countered','target_removed','target_hexproof','prevention','count_down','count_up'):
   name='Counterspell' if m=='countered' else 'Boomerang' if m=='target_removed' else "Ranger's Guile" if m=='target_hexproof' else 'Safe Passage' if m=='prevention' else ('Disenchant' if k=='own_artifact' else 'Lightning Bolt' if k=='target_hand' else "Tormod's Crypt") if m=='count_down' else {'own_Arcane':'Reach Through Mists','own_grave_artifact':'Disenchant','target_hand':'Ancestral Recall'}[k]
   actor=p if m=='count_up' else q;self.add(name,'response',actor,'battlefield' if name=="Tormod's Crypt" else 'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def computed(self):
  if self.p['kind']=='target_hand':return sum(c['zone']=='hand' and c['owner']==self.target_player for c in self.cards.values())
  return super().computed()
 def receipts(self):
  super().receipts()
  if self.walker and self.cards['victim']['zone']=='battlefield':self.emit('assert_counter',ref='victim',counter_kind='loyalty',value=self.loyalty)
 def prepare(self):
  if self.walker:
   self.active=self.foe;self.emit('turn',player=self.foe,value=0);self.play('victim',destination='battlefield');self.emit('assert_counter',ref='victim',counter_kind='loyalty',value=3)
   for p in (0,1):self.fund(p,[0]*6)
   self.active=self.owner;self.emit('advance_scheduled_turn',value=self.owner);self.emit('untap_step',player=self.owner);self.emit('turn',player=self.owner,value=0)
   for c in self.cards.values():
    if c['zone']=='battlefield' and c['player']==self.owner:c['tapped']=False
 def cast_source(self,ref='source',target='victim',allowed=True):
  p=self.owner;due=self.source_price();pool=[0]*6 if self.mode=='unfunded' else [sum(due),0,0,0,0,0] if self.mode=='wrong_color' else due;self.fund(p,pool)
  if allowed:self.emit('choose_player',player=p,value=self.target_player) if self.player_target else self.emit('choose_target',player=p,ref=target)
  self.emit('cast',ref=ref,value=int(allowed));self.emit('assert_choices_consumed');self.emit('require_card',ref=ref,property='in_hand',value=int(not allowed))
  if allowed:self.cards[ref]['zone']='stack';self.stack=1;self.pools[p]=[0]*6
  self.emit('assert_stack',value=self.stack);self.money()
 def drawn(self,p,n):
  cards=[c for c in self.cards.values() if c['owner']==p and c['zone']=='library'];assert len(cards)>=n
  for c in cards[:n]:c['zone']='hand'
 def apply_damage(self,amount,target='victim',prevented=False):
  dealt=0 if prevented else amount
  if self.player_target:self.life[self.target_player]-=dealt
  elif self.walker:
   self.loyalty-=dealt
   if self.loyalty<=0:self.cards[target]['zone']='graveyard'
  else:
   c=self.cards[target];c['damage']+=dealt
   if c['damage']>=self.stats(c,'toughness'):c.update(zone='graveyard',damage=0,counters=0,boost=0,tapped=False)
 def resolution(self):
  m,k,p,q=self.mode,self.p['kind'],self.owner,self.foe;self.emit('announce_spell',ref='source');fizzled=m in ('countered','target_removed','target_hexproof')
  if m=='count_down' and k not in ('own_artifact','target_hand'):
   who=q if k=='both_named' else p;self.emit('choose_player',player=q,value=who);self.emit('activate_response',ref='response',value=1);self.emit('assert_choices_consumed');self.cards['response']['zone']='graveyard';self.stack=2;self.emit('assert_stack',value=2)
   for c in self.cards.values():
    if c['owner']==who and c['zone']=='graveyard':c['zone']='exile'
   self.settle(response=True)
  elif m in ('countered','target_removed','target_hexproof','prevention','count_down','count_up'):
   target='victim' if m in ('target_removed','target_hexproof') else 'artifact_creature' if m=='count_down' and k=='own_artifact' else 'additional_artifact' if m=='count_up' and k=='own_grave_artifact' else None
   if k=='target_hand' and m in ('count_up','count_down'):self.emit('choose_player',player=p if m=='count_up' else q,value=q if m=='count_up' else p)
   self.cast('response',target=target,response=True);self.settle(response=True);self.finish('response')
   if m=='target_removed':self.cards['victim'].update(zone='hand',damage=0,boost=0,tapped=False)
   if m=='target_hexproof':self.cards['victim']['boost']+=1
   if m=='count_down':
    if k=='own_artifact':self.cards[target].update(zone='graveyard',damage=0,boost=0,tapped=False)
    if k=='target_hand':self.life[p]-=3
   if m=='count_up':
    if k=='own_Arcane':self.drawn(p,1)
    if k=='own_grave_artifact':self.cards[target].update(zone='graveyard',damage=0,boost=0,tapped=False)
    if k=='target_hand':self.drawn(q,3)
  else:self.settle()
  amount=self.computed()
  if not fizzled:self.apply_damage(amount,prevented=m=='prevention')
  self.finish('source');self.receipts()
 def repeat(self):
  self.emit('bind_hand_copy',ref='source_copy',player=self.owner,index=0,value=self.rows[self.name]['csvid']);self.cast_source('source_copy','second_victim');self.emit('announce_spell',ref='source_copy');amount=self.computed();self.settle();self.apply_damage(amount,'second_victim');self.finish('source_copy');self.receipts()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);b=MatrixBoard(name,p,mode,int(seat),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts();denied=mode in ('unfunded','wrong_color');b.cast_source(allowed=not denied)
 if denied:b.receipts()
 else:
  cut=len(b.steps);b.resolution()
  if mode=='repeat':b.repeat()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def one_case(name,cid,d,p,v,rows,o):return pilot_case(name,cid,d,p,v,rows,o) if v==CONTROLS[cid] else matrix_case(name,cid,d,p,v,rows,o)
