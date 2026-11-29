"""Exactly/up-to-two actual target spells: paid inputs and public gameplay receipts."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='two_creature_temporary_modifiers'
PREFIX='TwoCreatureTemporaryModifiersRecipe'
PROFILE=Path(__file__).parent/'data/two_creature_temporary_modifiers_wave9_profiles.json'
MODELS={13412:(0,1,0,'First strike'),13415:(0,1,1,'Lifelink'),4056:(2,-1,-1,''),3922:(2,2,2,''),10711:(2,2,2,'Flying'),14979:(0,2,2,'Trample'),15461:(0,1,2,''),13417:(0,2,2,''),13751:(0,4,4,'')}
COMMON=('two_0','two_1','unfunded_0','wrong_color_1','countered_0','removed_0','all_removed_0','cleanup_0','replay_0','foreign_1','late_entry_0','return_recast_0')
EXTRA={13412:('first_strike_0','first_strike_1','expiry_keyword_0','opponent_targets_0','hexproof_0','zero_0','one_0','no_creatures_0'),13415:('unblocked_lifelink_0','opponent_lifelink_0','expiry_keyword_0','hexproof_0','zero_0','one_0','no_creatures_0'),4056:('zero_toughness_0','one_available_0','no_creatures_0','opponent_targets_0','hexproof_0'),3922:('one_available_0','no_creatures_0','opponent_targets_0'),10711:('flying_0','reach_1','expiry_keyword_0','shroud_0','one_available_0','no_creatures_0','foe_only_0','owned_elsewhere_0'),14979:('trample_0','trample_1','expiry_keyword_0','hexproof_0','zero_0','one_0','no_creatures_0'),15461:('zero_0','one_0','no_creatures_0','hexproof_0')}
EXTRA.update({13417:('zero_0','one_0','no_creatures_0','hexproof_0'),13751:('zero_0','one_0','no_creatures_0','hexproof_0')})
CONTROLS={13412:'first_strike_0',13415:'opponent_lifelink_0',4056:'zero_toughness_0',3922:'two_0',10711:'flying_0',14979:'trample_1',15461:'zero_0'}
CONTROLS.update({13417:'one_0',13751:'two_1'})
WITNESSES={'Grizzly Bears','Hill Giant','Scathe Zombies','Memnite','Giant Spider','Darksteel Myr','Spellbook','Island','Counterspell','Unsummon','Echoing Truth',"Ranger's Guile","Alexi's Cloak"}
STATIC={'Grizzly Bears','Hill Giant','Scathe Zombies','Memnite','Giant Spider'}
GAPS=['Human optional0/1 target choices are selected explicitly; voluntary AI target-count strategy is not an Oracle result. Only deterministic actual two-target supported actor mirrors are enrolled.','No duplicate/Oracle-illegal target is forced into the planner. Mandatory0/1 and own-controller negative admission probes are qualified against source-specific generic_spell full target_available count/filter behavior, never an unrelated preliminary callback assumption.','Windborne controller-change response identity/rebinding and extra target-redirection mechanisms remain explicit future compositions. Initial choices here are all Oracle legal; held illegal-selection drafts are not known failures.','No multiplayer, extra blockers/damage allocation, raw keyword masks, callback shortcuts, terminal defaults or planted history.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get((o or {}).get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal' or o.get('type_line') not in ('Instant','Sorcery'):raise ValueError('whole exact normal two-target source required')
 c=pin['registry']['csvid']
 if c not in MODELS or cid not in (None,c):raise ValueError('unpiloted source')
 minimum,power,toughness,grant=MODELS[c]
 return dict(schema=1,kind='targeted_pair',csvid=c,printed_cost=o['mana_cost'],instant=o['type_line']=='Instant',minimum=minimum,maximum=2,power=power,toughness=toughness,grants=[grant] if grant else [],target_controller='caster' if c==10711 else 'either',life_gain=2 if c==15461 else 0,clauses=[o['oracle_text']])
def variants(p):return list(COMMON)+list(EXTRA[p['csvid']])
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('complete exact two-target contract required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('source/witness changed: '+n)
   if o[n].get('layout')!='normal':raise ValueError('normal whole record required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def add(self,*args,**kwargs):
  super().add(*args,**kwargs);self.cards[args[1]].update(dp=0,dt=0,grant=False,protected=False)
 def stats(self,c,prop):return super().stats(c,prop)+c['dp' if prop=='power' else 'dt']
 def build(self):
  p,q,m=self.owner,self.foe,self.mode;self.chosen=[];self.effect_live=False;self.attacker='first'
  negative=m in ('foe_only','owned_elsewhere','one_available') or m=='no_creatures' and self.p['minimum']==2
  if m!='no_creatures':
   self.add('Darksteel Myr' if m=='zero_toughness' else 'Grizzly Bears','first',q if m in ('foe_only','opponent_targets','hexproof','opponent_lifelink') else p,foreign=m=='foreign')
   if m!='one_available':self.add('Grizzly Bears' if m=='all_removed' else 'Hill Giant','second',q if m in ('foe_only','owned_elsewhere') else p,foreign=m=='owned_elsewhere')
   if m=='all_removed':self.cards['first']['name']='Grizzly Bears'
   if not negative:self.add('Scathe Zombies','third',q)
  self.add('Spellbook','noncreature',p)
  for pl in (0,1):
   for i in range(3):self.add('Island','library_'+str(pl)+'_'+str(i),pl,'library')
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m in ('removed','return_recast'):self.add('Unsummon','response',p,'hand')
  if m=='all_removed':self.add('Echoing Truth','response',p,'hand')
  if m=='hexproof':self.add("Ranger's Guile",'response',q,'hand')
  if m=='shroud':self.add("Alexi's Cloak",'response',p,'hand')
  if m=='late_entry':self.add('Grizzly Bears','late',p,'hand')
  if not negative and m!='no_creatures':self.chosen=['first'] if m=='one' else [] if m=='zero' else ['first','second']
  if self.is_combat():
   n='Giant Spider' if m=='reach' else 'Memnite' if 'Trample' in self.p['grants'] and m!='expiry_keyword' else 'Hill Giant'
   if m not in ('unblocked_lifelink','opponent_lifelink') and not(m=='expiry_keyword' and 'Lifelink' in self.p['grants']):self.add(n,'blocker',q)
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return price(self.o[self.name])
 def is_combat(self):return self.mode in ('first_strike','unblocked_lifelink','opponent_lifelink','flying','reach','trample','expiry_keyword')
 def age(self):
  self.advance();self.advance();self.emit('untap_step',player=self.owner);self.emit('turn',player=self.owner,value=0)
  for pl in (0,1):self.fund(pl,[0]*6)
  for c in self.cards.values():
   if c['zone']=='battlefield' and c['player']==self.owner:c['tapped']=False
 def cast_source(self,allowed=True):
  due=self.source_price();pool=list(due)
  if self.mode=='unfunded':pool=[0]*6
  if self.mode=='wrong_color':
   color=next(i for i in range(1,6) if pool[i]);pool[2 if color!=2 else 4]+=pool[color];pool[color]=0
  self.fund(self.owner,pool)
  if allowed:
   # The substantive Symbiosis wrong-event gate can stop here cleanly before dependent input.
   self.emit('require_can_cast',ref='source',value=1)
   for ref in self.chosen:self.emit('choose_target',player=self.owner,ref=ref)
   if len(self.chosen)<2 and self.mode!='no_creatures':self.emit('choose_optional_target',player=self.owner,ref='second' if self.chosen else 'first')
  self.emit('cast',ref='source',value=int(allowed));self.emit('assert_choices_consumed')
  if allowed:
   self.cards['source']['zone']='stack';self.stack=1;self.pools[self.owner]=[a-b for a,b in zip(pool,due)]
   if len(self.chosen)<2 and self.mode!='no_creatures':self.emit('assert_forced_target_choices',value=0)
  self.emit('assert_stack',value=self.stack);self.money()
 def apply(self):
  valid=[r for r in self.chosen if self.cards[r]['zone']=='battlefield' and not self.cards[r]['protected']]
  for r in valid:self.cards[r]['dp']+=self.p['power'];self.cards[r]['dt']+=self.p['toughness'];self.cards[r]['grant']=True
  if valid or not self.chosen:self.life[self.owner]+=self.p['life_gain']
  for c in self.cards.values():
   if c['zone']=='battlefield' and self.typ(c,'Creature') and self.stats(c,'toughness')<=0:c['zone']='graveyard'
  self.effect_live=True
 def cleanup(self):
  self.emit('cleanup');self.emit('refresh');self.effect_live=False
  for c in self.cards.values():c.update(dp=0,dt=0,boost=0,damage=0,grant=False)
 def combat(self):
  a=self.cards[self.attacker];self.emit('begin_attackers');self.emit('attack',ref=self.attacker,value=1);a['tapped']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  blocked='blocker' in self.cards;allowed=blocked and not('Flying' in self.p['grants'] and a['grant'] and self.mode!='reach')
  if blocked:self.emit('block',ref='blocker',other=self.attacker,value=int(allowed))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  damage=self.stats(a,'power');lifelink='Lifelink' in self.p['grants'] and a['grant'];first='First strike' in self.p['grants'] and a['grant'];trample='Trample' in self.p['grants'] and a['grant'];defender=1-a['player']
  if allowed:
   d=self.cards['blocker'];power=self.stats(d,'power');lethal=self.stats(d,'toughness')-d['damage'];hit=min(damage,lethal) if trample else damage;spill=max(0,damage-lethal) if trample else 0;d['damage']+=hit;dies=d['damage']>=self.stats(d,'toughness')
   if not(first and dies):a['damage']+=power
   if dies:d['zone']='graveyard'
   if a['damage']>=self.stats(a,'toughness'):a['zone']='graveyard'
   self.life[defender]-=spill
  else:self.life[defender]-=damage
  if lifelink:self.life[a['player']]+=damage
 def run(self):
  self.emit('turn',player=self.owner,value=0)
  for pl in (0,1):self.fund(pl,[0]*6)
  if self.is_combat():self.age()
  if self.mode=='opponent_lifelink':self.advance();self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe,value=0)
  self.receipts()
  if self.mode in ('foe_only','owned_elsewhere','one_available') or self.mode=='no_creatures' and self.p['minimum']==2:
   self.fund(self.owner,self.source_price());self.emit('require_can_cast',ref='source',value=0);self.emit('cast',ref='source',value=0);self.emit('assert_choices_consumed');self.receipts();return
  denied=self.mode in ('unfunded','wrong_color');self.cast_source(not denied)
  if denied:self.receipts();return
  cut=len(self.steps);self.emit('announce_spell',ref='source')
  if self.mode=='countered':self.cast('response',response=True);self.settle(response=True);self.finish('response');self.finish('source')
  elif self.mode in ('removed','all_removed','hexproof','shroud'):
   self.cast('response',target='first',response=True);self.settle(response=True)
   if self.mode in ('removed','all_removed'):
    targets=['first','second'] if self.mode=='all_removed' else ['first']
    for r in targets:self.cards[r].update(zone='hand',boost=0,dp=0,dt=0,counters=0,damage=0,grant=False)
   elif self.mode=='hexproof':self.cards['first']['protected']=True;self.cards['first']['boost']+=1
   else:self.cards['first']['protected']=True;self.cards['response']['attached']='first'
   self.finish('response','battlefield' if self.mode=='shroud' else 'graveyard');self.apply();self.finish('source')
  else:self.settle();self.apply();self.finish('source')
  self.receipts()
  if self.mode=='late_entry':self.play('late',destination='battlefield');self.receipts()
  if self.mode=='return_recast':
   self.play('response',target='first');c=self.cards.pop('first');c.update(zone='hand',dp=0,dt=0,boost=0,counters=0,damage=0,grant=False);self.cards['returned']=c;self.emit('bind_hand_copy',ref='returned',player=c['owner'],index=0,value=self.rows[c['name']]['csvid']);self.play('returned',destination='battlefield');self.emit('begin_attackers');self.emit('attack',ref='returned',value=0);self.receipts()
  if self.mode in ('cleanup','expiry_keyword'):self.cleanup();self.receipts()
  if self.is_combat():
   if self.mode=='expiry_keyword':self.age()
   self.combat();self.receipts()
  if self.mode=='replay':
   suffix=self.steps[cut:];self.steps=self.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct supported pair variants required')
 validate_witnesses(o,rows);out=[]
 for v in selected:
  mode,seat=v.rsplit('_',1);b=Board(name,p,mode,int(seat),rows,o);b.run();out.append(dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS)))
 return out
