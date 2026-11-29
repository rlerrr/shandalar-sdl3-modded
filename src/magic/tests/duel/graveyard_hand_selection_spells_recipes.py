"""Whole pinned graveyard-to-hand spells, exercised through paid production casts."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='graveyard_hand_selection_spells'
PREFIX='GraveyardHandSelectionSpellsRecipe'
PROFILE=Path(__file__).parent/'data/graveyard_hand_selection_spells_wave9_profiles.json'
PILOT_IDS=(7001,6047,3810,764,10371,15944,16627,17011)
FOLLOWER_KINDS={6103:'zombie_destroy',7834:'all_creatures',12009:'random_two',13182:'power_damage',14917:'toughness_debuff',15062:'spell_sweep'}
KINDS={7001:'colors',6047:'subtype',3810:'hands',764:'recall',10371:'rebirth',15944:'values',16627:'any_two',17011:'cycling'}
KINDS.update(FOLLOWER_KINDS)
CONTROLS={c:'effect_0' for c in KINDS};CONTROLS[16627]='effect_1'
EXTRA={7001:('one_0','multicolor_0','zero_0'),6047:('one_0','zero_0','kindred_0','three_0'),3810:('one_0','zero_0','empty_0'),764:('x_zero_0','x_two_0','short_hand_0'),10371:('land_0','lethal_0','player_0','target_removed_0','grave_removed_0'),15944:('subset_0','zero_0','same_mv_0'),16627:('two_0','zero_0','full_price_0'),17011:('two_0','zero_0','filter_0')}
WITNESSES={'Grizzly Bears','Runeclaw Bear','Ashcoat Bear','Hill Giant','Armored Cancrix','Forest','Island','Mountain','Plains','Swamp','Dark Ritual','Counterspell','Shock','Holy Strength','Putrefy','Nameless Inversion','Sol Ring','Barren Moor','Drifting Meadow','Unsummon','Tormod\'s Crypt'}
STATIC={'Grizzly Bears','Runeclaw Bear','Hill Giant','Armored Cancrix'}
GAPS=['Recall chosen positive X on AI seat is held: native callback autonomously sizes X; no AI-policy known or expected-zero substitution.','High mana value16+ Seasons Past selections remain unexecuted original-Oracle drafts pending a safe memory-boundary diagnostic.','Unique graveyard identities qualify selectors; indistinguishable same-ID copy targeting remains unqualified.','Generic Sorcery off-turn rejection is held because direct cast mode bypasses general timing.','Vengeful Rebirth player and creature damage are selected; the planeswalker target composition awaits a separately qualified paid planeswalker fixture.','Subtype choice is an actual Pick creature menu, actual Bear target, and actual single Bear subtype menu; no guessed subtype enum or Auto policy.','Foreign ownership is tested by separate players own graveyards; no impossible opponent-owned hand/grave seeding.']
WITNESSES|={'Scathe Zombies','River Boa','Murder','Darksteel Myr','Make a Wish','Howl from Beyond'}
STATIC|={'Scathe Zombies'}
FOLLOWER_GAPS=['Random return uses exact counts and per-CSVID hand+grave conservation for all lawful results; no guessed fixed random outcome or distribution claim.','Cruel Kindred human intent is measured at the actual cast boundary and independent physical return; absent offers require actual source qualification, never an unused-input-only known.','Cruel no-regeneration uses actual destruction-window regeneration intent and ordinary unused receipt, with a real paid Murder regeneration contrast; no preseeded shield.','Power/damage followers qualify creatures and actual player targets; planeswalker composition remains held as in pilot.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole pinned normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],normal_mana=price(o),clauses=[o['oracle_text']])
def variants(p):
 if p['csvid']==13182:return ['cancel_grave_0','cancel_grave_player_0']+['effect_0','effect_1','unfunded_0','wrong_color_1','countered_0','replay_0','recast_0']+list(FOLLOWER_EXTRA[13182])
 if p['csvid'] in FOLLOWER_KINDS:return ['effect_0','effect_1','unfunded_0','wrong_color_1','countered_0','replay_0','recast_0']+list(FOLLOWER_EXTRA[p['csvid']])
 return ['effect_0']+([] if p['kind']=='recall' else ['effect_1'])+['unfunded_0','wrong_color_1','countered_0','replay_0']+([] if p['kind']=='cycling' else ['recast_0'])+list(EXTRA[p['csvid']])
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('complete declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented pin changed: '+n)
   if o[n].get('layout')!='normal':raise ValueError('normal record required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.x=0 if m=='x_zero' else 2 if m in ('x_two','short_hand') else 1
  self.add('Grizzly Bears','type_bear',p);self.add('Armored Cancrix' if m!='lethal' else 'Grizzly Bears','victim',q)
  for pl in (p,q):
   for i,n in enumerate(('Plains','Mountain','Island')):self.add(n,f'lib_{pl}_{i}',pl,'library')
  self.chosen={p:[],q:[]};self.discards=[]
  def grave(n,r,pl=p):self.add(n,r,pl,'graveyard')
  if k=='colors':
   ns=['Dark Ritual','Counterspell','Grizzly Bears','Shock','Holy Strength']
   if m=='one':ns=['Grizzly Bears']
   if m=='multicolor':ns=['Putrefy','Shock']
   for i,n in enumerate(ns):grave(n,'g'+str(i))
   grave('Forest','negative')
   if m!='zero':self.chosen[p]=['g'+str(i) for i in range(len(ns))]
  elif k=='subtype':
   ns=['Grizzly Bears','Runeclaw Bear','Ashcoat Bear'][:3 if m=='three' else 1 if m in ('one','kindred') else 2]
   for i,n in enumerate(ns):grave(n,'g'+str(i))
   grave('Nameless Inversion','negative');grave('Forest','land_negative')
   if m!='zero':self.chosen[p]=['g'+str(i) for i in range(len(ns))]
  elif k=='hands':
   if m!='empty':
    for pl in (p,q):
     grave('Grizzly Bears',f'g{pl}',pl);grave('Hill Giant',f'h{pl}',pl)
     self.add('Forest',f'd{pl}',pl,'hand');self.add('Shock',f's{pl}',pl,'hand')
     if m!='zero':self.chosen[pl]=[f'g{pl}'] if m=='one' else [f'g{pl}',f'd{pl}',f's{pl}']
  elif k=='recall':
   grave('Grizzly Bears','g0');grave('Hill Giant','g1');self.add('Forest','discard0',p,'hand')
   if m!='short_hand':self.add('Shock','discard1',p,'hand')
   self.discards=['discard0','discard1'][:min(self.x,1 if m=='short_hand' else 2)]
   self.chosen[p]=['g0','g1'][:len(self.discards)]
  elif k=='rebirth':
   grave('Forest' if m=='land' else 'Hill Giant','g0');self.chosen[p]=['g0']
   if m=='target_removed':self.add('Unsummon','bounce',q,'hand')
   if m=='grave_removed':self.add("Tormod's Crypt",'crypt',q)
  elif k=='values':
   for i,n in enumerate(('Forest','Sol Ring','Grizzly Bears','Hill Giant','Counterspell')):grave(n,'g'+str(i))
   self.chosen[p]=[] if m=='zero' else ['g2'] if m in ('same_mv','subset') else ['g0','g1','g2','g3']
  elif k=='any_two':
   grave('Grizzly Bears','g0')
   if m=='two':grave('Forest','g1')
   self.chosen[p]=[] if m=='zero' else ['g0','g1'] if m=='two' else ['g0']
  elif k=='cycling':
   grave('Barren Moor','g0');grave('Forest','negative')
   if m=='two':grave('Drifting Meadow','g1')
   self.chosen[p]=[] if m in ('zero','filter') else ['g0','g1'] if m=='two' else ['g0']
  if m=='countered':self.add('Counterspell','response',q,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return [2*self.x,0,1,0,0,0] if self.p['kind']=='recall' else [5,0,0,1,0,0] if self.p['kind']=='any_two' else price(self.o[self.name])
 def select(self,refs,pl,maximum,total):
  for r in refs:self.emit('choose_zone_card',player=pl,value=self.rows[self.cards[r]['name']]['csvid'])
  if len(refs)<min(maximum,total):self.emit('choose_optional_zone',player=pl,value=self.rows['Forest']['csvid'])
 def prechoices(self):
  p,k=self.owner,self.p['kind']
  total=sum(c['zone']=='graveyard' and c['owner']==p for c in self.cards.values())
  if k=='colors':
   already=[]
   for color in 'BUGRW':
    eligible=[r for r,c in self.cards.items() if c['zone']=='graveyard' and c['owner']==p and color in self.o[c['name']]['colors'] and r not in already]
    wanted=next((r for r in self.chosen[p] if r in eligible),None)
    if eligible:self.select([wanted] if wanted else [],p,1,len(eligible))
    if wanted:already.append(wanted)
  elif k=='subtype':
   self.emit('choose_dialog',player=p,value=2);self.emit('choose_target',player=p,ref='type_bear');self.emit('choose_dialog',player=p,value=0);self.select(self.chosen[p],p,3,total)
  elif k=='recall':self.emit('choose_x',player=p,value=self.x)
  elif k=='rebirth':
   self.emit('choose_zone_card',player=p,value=self.rows[self.cards['g0']['name']]['csvid'])
   self.emit('choose_player',player=p,value=self.foe) if self.mode=='player' else self.emit('choose_target',player=p,ref='victim')
  elif k in ('any_two','cycling'):
   if self.mode=='filter':self.emit('observe_search_filters',value=1)
   self.select(self.chosen[p],p,2,total)
 def resolution_choices(self):
  p,k=self.owner,self.p['kind']
  if k=='hands':
   if any(c['zone']=='hand' for c in self.cards.values()):self.emit('discard_policy',value=1)
   for pl in (self.active,1-self.active):
    total=sum(c['owner']==pl and c['zone'] in ('hand','graveyard') for c in self.cards.values())
    self.select(self.chosen[pl],pl,min(3,total),total)
  elif k=='recall':
   self.emit('discard_policy',value=1);self.select(self.chosen[p],p,len(self.discards),100)
  elif k=='values':
   self.select(self.chosen[p],p,100,100)
  elif k=='any_two':self.emit('discard_policy',value=1)
 def apply_effect(self):
  p,k,m=self.owner,self.p['kind'],self.mode
  if k=='hands':
   for c in self.cards.values():
    if c['zone']=='hand':c['zone']='graveyard'
  if k=='recall':
   for r in self.discards:self.cards[r]['zone']='graveyard'
  if not(k=='rebirth' and m=='grave_removed'):
   for pl in (p,self.foe):
    for r in self.chosen[pl]:self.cards[r]['zone']='hand'
  if k=='rebirth' and m not in ('land','target_removed','grave_removed'):
   if m=='player':self.life[self.foe]-=4
   elif m=='lethal':self.cards['victim']['zone']='graveyard'
   else:self.cards['victim']['damage']=4
  if k=='values':
   source=self.cards.pop('source');self.cards['source']=source;source['zone']='library'
  else:self.finish('source','graveyard' if k in ('subtype','cycling') else 'exile')
 def recast_returned(self):
  r=next((r for r in self.chosen[self.owner] if self.typ(self.cards[r],'Creature') and self.cards[r]['zone']=='hand'),None)
  if r is None:raise ValueError('actual returned creature required')
  c=self.cards.pop(r);self.cards['returned']=c;self.emit('bind_hand_copy',ref='returned',player=c['owner'],index=0,value=self.rows[c['name']]['csvid']);self.play('returned',destination='battlefield');self.receipts()
def one_case(name,cid,d,p,v,rows,o):
 mode,who=v.rsplit('_',1);owner=int(who);b=Board(name,p,mode,owner,rows,o);e=b.emit;k=p['kind'];b.fund(0,[0]*6);b.fund(1,[0]*6)
 if mode=='effect' and owner==1:e('turn',player=owner,value=0)
 due=b.source_price();pool=list(due);denied=mode in ('unfunded','wrong_color')
 if mode=='unfunded':pool=[0]*6
 if mode=='wrong_color':
  for i in range(1,6):
   if pool[i]:pool[0]+=pool[i];pool[i]=0
 if mode=='full_price':pool[0]+=1
 b.fund(owner,pool)
 if not denied:b.prechoices()
 e('cast',ref='source',value=int(not denied));e('assert_choices_consumed')
 if not denied:
  # A fatal physical admission receipt prevents an absent cast from generating invalid dependent actions.
  e('require_card',ref='source',property='in_hand',value=0);b.cards['source']['zone']='stack';b.stack=1;b.pools[owner]=[a-z for a,z in zip(pool,due)];e('assert_stack',value=1);b.money();cut=len(b.steps)
  e('announce_spell',ref='source')
  if mode=='countered':b.cast('response',response=True);b.settle(response=True);b.finish('source');b.finish('response')
  else:
   if mode=='target_removed':b.cast('bounce',target='victim',response=True);b.cards['victim']['zone']='hand';b.finish('bounce');b.resolution_choices();b.settle(response=True)
   elif mode=='grave_removed':
    e('choose_player',player=b.foe,value=owner);e('activate_response',ref='crypt',value=1);b.cards['crypt']['zone']='graveyard';b.stack=2;e('assert_choices_consumed');e('assert_stack',value=2)
    for c in b.cards.values():
     if c['owner']==owner and c['zone']=='graveyard':c['zone']='exile'
    b.settle(response=True)
   else:b.resolution_choices();b.settle()
   b.apply_effect()
   if mode=='filter':
    for n,legal in (('Barren Moor',1),('Forest',0)):e('assert_offered_legal_card',index=rows[n]['csvid'],value=legal)
  b.receipts()
  if mode=='recast':b.recast_returned()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 else:b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct supported variants required')
 validate_witnesses(o,rows)
 return [one_case(name,cid,d,p,v,rows,o) for v in selected]

# Additive compositions; the calibrated eight-card path above is unchanged.
FOLLOWER_EXTRA={6103:('kindred_0','zero_0','no_grave_0','no_regen_0','no_regen_1','regen_control_0','target_removed_0','grave_removed_0'),7834:('four_0','zero_0','opponent_only_0'),12009:('one_0','empty_0','exact_two_1','duplicates_0'),13182:('lethal_0','player_0','target_removed_0','grave_removed_0'),14917:('lethal_0','expiry_0','target_removed_0','grave_removed_0'),15062:('low_0','sorcery_0','x_grave_0','grave_removed_0','expiry_0')}
pilot_case=one_case
class FollowerBoard(Board):
 def build(self):
  p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode
  self.add('Grizzly Bears','type_bear',p)
  victim='River Boa' if k=='zombie_destroy' and m in ('no_regen','regen_control') else 'Grizzly Bears' if m=='lethal' and k=='power_damage' else 'Armored Cancrix'
  self.add(victim,'victim',q)
  for pl in (p,q):
   for i,n in enumerate(('Plains','Mountain','Island')):self.add(n,f'lib_{pl}_{i}',pl,'library')
  self.chosen={p:[],q:[]};self.random_refs=[];self.discards=[];self.x=0
  def grave(n,r,pl=p):self.add(n,r,pl,'graveyard')
  if k=='zombie_destroy':
   if m!='no_grave':
    grave('Nameless Inversion' if m=='kindred' else 'Scathe Zombies','g0');self.chosen[p]=[] if m=='zero' else ['g0']
   grave('Forest','negative')
   if m=='regen_control':self.add('Murder','control',p,'hand')
  elif k=='all_creatures':
   for pl in (p,q):
    if m!='zero' and not(m=='opponent_only' and pl==p):
     for i,n in enumerate(('Grizzly Bears','Hill Giant','Runeclaw Bear','Ashcoat Bear')[:4 if m=='four' else 2]):
      ref=f'g{pl}_{i}';grave(n,ref,pl);self.chosen[pl].append(ref)
    grave('Nameless Inversion',f'kindred_negative{pl}',pl);grave('Forest',f'land_negative{pl}',pl)
  elif k=='random_two':
   names=[] if m=='empty' else ['Grizzly Bears'] if m in ('one','recast') else ['Grizzly Bears','Forest'] if m=='exact_two' else ['Grizzly Bears']*3 if m=='duplicates' else ['Grizzly Bears','Forest','Shock']
   for i,n in enumerate(names):grave(n,'g'+str(i));self.random_refs.append('g'+str(i))
   self.chosen[p]=self.random_refs[:2];grave('Hill Giant','foe_negative',q)
  elif k in ('power_damage','toughness_debuff'):
   grave('Armored Cancrix' if m=='lethal' else 'Hill Giant','g0');grave('Nameless Inversion','negative');self.chosen[p]=['g0']
  elif k=='spell_sweep':
   n={'low':'Shock','sorcery':'Make a Wish','x_grave':'Howl from Beyond'}.get(m,'Putrefy');grave(n,'g0');grave('Grizzly Bears','negative');self.chosen[p]=['g0'];self.add('Grizzly Bears','other_enemy',q);self.add('Darksteel Myr','indestructible_enemy',q)
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m=='target_removed':self.add('Unsummon','bounce',q,'hand')
  if m=='grave_removed':self.add("Tormod's Crypt",'crypt',q)
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def prechoices(self):
  p,k,m=self.owner,self.p['kind'],self.mode
  if k=='zombie_destroy':
   self.emit('choose_target',player=p,ref='victim')
   if 'g0' in self.cards:self.select(self.chosen[p],p,1,1)
  elif k=='power_damage':
   self.emit('choose_player',player=p,value=self.foe) if m=='player' else self.emit('choose_target',player=p,ref='victim')
   self.emit('choose_zone_card',player=p,value=self.rows[self.cards['g0']['name']]['csvid'])
  elif k=='toughness_debuff':
   self.emit('choose_zone_card',player=p,value=self.rows[self.cards['g0']['name']]['csvid']);self.emit('choose_target',player=p,ref='victim')
  elif k=='spell_sweep':self.emit('choose_zone_card',player=p,value=self.rows[self.cards['g0']['name']]['csvid'])
 def resolution_choices(self):pass
 def apply_effect(self):
  p,k,m=self.owner,self.p['kind'],self.mode
  returned=m!='grave_removed'
  if returned:
   for pl in (p,self.foe):
    for r in self.chosen[pl]:self.cards[r]['zone']='hand'
  if k=='zombie_destroy' and m!='target_removed':self.cards['victim']['zone']='graveyard'
  if k=='power_damage' and returned and m!='target_removed':
   amount=self.cards['g0']['power']
   if m=='player':self.life[self.foe]-=amount
   elif amount>=self.stats(self.cards['victim'],'toughness'):self.cards['victim']['zone']='graveyard'
   else:self.cards['victim']['damage']=amount
  if k=='toughness_debuff' and returned and m!='target_removed':
   amount=self.cards['g0']['toughness'];c=self.cards['victim'];c['boost']=-amount
   if self.stats(c,'toughness')<=0:c['zone']='graveyard';c['boost']=0
  if k=='spell_sweep' and returned:
   amount=int(self.o[self.cards['g0']['name']]['cmc'])
   for c in self.cards.values():
    if c['zone']=='battlefield' and c['player']==self.foe and self.typ(c,'Creature'):
     if amount>=self.stats(c,'toughness') and c['name']!='Darksteel Myr':c['zone']='graveyard'
     else:c['damage']=amount
  self.finish('source','exile' if k=='spell_sweep' and returned else 'graveyard')
 def receipts(self):
  start=len(self.steps);super().receipts()
  if self.p['kind']=='random_two':
   from collections import Counter
   totals=Counter(self.rows[self.cards[r]['name']]['csvid'] for r in self.random_refs)
   self.steps[start:]=[s for s in self.steps[start:] if not(s['op']=='assert_zone_multiplicity' and s['player']==self.owner and s['zone'] in ('hand','graveyard') and s['index'] in totals)]
   for cid,n in sorted(totals.items()):self.emit('assert_hand_graveyard_total',player=self.owner,index=cid,value=n)
 def recast_returned(self):
  if self.p['kind']=='spell_sweep':
   c=self.cards.pop('g0');self.cards['returned']=c;self.emit('bind_hand_copy',ref='returned',player=self.owner,index=0,value=self.rows[c['name']]['csvid']);self.play('returned',target='victim');self.cards['victim']['zone']='graveyard';self.receipts()
  else:
   if self.p['kind']=='random_two':self.random_refs=[]  # one-card endpoint is exact; the returned physical card now enters the battlefield
   super().recast_returned()
 def regeneration_control(self):
  if self.mode!='regen_control':return
  self.cast('control',target='victim');self.emit('announce_spell',ref='control');self.fund(self.foe,[0,0,0,1,0,0]);self.emit('choose_regeneration',ref='victim');self.settle();self.finish('control');self.cards['victim']['tapped']=True;self.pools[self.foe]=[0]*6;self.emit('assert_unused_choices',value=0);self.receipts()
def follower_case(name,cid,d,p,v,rows,o):
 mode,who=v.rsplit('_',1);owner=int(who);b=FollowerBoard(name,p,mode,owner,rows,o);e=b.emit;k=p['kind'];e('turn',player=owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.regeneration_control()
 due=b.source_price();pool=list(due);denied=mode in ('unfunded','wrong_color')
 if mode=='unfunded':pool=[0]*6
 if mode=='wrong_color':
  for i in range(1,6):
   if pool[i]:pool[0]+=pool[i];pool[i]=0
 b.fund(owner,pool)
 if not denied:b.prechoices()
 e('cast',ref='source',value=int(not denied))
 if mode=='kindred':e('assert_unused_choices',value=0)
 else:e('assert_choices_consumed')
 if not denied:
  e('require_card',ref='source',property='in_hand',value=0);b.cards['source']['zone']='stack';b.stack=1;b.pools[owner]=[a-z for a,z in zip(pool,due)];e('assert_stack',value=1);b.money();cut=len(b.steps);e('announce_spell',ref='source')
  if mode=='countered':b.cast('response',response=True);b.settle(response=True);b.finish('source');b.finish('response')
  else:
   if mode in ('no_regen','regen_control'):b.fund(b.foe,[0,0,0,1,0,0]);e('choose_regeneration',ref='victim')
   if mode=='target_removed':b.cast('bounce',target='victim',response=True);b.cards['victim']['zone']='hand';b.finish('bounce');b.settle(response=True)
   elif mode=='grave_removed':
    e('choose_player',player=b.foe,value=owner);e('activate_response',ref='crypt',value=1);b.cards['crypt']['zone']='graveyard';b.stack=2;e('assert_choices_consumed');e('assert_stack',value=2)
    for c in b.cards.values():
     if c['owner']==owner and c['zone']=='graveyard':c['zone']='exile'
    b.settle(response=True)
   else:b.settle()
   if mode in ('no_regen','regen_control'):e('assert_unused_choices',value=1)
   b.apply_effect()
  b.receipts()
  if mode=='recast':b.recast_returned()
  if mode=='expiry':
   e('cleanup')
   for c in b.cards.values():
    if c['zone']=='battlefield':c['boost']=0;c['damage']=0
   b.receipts()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 else:b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+FOLLOWER_GAPS))
def one_case(name,cid,d,p,v,rows,o):
 if cid==13182 and v.startswith('cancel_grave_'):return morgue_cancel_case(name,cid,d,p,v,rows,o)
 return follower_case(name,cid,d,p,v,rows,o) if cid in FOLLOWER_KINDS else pilot_case(name,cid,d,p,v,rows,o)

def morgue_cancel_case(name,cid,d,p,v,rows,o):
 owner=int(v[-1]);b=FollowerBoard(name,p,'cancel_grave',owner,rows,o);e=b.emit;e('turn',player=owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.fund(owner,b.source_price())
 e('choose_player',player=owner,value=b.foe) if v=='cancel_grave_player_0' else e('choose_target',player=owner,ref='victim');e('choose_optional_zone',player=owner,value=rows['Hill Giant']['csvid']);e('cast',ref='source',value=0);e('assert_choices_consumed');b.receipts();e('require_card',ref='source',property='in_hand',value=1)
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+FOLLOWER_GAPS+['Required grave-target cancellation diagnostic only: expect cast canceled and mana refunded; no announcement, return, damage or resolution suffix executes. Original nine whole-Oracle target/effect drafts remain held, never normalized.']))
