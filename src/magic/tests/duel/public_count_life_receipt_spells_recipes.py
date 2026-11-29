"""Six complete paid public-count life controls; real events and exact receipts."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='public_count_life_receipt_spells';PREFIX='PublicCountLifeReceiptSpellsRecipe'
PROFILE=Path(__file__).parent/'data/public_count_life_receipt_spells_wave9_profiles.json'
KINDS={2945:'own_grave_creature',2173:'global_green_plus1',11715:'global_type_sum',13029:'own_target_PT',5600:'target_two_gains',12363:'own_maximum_loss_gain'}
CONTROLS={2945:'effect_0',2173:'effect_1',11715:'effect_0',13029:'effect_1',5600:'two_gains_0',12363:'effect_1'}
WITNESSES={'Forest','Island','Plains','Mountain','Grizzly Bears','Runeclaw Bear','Hill Giant','Craw Wurm','Armored Cancrix','Memnite','Sol Ring','Primal Rage',"Archangel of Thune"}
STATIC={'Grizzly Bears','Runeclaw Bear','Hill Giant','Craw Wurm','Armored Cancrix','Memnite'}
GAPS=['Sparse actual positive controls only. Six distinct fixed-cost/target/count branches precede matrix calibration; no source-inferred knowns, AI strategy or unused-choice baseline.','Life Burst control targets the caster with a genuinely paid, entered Archangel. Correct separate4 and4N gains have two mandatory trigger events for N>0, independently observed by real +1/+1 counters. No counter setters or unentered observer.','Essence Harvest explicitly loses life and gains life, never deals damage. This first positive controls exact separate player totals; actual Safe Passage response distinction remains a later unexecuted intention.','Counter/response/zero/type/color/ownership/target-fizzle/replay intentions await root calibration. Generic offturn-Sorcery negatives and unsupported damage-object windows stay held; actual legal main casts remain selected.','No unsupported subtype/color guess or preliminary can_cast query is substituted for actual paid actions. Multicolor-green, borrowed own-target and zero/negative-power contrasts are deferred to calibrated matrix.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole exact normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source identity mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],mana=price(o),target_scope='own_creature' if c==13029 else 'player' if c in (5600,12363) else 'none',clauses=[o['oracle_text']])
def variants(p):return [CONTROLS[p['csvid']]]+matrix_variants(p)
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('whole exact declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented source/witness changed: '+n)
   if o[n].get('layout')!=('token' if n=='Soldier' else 'normal'):raise ValueError('exact supported source/witness layout required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind']
  if k=='own_grave_creature':
   self.add('Grizzly Bears','own_creature',p,'graveyard');self.add('Memnite','artifact_creature',p,'graveyard');self.add('Sol Ring','noncreature',p,'graveyard');self.add('Hill Giant','foe_creature',q,'graveyard')
  elif k=='global_green_plus1':
   self.add('Grizzly Bears','own_green',p);self.add('Runeclaw Bear','foe_green',q);self.add('Primal Rage','green_noncreature',p);self.add('Memnite','nongreen_creature',p);self.add('Forest','land',q,tapped=True)
  elif k=='global_type_sum':self.add('Memnite','both_types',p);self.add('Grizzly Bears','foe_creature',q);self.add('Sol Ring','foe_artifact',q,tapped=True);self.add('Forest','land',p,tapped=True)
  elif k=='own_target_PT':self.add('Armored Cancrix','victim',p);self.add('Hill Giant','foe_creature',q)
  elif k=='target_two_gains':
   self.add(self.name,'own_match',p,'graveyard');self.add(self.name,'foe_match',q,'graveyard');self.add('Forest','wrong_grave',p,'graveyard');self.add("Archangel of Thune",'observer',p,'hand')
  elif k=='own_maximum_loss_gain':self.add('Armored Cancrix','own_tough',p);self.add('Grizzly Bears','own_bear',p);self.add('Craw Wurm','foe_larger',q)
  for pl in (0,1):
   for i,n in enumerate(('Plains','Mountain','Island')):self.add(n,'library'+str(pl)+'_'+str(i),pl,'library')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return list(self.p['mana'])
 def computed(self):
  p,k=self.owner,self.p['kind'];cards=list(self.cards.values());live=[c for c in cards if c['zone']=='battlefield']
  if k=='own_grave_creature':return sum(c['owner']==p and c['zone']=='graveyard' and self.typ(c,'Creature') for c in cards)
  if k=='global_green_plus1':return 1+sum(self.typ(c,'Creature') and 'G' in self.o[c['name']]['colors'] for c in live)
  if k=='global_type_sum':return sum(int(self.typ(c,'Creature'))+int(self.typ(c,'Artifact')) for c in live)
  if k=='own_target_PT':return sum(self.stats(self.cards['victim'],prop) for prop in ('power','toughness'))
  if k=='target_two_gains':return sum(c['zone']=='graveyard' and c['name']==self.name for c in cards)
  return max([0]+[self.stats(c,'power') for c in live if c['player']==p and self.typ(c,'Creature')])
 def prepare(self):
  if self.p['kind']=='target_two_gains':
   self.play('observer',destination='battlefield');self.emit('assert_card',ref='observer',property='plus1_counters',value=0)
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
    self.emit('assert_card',ref=ref,property='damage',value=c['damage']);self.emit('assert_card',ref=ref,property='plus1_counters',value=c['counters'])
def one_case(name,cid,d,p,v,rows,o):
 if v!=CONTROLS[cid]:raise ValueError('first calibrate positive controls')
 seat=int(v.rsplit('_',1)[1]);b=Board(name,p,'effect',seat,rows,o);e=b.emit;e('turn',player=seat,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.receipts();b.prepare();b.receipts()
 target='victim' if p['target_scope']=='own_creature' else None
 if p['target_scope']=='player':e('choose_player',player=seat,value=seat if cid==5600 else b.foe)
 b.cast('source',target=target);e('require_card',ref='source',property='in_hand',value=0);e('announce_spell',ref='source');amount=b.computed();b.settle();b.finish('source')
 if cid==5600:
  b.life[seat]+=4;b.life[seat]+=4*amount;b.cards['observer']['counters']+=1+int(amount>0)
 else:
  b.life[seat]+=amount
  if cid==12363:b.life[b.foe]-=amount
 b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct declared controls required')
 validate_witnesses(o,rows);return [one_case(name,cid,d,p,v,rows,o) for v in selected]

# The six played controls remain literal; all added scenes use real paid actions.
pilot_case=one_case
WITNESSES|={'Counterspell','Boomerang','Murder','Giant Growth',"Ranger's Guile",'Safe Passage',"Tormod's Crypt",'Raise the Alarm','Soldier','Ashcoat Bear','Ornithopter','Qasali Pridemage'}
STATIC|={'Ornithopter'}
COMMON=('unfunded_0','wrong_color_1','countered_0','replay_0')
EXTRA={2945:('zero_0','opponent_only_0','artifact_creature_only_0','count_up_0','count_down_0','gain_event_0'),2173:('zero_0','opponent_only_0','multicolor_0','count_down_0','count_up_0','gain_event_0'),11715:('zero_0','artifact_only_0','creature_only_0','both_types_0','count_down_0','count_up_0','gain_event_0'),13029:('zero_power_0','borrowed_0','growth_0','target_removed_0','own_hexproof_0','foe_only_0','gain_event_0'),5600:('zero_0','own_only_0','foe_only_0','count_down_0','repeat_0','foe_target_0'),12363:('zero_0','maximum_0','growth_0','count_down_0','prevention_0','self_target_0','gain_event_0')}
MATRIX_GAPS=['Calibrated6 BODY/FULL and old profile fields remain exact. New scalar/beneficiary/owner/type/current-stat scenes are additive and actual successful Sorceries use own legal main.','Archangel normal3WW remains the real paid gain-event observer; pinned Pridemate token-name collision is not normalized to a guessed fee. A gain0 has no trigger, Life Burst positive named copies produce two gains, ordinary sources one.','Rapport zero-power0 uses an actual0/2 Ornithopter and gains2. Negative-power/zero-sum-stat, foreign-controller late transfer, player-shroud and exact pending damage-object compositions remain original unselected intentions; no illegal picker or preliminary query is forced.','Actual Safe Passage proves Essence loss is not damage. Source self-target net0 is accompanied by a genuinely entered Archangel gain-event/counter witness; net0 alone is not claimed as both events.','No terminal exits, forged history/counter/type/ability setters or AI preference/unused-choice knowns. Two real Soldier tokens come from paid Raise the Alarm, never seeded as effect results.']
def matrix_variants(p):
 control=CONTROLS[p['csvid']];mode,seat=control.rsplit('_',1)
 return [mode+'_'+str(1-int(seat))]+list(COMMON)+list(EXTRA[p['csvid']])
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[c for c in self.setup if c['ref']!=ref]
 def replace(self,ref,name):
  self.cards[ref].update(name=name,power=int(self.o[name].get('power','0')),toughness=int(self.o[name].get('toughness','0')));next(c for c in self.setup if c['ref']==ref)['name']=name
 def build(self):
  super().build();p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.target_player=p if k=='target_two_gains' else q
  if m=='zero':
   refs={'own_grave_creature':('own_creature','artifact_creature','foe_creature'),'global_green_plus1':('own_green','foe_green'),'global_type_sum':('both_types','foe_creature','foe_artifact'),'target_two_gains':('own_match','foe_match'),'own_maximum_loss_gain':('own_tough','own_bear')}[k]
   for ref in refs:self.remove(ref)
  if m=='opponent_only':
   for ref in (('own_creature','artifact_creature') if k=='own_grave_creature' else ('own_green',)):self.remove(ref)
  if m=='artifact_creature_only':self.remove('own_creature')
  if m=='multicolor':self.add('Qasali Pridemage','multicolor',p)
  if m=='artifact_only':self.remove('both_types');self.remove('foe_creature')
  if m=='creature_only':self.remove('both_types');self.remove('foe_artifact')
  if m=='both_types':self.remove('foe_creature');self.remove('foe_artifact')
  if m=='zero_power':self.replace('victim','Ornithopter')
  if m=='borrowed':
   self.cards['victim']['owner']=q;next(c for c in self.setup if c['ref']=='victim')['state']=['opponent_owned']
  if m=='foe_only' and k=='own_target_PT':self.remove('victim')
  if m=='own_only':self.remove('foe_match')
  if m=='foe_only' and k=='target_two_gains':self.remove('own_match')
  if m=='foe_target':self.target_player=q
  if m=='self_target':self.target_player=p
  if m=='repeat':self.add(self.name,'source_copy',p,'hand')
  if k=='own_maximum_loss_gain' and m in ('maximum','count_down'):self.add('Craw Wurm','own_max',p)
  if m=='gain_event' or m=='self_target':self.add('Archangel of Thune','observer',p,'hand')
  if m=='count_up' and k=='own_grave_creature':self.add('Grizzly Bears','additional_creature',p)
  if m in ('countered','growth','target_removed','own_hexproof','prevention','count_up','count_down'):
   name='Counterspell' if m=='countered' else 'Giant Growth' if m=='growth' else 'Boomerang' if m=='target_removed' else "Ranger's Guile" if m=='own_hexproof' else 'Safe Passage' if m=='prevention' else {'own_grave_creature':'Murder','global_green_plus1':'Ashcoat Bear','global_type_sum':'Raise the Alarm'}[k] if m=='count_up' else {'own_grave_creature':"Tormod's Crypt",'global_green_plus1':'Boomerang','global_type_sum':'Murder','target_two_gains':"Tormod's Crypt",'own_maximum_loss_gain':'Murder'}[k]
   actor=p if m in ('growth','own_hexproof','count_up') else q;self.add(name,'response',actor,'battlefield' if name=="Tormod's Crypt" else 'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def prepare(self):
  if 'observer' in self.cards:
   self.play('observer',destination='battlefield');self.emit('assert_card',ref='observer',property='plus1_counters',value=0)
 def computed(self):
  if self.p['kind']=='own_target_PT':return max(0,super().computed())
  return super().computed()
 def cast_source(self,ref='source',allowed=True):
  p=self.owner;due=self.source_price();pool=[0]*6 if self.mode=='unfunded' else [sum(due),0,0,0,0,0] if self.mode=='wrong_color' else due;self.fund(p,pool)
  if allowed:
   if self.p['target_scope']=='player':self.emit('choose_player',player=p,value=self.target_player)
   if self.p['target_scope']=='own_creature':self.emit('choose_target',player=p,ref='victim')
  self.emit('cast',ref=ref,value=int(allowed));self.emit('assert_choices_consumed');self.emit('require_card',ref=ref,property='in_hand',value=int(not allowed))
  if allowed:self.cards[ref]['zone']='stack';self.stack=1;self.pools[p]=[0]*6
  self.emit('assert_stack',value=self.stack);self.money()
 def gains(self,beneficiary,amount,events=1):
  self.life[beneficiary]+=amount
  if amount>0 and 'observer' in self.cards and self.cards['observer']['zone']=='battlefield' and self.cards['observer']['player']==beneficiary:
   for c in self.cards.values():
    if c['zone']=='battlefield' and c['player']==beneficiary and self.typ(c,'Creature'):c['counters']+=events
 def apply(self,amount):
  if self.p['kind']=='target_two_gains':self.gains(self.target_player,4+4*amount,1+int(amount>0))
  else:
   if self.p['kind']=='own_maximum_loss_gain':self.life[self.target_player]-=amount
   self.gains(self.owner,amount)
 def resolution(self,ref='source'):
  m,k,p,q=self.mode,self.p['kind'],self.owner,self.foe;self.emit('announce_spell',ref=ref);fizzled=m in ('countered','target_removed')
  if m=='count_down' and k in ('own_grave_creature','target_two_gains'):
   self.emit('choose_player',player=q,value=p);self.emit('activate_response',ref='response',value=1);self.emit('assert_choices_consumed');self.cards['response']['zone']='graveyard';self.stack=2;self.emit('assert_stack',value=2)
   for c in self.cards.values():
    if c['owner']==p and c['zone']=='graveyard':c['zone']='exile'
   self.settle(response=True)
  elif m in ('countered','growth','target_removed','own_hexproof','prevention','count_up','count_down'):
   target='victim' if m in ('target_removed','own_hexproof') or m=='growth' and k=='own_target_PT' else 'own_bear' if m=='growth' else 'additional_creature' if m=='count_up' and k=='own_grave_creature' else 'own_green' if m=='count_down' and k=='global_green_plus1' else 'both_types' if m=='count_down' and k=='global_type_sum' else 'own_max' if m=='count_down' and k=='own_maximum_loss_gain' else None
   self.cast('response',target=target,response=True);self.settle(response=True)
   self.finish('response','battlefield' if m=='count_up' and k=='global_green_plus1' else 'graveyard')
   if m in ('growth','own_hexproof'):self.cards[target]['boost']+=3 if m=='growth' else 1
   if m=='target_removed' or m=='count_down' and k=='global_green_plus1':self.cards[target].update(zone='hand',damage=0,boost=0,counters=0,tapped=False)
   if m=='count_up' and k=='own_grave_creature' or m=='count_down' and k in ('global_type_sum','own_maximum_loss_gain'):self.cards[target].update(zone='graveyard',damage=0,boost=0,counters=0,tapped=False)
   if m=='count_up' and k=='global_type_sum':self.add_soldiers(p)
  else:self.settle()
  amount=self.computed()
  if not fizzled:self.apply(amount)
  self.finish(ref);self.receipts()
 def repeat(self):
  self.emit('bind_hand_copy',ref='source_copy',player=self.owner,index=0,value=self.rows[self.name]['csvid']);self.cast_source('source_copy');self.emit('announce_spell',ref='source_copy');amount=self.computed();self.settle();self.apply(amount);self.finish('source_copy');self.receipts()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);b=MatrixBoard(name,p,mode,int(seat),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.receipts();b.prepare();b.receipts();denied=mode in ('unfunded','wrong_color') or mode=='foe_only' and p['kind']=='own_target_PT';b.cast_source(allowed=not denied)
 if denied:b.receipts()
 else:
  cut=len(b.steps);b.resolution()
  if mode=='repeat':b.repeat()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def one_case(name,cid,d,p,v,rows,o):return pilot_case(name,cid,d,p,v,rows,o) if v==CONTROLS[cid] else matrix_case(name,cid,d,p,v,rows,o)
