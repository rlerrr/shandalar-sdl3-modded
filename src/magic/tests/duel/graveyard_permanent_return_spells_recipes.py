"""Sparse whole-Oracle paid reanimation controls; only real choices and fresh bindings."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
from recipes import COLORS
FAMILY='graveyard_permanent_return_spells';PREFIX='GraveyardPermanentReturnSpellsRecipe'
PROFILE=Path(__file__).parent/'data/graveyard_permanent_return_spells_wave9_profiles.json'
KINDS={3949:'sacrifice_two',12983:'mv_mass',9849:'minus_mass',15809:'zombie_two',15373:'ally_budget',13645:'tempt',18483:'legend_mass',3762:'both_one'}
CONTROLS={cid:'effect_0' for cid in KINDS};CONTROLS[13645]='decline_1'
DUE={3949:[2,1,0,0,0,0],12983:[2,3,0,0,0,0],9849:[3,3,0,0,0,0],15809:[4,2,0,0,0,0],15373:[3,1,0,0,0,1],13645:[4,1,0,0,0,0],18483:[5,1,0,0,0,1],3762:[1,1,0,0,0,0]}
WITNESSES={'Scathe Zombies','Grizzly Bears','Hill Giant','Wind Drake','Armored Cancrix','Runeclaw Bear','Forest','Island','Mountain','Plains','Nameless Inversion','Isamaru, Hound of Konda','Jedit Ojanen','Pendelhaven','Mox Opal','Jace Beleren',"Urza's Ruinous Blast",'Avian Changeling','Changeling Sentinel','Mothdust Changeling'}
STATIC={'Scathe Zombies','Grizzly Bears','Hill Giant','Wind Drake','Armored Cancrix','Runeclaw Bear','Avian Changeling'}
GAPS=['Actual offered choice contracts require root calibration before broad reuse; correct Oracle expectations remain fixed.','AI-selected X and optional offer policy are not Oracle outcomes. Initial X is human0; Tempt decline is actual human0 opponent of a paid actor1 Sorcery.','March any-number above native10 and indistinguishable-copy selectors remain explicit unexecuted intentions, never normalized to10 or inferred knowns.','Seeded grave refs are zone indices. Only physical zone receipts precede fresh battlefield binding; counters and characteristics are inspected only after a successful real binding.','All source casts are actual legal main casts. Generic direct-mode offturn-Sorcery denial is not a qualified observer.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole exact normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],control_payment=DUE[c],control_X=2 if c==12983 else None,clauses=[o['oracle_text']])
def variants(p):return [CONTROLS[p['csvid']]]+matrix_variants(p)
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('complete pinned declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented pin changed: '+n)
   if o[n].get('layout')!='normal':raise ValueError('normal whole witness required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind'];self.returned=[]
  self.add('Isamaru, Hound of Konda' if k=='legend_mass' else 'Scathe Zombies','resident',p);self.add('Hill Giant','enemy',q)
  if k=='sacrifice_two':self.add('Grizzly Bears','fodder',p)
  for pl in (p,q):
   for i,n in enumerate(('Plains','Mountain','Island')):self.add(n,f'lib{pl}_{i}',pl,'library')
  def grave(n,r,pl=p):self.add(n,r,pl,'graveyard')
  if k=='sacrifice_two':
   grave('Wind Drake','first');grave('Armored Cancrix','second');self.returned=['first','second']
  elif k=='mv_mass':
   grave('Grizzly Bears','first');grave('Runeclaw Bear','second');grave('Hill Giant','wrong_mv');self.returned=['first','second']
  elif k=='minus_mass':
   grave('Wind Drake','first');grave('Armored Cancrix','second');grave('Grizzly Bears','foe_return',q);self.returned=['first','second','foe_return']
  elif k=='zombie_two':
   grave('Grizzly Bears','first');grave('Wind Drake','second');self.returned=['first','second']
  elif k=='ally_budget':
   grave('Avian Changeling','first');grave('Changeling Sentinel','second');grave('Mothdust Changeling','third');grave('Wind Drake','nonally');self.returned=['first','second','third']
  elif k=='tempt':
   grave('Wind Drake','first');grave('Armored Cancrix','bonus');grave('Runeclaw Bear','opponent_offer',q);self.returned=['first']
  elif k=='legend_mass':
   for n,r in (('Jedit Ojanen','first'),('Pendelhaven','land'),('Mox Opal','artifact'),('Jace Beleren','walker')):grave(n,r);self.returned.append(r)
   grave('Wind Drake','nonlegend');grave("Urza's Ruinous Blast",'nonpermanent')
  elif k=='both_one':
   grave('Wind Drake','first');grave('Runeclaw Bear','foe_return',q);self.returned=['first','foe_return']
  grave('Nameless Inversion','kindred_negative');grave('Forest','land_negative')
  if k not in ('tempt','minus_mass','both_one'):grave('Grizzly Bears','foe_negative',q)
  for c in self.cards.values():c['minus']=0
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return list(DUE[self.p['csvid']])
 def prechoices(self):
  p,k=self.owner,self.p['kind']
  if k in ('sacrifice_two','zombie_two','ally_budget'):
   for r in self.returned:self.emit('choose_zone_card',player=p,value=self.rows[self.cards[r]['name']]['csvid'])
   if k=='ally_budget':self.emit('choose_optional_zone',player=p,value=self.rows['Forest']['csvid'])
  if k=='mv_mass':self.emit('choose_x',player=p,value=2)
 def resolution_choices(self):
  p,q,k=self.owner,self.foe,self.p['kind']
  if k=='sacrifice_two':self.emit('choose_target',player=p,ref='fodder')
  if k=='tempt':
   self.emit('choose_zone_card',player=p,value=self.rows['Wind Drake']['csvid']);self.emit('choose_optional_zone',player=q,value=self.rows['Runeclaw Bear']['csvid']);self.emit('choose_optional_zone',player=p,value=self.rows['Armored Cancrix']['csvid'])
  if k=='both_one':
   for pl in (self.active,1-self.active):self.emit('choose_zone_card',player=pl,value=self.rows['Wind Drake' if pl==p else 'Runeclaw Bear']['csvid'])
 def apply(self):
  k=self.p['kind']
  if k=='sacrifice_two':self.cards['fodder']['zone']='graveyard'
  for r in self.returned:
   c=self.cards[r];c['zone']='battlefield';c['player']=c['owner'];c['tapped']=k=='sacrifice_two';c['minus']=int(k=='minus_mass');c['counters']=0;c['boost']=0;c['damage']=0
  if k=='zombie_two':
   source=self.cards.pop('source');source['zone']='library';self.cards['source']=source
  else:self.finish('source')
 def zone_receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money()
  counts=Counter((self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone'] not in ('stack','gone'));self.seen|=set(counts)
  for pl in (0,1):
   self.emit('assert_life',player=pl,value=self.life[pl])
   for z in ('battlefield','hand','graveyard','exile','library'):self.emit('assert_zone',player=pl,zone=z,value=sum(n for (who,zone,_),n in counts.items() if who==pl and zone==z))
   for i,c in enumerate(c for c in self.cards.values() if c['owner']==pl and c['zone']=='library'):self.emit('assert_zone_card',player=pl,zone='library',index=i,value=self.rows[c['name']]['csvid'])
  for pl,z,cid in sorted(self.seen):self.emit('assert_zone_multiplicity',player=pl,zone=z,index=cid,value=counts[pl,z,cid])
 def bind_and_characteristics(self):
  for ref in self.returned:
   c=self.cards[ref]
   if c['zone']=='battlefield':self.emit('bind_permanent',ref=ref,player=c['player'],value=self.rows[c['name']]['csvid'])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   if self.typ(c,'Creature'):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.stats(c,prop)-c['minus'])
    self.emit('assert_card',ref=ref,property='plus1_counters',value=c['counters']);self.emit('assert_card',ref=ref,property='minus1_counters',value=c['minus']);self.emit('assert_card',ref=ref,property='damage',value=0)
    if ref in self.returned:self.emit('assert_card',ref=ref,property='sick',value=int(getattr(self,'fresh',True)))
   if ref=='walker':self.emit('assert_counter',ref=ref,counter_kind='loyalty',value=int(self.o[c['name']]['loyalty']))
   if ref in self.returned and self.p['kind']=='zombie_two':
    mask=sum(1<<COLORS[col] for col in self.o[c['name']]['colors']) | (1<<COLORS['B']);self.emit('assert_card',ref=ref,property='color',value=mask);self.emit('assert_matching_permanents',player=c['player'],index=self.rows[c['name']]['csvid'],property='subtype_Zombie',value=1);self.emit('assert_matching_permanents',player=c['player'],index=self.rows[c['name']]['csvid'],property='subtype_Bear' if c['name']=='Grizzly Bears' else 'subtype_Human' if c['name'] in ('Champion of the Parish','Elite Vanguard') else 'subtype_Drake',value=1)
   if ref in self.returned and self.p['kind']=='ally_budget':self.emit('assert_matching_permanents',player=c['player'],index=self.rows[c['name']]['csvid'],property='subtype_Ally',value=1)
def one_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);owner=int(seat);b=Board(name,p,mode,owner,rows,o);e=b.emit;e('turn',player=owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.fund(owner,b.source_price());b.prechoices();e('cast',ref='source',value=1);e('assert_choices_consumed');e('require_card',ref='source',property='in_hand',value=0);b.cards['source']['zone']='stack';b.stack=1;b.pools[owner]=[0]*6;e('assert_stack',value=1);b.money()
 if p['kind']=='sacrifice_two':e('assert_zone_multiplicity',player=owner,zone='battlefield',index=rows['Grizzly Bears']['csvid'],value=1)
 e('announce_spell',ref='source');b.resolution_choices();b.settle();b.apply()
 if p['kind']=='tempt':e('assert_forced_zone_choices',value=0)
 b.zone_receipts();b.bind_and_characteristics()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct supported controls required')
 validate_witnesses(o,rows)
 return [one_case(name,cid,d,p,v,rows,o) for v in selected]

# Full pilot compositions. Frozen controls continue through their original factory.
WITNESSES|={'Counterspell',"Tormod's Crypt",'Memnite','Soul Warden','Savannah Lions','Champion of the Parish','Elite Vanguard','Arbor Armament','Giant Growth','Shock','Murder','Day of Destiny','Sol Ring'}
STATIC|={'Memnite','Savannah Lions','Elite Vanguard'}
EXTRA={3949:('no_fodder_0','grave_removed_0'),12983:('x_zero_0','x_three_0','white_0'),9849:('white_0','sba_0'),15809:('zero_0','one_0','grave_removed_0','simultaneous_0'),15373:('zero_0','one_0','grave_removed_0','filter_0'),13645:('accept_1','empty_opponent_0','empty_opponent_1','source_empty_0','no_bonus_0'),18483:('no_permission_0','opponent_legend_0','borrowed_legend_0','planeswalker_permission_0','enchantment_0','opponent_grave_0'),3762:('empty_opponent_0','two_creatures_0','mandatory_decline_0')}
MATRIX_GAPS=['Countered and all-grave-target-illegal scenes keep correct no-resolution instructions; Ever source bottom occurs only if it resolves.','Postreturn actual aging uses advance_scheduled_turn+untap_step+main handoff; no synthetic age/history flags. Printed cost receipts precede explicit zero-pool preparation for real turn boundaries, never prepayment of a missing charge.','Only human0 opponent decline is enrolled for Tempt; actual opponent acceptance and empty-grave boundaries do not allege an AI choice policy.','Unfunded/wrong-color Immortal draft remains held: a wrongly entered X callback could request an input absent on correct admission rejection; no optional-X intent API is assumed. Exact positive X0/2/3 and both-color payments are selected.']
def matrix_variants(p):
 cid=p['csvid'];v=[]
 if cid!=13645:v.append('effect_1')
 else:v.append('effect_0')
 if cid!=12983:v+=['unfunded_0','wrong_color_1']
 v+=['countered_0','replay_0','lifecycle_0','reset_0']
 return v+list(EXTRA[cid])
pilot_case=one_case
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[s for s in self.setup if s['ref']!=ref]
 def replace(self,ref,name,zone=None,*,foreign=False):
  c=self.cards[ref];c['name']=name;c['power']=int(self.o[name].get('power','0'));c['toughness']=int(self.o[name].get('toughness','0'))
  if zone:c['zone']=zone
  if foreign:c['owner']=1-c['player']
  for s in self.setup:
   if s['ref']==ref:
    s['name']=name
    if zone:s['zone']=zone
    if foreign:s['state']=['opponent_owned']
 def build(self):
  super().build();p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.x=0 if m=='x_zero' else 3 if m=='x_three' else 2;self.fresh=True
  def grave(n,r,pl=p):self.add(n,r,pl,'graveyard');self.cards[r]['minus']=0
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m=='grave_removed':self.add("Tormod's Crypt",'crypt',q)
  if k=='sacrifice_two' and m=='no_fodder':self.remove('resident');self.remove('fodder');self.returned=[]
  if k=='sacrifice_two' and m=='effect' and p==1:self.remove('resident')
  if k=='mv_mass' and m in ('x_zero','x_three'):
   grave('Memnite' if m=='x_zero' else 'Wind Drake','x_target');self.returned=['x_target']
  if k=='minus_mass' and m=='sba':
   self.replace('resident','Soul Warden');grave('Savannah Lions','sba');self.returned.append('sba')
  if k=='zombie_two':
   if m=='zero':self.returned=[]
   if m=='one':self.returned=['first']
   if m=='simultaneous':self.replace('first','Champion of the Parish');self.replace('second','Elite Vanguard')
  if k=='ally_budget' and m in ('zero','filter'):self.returned=[]
  if k=='ally_budget' and m=='one':self.returned=['first']
  if k=='tempt':
   self.returned=['first','opponent_offer','bonus']
   if m=='empty_opponent':self.remove('opponent_offer');self.returned=['first']
   if m=='source_empty':self.remove('first');self.remove('bonus');self.returned=['opponent_offer']
   if m=='no_bonus':self.remove('bonus');self.returned=['first','opponent_offer']
  if k=='legend_mass':
   if m in ('no_permission','opponent_legend','planeswalker_permission'):self.replace('resident','Scathe Zombies')
   if m=='opponent_legend':self.replace('enemy','Isamaru, Hound of Konda')
   if m=='borrowed_legend':self.replace('resident','Isamaru, Hound of Konda',foreign=True)
   if m=='planeswalker_permission':
    self.remove('walker');self.returned.remove('walker');self.add('Jace Beleren','permission_walker',p,'hand')
   if m=='enchantment':grave('Day of Destiny','enchantment');grave('Sol Ring','artifact_negative');self.returned.append('enchantment')
   if m=='opponent_grave':grave('Jedit Ojanen','opponent_legend_grave',q)
  if k=='both_one':
   if m=='empty_opponent':self.remove('foe_return');self.returned=['first']
   if m=='two_creatures':grave('Armored Cancrix','unchosen');grave('Grizzly Bears','foe_unchosen',q)
  if m=='reset':
   self.replace('first',self.cards['first']['name'],'hand')
   for n,r in (('Arbor Armament','counter_spell'),('Giant Growth','pump_spell'),('Shock','damage_spell'),('Murder','death_spell')):self.add(n,r,p,'hand')
  for c in self.cards.values():c.setdefault('minus',0)
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):
  due=list(DUE[self.p['csvid']])
  if self.p['kind']=='mv_mass':due[0]=self.x
  if self.mode=='white':due[5]=due[1];due[1]=0
  return due
 def stats(self,c,prop):
  value=super().stats(c,prop)
  if 'Legendary' in self.o[c['name']]['type_line'] and self.typ(c,'Creature') and any(x['zone']=='battlefield' and x['name']=='Day of Destiny' and x['player']==c['player'] for x in self.cards.values()):value+=2
  return value
 def prechoices(self):
  k,p=self.p['kind'],self.owner
  if k=='mv_mass':self.emit('choose_x',player=p,value=self.x);return
  if self.mode=='filter':self.emit('observe_search_filters',value=1)
  if k=='both_one' or k=='tempt':return
  if k in ('sacrifice_two','zombie_two','ally_budget'):
   for r in (['first','second'] if k=='sacrifice_two' and self.mode=='no_fodder' else self.returned):self.emit('choose_zone_card',player=p,value=self.rows[self.cards[r]['name']]['csvid'])
   maximum=2 if k in ('sacrifice_two','zombie_two') else 10
   if k=='ally_budget' or k=='zombie_two' and len(self.returned)<maximum:self.emit('choose_optional_zone',player=p,value=self.rows['Forest']['csvid'])
 def resolution_choices(self):
  p,q,k=self.owner,self.foe,self.p['kind']
  if k=='sacrifice_two' and self.mode!='no_fodder' and p==0:self.emit('choose_target',player=p,ref='fodder')
  if k=='tempt':
   if 'first' in self.cards:self.emit('choose_zone_card',player=p,value=self.rows['Wind Drake']['csvid'])
   if 'opponent_offer' in self.cards:self.emit('choose_zone_card',player=q,value=self.rows['Runeclaw Bear']['csvid'])
   if 'bonus' in self.cards:self.emit('choose_optional_zone',player=p,value=self.rows['Armored Cancrix']['csvid'])
  if k=='both_one':
   for pl in (self.active,1-self.active):
    ref='first' if pl==p else 'foe_return'
    if ref not in self.cards:continue
    self.emit('choose_optional_zone' if self.mode=='mandatory_decline' and pl==0 else 'choose_zone_card',player=pl,value=self.rows[self.cards[ref]['name']]['csvid'])
 def prepare(self):
  if 'permission_walker' in self.cards:
   self.play('permission_walker',destination='battlefield');self.emit('assert_counter',ref='permission_walker',counter_kind='loyalty',value=3)
  if self.mode=='reset':
   self.play('first',destination='battlefield');self.play('counter_spell',target='first');self.cards['first']['counters']=1;self.play('pump_spell',target='first');self.cards['first']['boost']=3;self.play('damage_spell',target='first');self.cards['first']['damage']=2
   for prop in ('power','toughness'):self.emit('assert_card',ref='first',property=prop,value=self.stats(self.cards['first'],prop))
   self.emit('assert_card',ref='first',property='plus1_counters',value=1);self.emit('assert_card',ref='first',property='damage',value=2);self.play('death_spell',target='first');self.cards['first'].update(zone='graveyard',counters=0,boost=0,damage=0,tapped=False)
 def apply(self):
  k,m=self.p['kind'],self.mode
  if m=='grave_removed':self.finish('source');return
  if k=='sacrifice_two' and m=='no_fodder':self.finish('source');return
  super().apply()
  if k=='minus_mass' and m=='sba':self.cards['sba']['zone']='graveyard';self.life[self.owner]+=4
  if k=='zombie_two' and m=='simultaneous':self.cards['first']['counters']=1
 def age_and_combat(self):
  # Printed cost observations are already recorded. Clear test pools before real turn gates.
  for pl in (0,1):self.fund(pl,[0]*6)
  for _ in range(2):
   self.active=1-self.active;self.emit('advance_scheduled_turn',value=self.active);self.emit('untap_step',player=self.active);self.emit('turn',player=self.active,value=0)
   for c in self.cards.values():
    if c['zone']=='battlefield' and c['player']==self.active:c['tapped']=False;c['damage']=0
  self.fresh=False;self.zone_receipts();self.bind_and_characteristics();self.emit('begin_attackers');self.emit('attack',ref='first',value=1);self.cards['first']['tapped']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=self.stats(self.cards['first'],'power')-self.cards['first']['minus'];self.zone_receipts();self.bind_and_characteristics()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);owner=int(seat);b=MatrixBoard(name,p,mode,owner,rows,o);e=b.emit;e('turn',player=owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6)
 if mode=='sba' and p['kind']=='minus_mass':b.life[owner]+=1;e('assert_life',player=owner,value=21) # Real seeded enemy entry follows the seeded Soul Warden.
 b.prepare();due=b.source_price();pool=list(due);denied=mode in ('unfunded','wrong_color','no_permission','opponent_legend')
 if mode=='unfunded':pool=[0]*6
 if mode=='wrong_color':
  for i in range(1,6):
   if pool[i]:pool[0]+=pool[i];pool[i]=0
 b.fund(owner,pool)
 if not denied:b.prechoices()
 e('cast',ref='source',value=int(not denied));e('assert_choices_consumed')
 if denied:b.zone_receipts();b.bind_and_characteristics();e('require_card',ref='source',property='in_hand',value=1)
 else:
  e('require_card',ref='source',property='in_hand',value=0);b.cards['source']['zone']='stack';b.stack=1;b.pools[owner]=[0]*6;e('assert_stack',value=1);b.money()
  if mode=='filter':
   for n,legal in (('Avian Changeling',1),('Wind Drake',0),('Nameless Inversion',0),('Forest',0)):e('assert_offered_legal_card',index=rows[n]['csvid'],value=legal)
  if p['kind']=='sacrifice_two' and mode!='no_fodder':e('assert_zone_multiplicity',player=owner,zone='battlefield',index=rows['Grizzly Bears']['csvid'],value=1)
  cut=len(b.steps);e('announce_spell',ref='source')
  if mode=='countered':b.cast('response',response=True);b.settle(response=True);b.finish('response');b.finish('source')
  elif mode=='grave_removed':
   e('choose_player',player=b.foe,value=owner);e('activate_response',ref='crypt',value=1);b.cards['crypt']['zone']='graveyard';b.stack=2;e('assert_choices_consumed');e('assert_stack',value=2)
   for c in b.cards.values():
    if c['owner']==owner and c['zone']=='graveyard':c['zone']='exile'
   b.settle(response=True);b.apply()
  else:b.resolution_choices();b.settle();b.apply()
  if p['kind']=='tempt':e('assert_forced_zone_choices',value=int(mode not in ('countered','empty_opponent','source_empty','no_bonus')))
  if p['kind']=='both_one' and mode=='mandatory_decline':e('assert_forced_zone_choices',value=1)
  b.zone_receipts();b.bind_and_characteristics()
  if mode=='lifecycle':b.age_and_combat()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def one_case(name,cid,d,p,v,rows,o):return pilot_case(name,cid,d,p,v,rows,o) if v==CONTROLS[cid] else matrix_case(name,cid,d,p,v,rows,o)
