"""Paid typed destruction controls; rewards are real source-driven resources."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='targeted_destruction_resource_spells';PREFIX='TargetedDestructionResourceSpellsRecipe'
PROFILE=Path(__file__).parent/'data/targeted_destruction_resource_spells_wave9_profiles.json'
KINDS={4935:'mutation_artifact',7948:'green_spent',12841:'populate',7575:'life_MV',7725:'hand_threshold_draw',5002:'basic_search',12844:'Goblin',4939:'mutation_enchantment',8613:'Forest_search'}
CONTROLS={4935:'effect_0',7948:'green_0',12841:'populate_0',7575:'effect_0',7725:'threshold_0',5002:'search_0',12844:'effect_0',4939:'effect_0',8613:'search_0'}
WITNESSES={'Bonesplitter','Sol Ring','Primal Rage','Forest','Mountain','Plains','Island','Grizzly Bears','Raise the Alarm','Soldier','Saproling','Goblin'}
STATIC={'Grizzly Bears'}
# Producer Oracle defines characteristics. Generic Goblin's named token Oracle
# print is2/1 Haste, while actual registered default18746 and Survey are1/1 red.
TOKEN_RULES={'Saproling':(1,1,8,'Saproling'),'Goblin':(1,1,16,'Goblin'),'Soldier':(1,1,32,'Soldier')}
GAPS=['Sparse8 actual controls for7 pilots; Seed Spark has both human0 and AI1 special-green payment paths. No full matrix or followers before root calibration.','Producer Oracle and actual registered identity, not ambiguous generic token-name text, define1/1 Saproling/Goblin/Soldier descriptors. Rewards come only from actual resolved source or paid Raise the Alarm. No setup effect-result tokens.','Native Seed special-color menu is human-only Pay2GW row1; actor1 helper automatically selects that payable option, so no human dialog hint is queued for AI. Hybrid Sundering uniquely fundedGG has one actual payable hybrid option and no option dialog.','Sundering uses a real existing Soldier bound before the actual populate chooser. Human chooses that creature token at resolution; arbitrary new-mid-resolution/AI-preference token selection remains held.','Printed cannot-regenerate, conditional wrong-hand, target-left, no-token, indestructible, ordinary payment/color and owner/replay contrasts await calibrated matrix. No source-only, protocol, unused-choice or unsupported-observer knowns.','Forest search uses actual same-owner library selector and tapped entry plus shuffle/multiset. Shuffled order is not asserted unchanged. Exact typed Forest follower is held. Generic offturn-Sorcery and terminal draw exits are held.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole exact normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source identity mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],normal_mana=[0,0,0,2,0,0] if c==12841 else price(o),target_types=['Land'] if c in (5002,12844,8613) else ['Artifact'] if c==4935 else ['Enchantment'] if c==4939 else ['Artifact','Enchantment'],no_regeneration=c==4935,clauses=[o['oracle_text']])
def variants(p):return list(CALIBRATED_VARIANTS[p['csvid']])+matrix_variants(p)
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
   if o[n].get('layout')!=('token' if n in TOKEN_RULES else 'normal'):raise ValueError('exact source/witness layout required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind'];victim='Bonesplitter' if k=='mutation_artifact' else 'Primal Rage' if k in ('mutation_enchantment','populate','life_MV') else 'Mountain' if k in ('basic_search','Forest_search','Goblin') else 'Sol Ring'
  self.add(victim,'victim',q,tapped=victim in ('Mountain','Sol Ring'))
  if k=='populate':self.add('Raise the Alarm','producer',p,'hand')
  if k=='hand_threshold_draw':self.add('Forest','hand_count',p,'hand')
  for pl in (0,1):
   for i,n in enumerate((('Tropical Island','Mountain','Sol Ring') if k=='Forest_search' else ('Forest','Grizzly Bears','Sol Ring')) if k in ('basic_search','Forest_search') and pl==p else ('Plains','Mountain','Island')):self.add(n,'find_land' if k in ('basic_search','Forest_search') and pl==p and i==0 else 'library'+str(pl)+'_'+str(i),pl,'library')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return [2,0,0,1,0,1] if self.p['kind']=='green_spent' else list(self.p['normal_mana'])
 def prepare(self):
  if self.p['kind']=='populate':self.play('producer');self.real_tokens('Soldier',2)
 def real_tokens(self,name,number):
  p=self.owner;power,toughness,color,sub=TOKEN_RULES[name];existing=sum(c['zone']=='battlefield' and c['player']==p and c['name']==name for c in self.cards.values())
  self.emit('assert_zone_multiplicity',player=p,zone='battlefield',index=self.rows[name]['csvid'],value=existing+number)
  for i in range(existing,existing+number):
   ref='token_'+name+'_'+str(i);self.cards[ref]=dict(name=name,player=p,owner=p,zone='battlefield',tapped=False,damage=0,counters=0,boost=0,attached=None,token=True,power=power,toughness=toughness,printed_types=['Creature'],color_mask=color,subtype=sub);self.emit('bind_permanent_copy',ref=ref,player=p,index=i,value=self.rows[name]['csvid'])
 def cast_source(self):
  p=self.owner;due=self.source_price();self.fund(p,due)
  if self.p['kind']=='green_spent' and p==0:self.emit('choose_dialog',player=p,value=1)
  self.emit('choose_target',player=p,ref='victim');self.emit('cast',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=0);self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6;self.emit('assert_stack',value=1);self.money()
 def receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money();counts=Counter((self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone']!='stack');self.seen|=set(counts)
  for pl in (0,1):
   self.emit('assert_life',player=pl,value=self.life[pl]);self.emit('assert_shuffle_count',player=pl,value=self.shuffled[pl])
   for z in ('hand','battlefield','graveyard','exile','library'):self.emit('assert_zone',player=pl,zone=z,value=sum(n for(who,zone,_),n in counts.items() if who==pl and zone==z))
   if pl not in self.unordered:
    for i,c in enumerate(c for c in self.cards.values() if c['owner']==pl and c['zone']=='library'):self.emit('assert_zone_card',player=pl,zone='library',index=i,value=self.rows[c['name']]['csvid'])
  for pl,z,cid in sorted(self.seen):self.emit('assert_zone_multiplicity',player=pl,zone=z,index=cid,value=counts[pl,z,cid])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   if self.typ(c,'Creature'):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.stats(c,prop))
    self.emit('assert_card',ref=ref,property='damage',value=c['damage']);self.emit('assert_card',ref=ref,property='plus1_counters',value=c['counters'])
   if c['token']:
    self.emit('assert_card',ref=ref,property='color',value=c['color_mask'])
    for prop,value in (('token',1),('artifact',int(self.typ(c,'Artifact'))),('subtype_'+c['subtype'],1)):self.emit('assert_matching_permanents',player=c['player'],index=self.rows[c['name']]['csvid'],property=prop,value=value)
 def resolve_source(self):
  p,k=self.owner,self.p['kind'];self.emit('announce_spell',ref='source')
  if k=='populate':self.emit('choose_target',player=p,ref='token_Soldier_0')
  if k in ('basic_search','Forest_search'):self.emit('observe_search_filters',value=1);self.emit('choose_zone_card',player=p,value=self.rows[self.cards['find_land']['name']]['csvid'])
  amount=int(self.o[self.cards['victim']['name']]['cmc']);self.settle();self.cards['victim'].update(zone='graveyard',tapped=False,damage=0,counters=0,boost=0)
  if k in ('mutation_artifact','mutation_enchantment'):self.real_tokens('Saproling',amount)
  elif k=='green_spent':self.real_tokens('Saproling',2)
  elif k=='populate':self.real_tokens('Soldier',1)
  elif k=='life_MV':self.life[p]+=amount
  elif k=='hand_threshold_draw':
   first=next(c for c in self.cards.values() if c['owner']==p and c['zone']=='library');first['zone']='hand'
  elif k in ('basic_search','Forest_search'):
   self.cards['find_land'].update(zone='battlefield',tapped=True);self.shuffled[p]+=1;self.unordered.add(p);self.emit('bind_permanent_copy',ref='find_land',player=p,index=0,value=self.rows[self.cards['find_land']['name']]['csvid']);self.emit('assert_offered_legal_card',index=self.rows[self.cards['find_land']['name']]['csvid'],value=1)
  elif k=='Goblin':self.real_tokens('Goblin',1)
  self.finish('source');self.receipts()
def one_case(name,cid,d,p,v,rows,o):
 if v not in variants(p):raise ValueError('calibrate positive controls first')
 b=Board(name,p,'control',int(v.rsplit('_',1)[1]),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.receipts();b.prepare();b.receipts();b.cast_source();b.resolve_source()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct declared controls required')
 validate_witnesses(o,rows);return [one_case(name,cid,d,p,v,rows,o) for v in selected]

# The exact8 played controls remain literal; only new scenes use this matrix.
pilot_case=one_case
CALIBRATED_VARIANTS={c:tuple([v]+(['green_1'] if c==7948 else [])) for c,v in CONTROLS.items()}
WITNESSES|={'Tropical Island','Fervor','Counterspell','Boomerang','Disenchant','Memnite','Darksteel Ingot','Darksteel Citadel','Mind Stone','Thran Dynamo','Ancestral Recall','Dark Ritual','Thraben Inspector','Clue','Elvish Mystic','Archangel of Thune','Clay Statue','Clergy of the Holy Nimbus','Liquimetal Coating'}
STATIC|={'Memnite'}
TOKEN_RULES['Clue']=(0,0,0,'Clue')
COMMON=('unfunded_0','wrong_color_1','countered_0','target_removed_0','replay_0','own_target_0','foreign_0','indestructible_0')
EXTRA={4935:('zero_MV_0','regeneration_boundary_0'),7948:('no_green_0','no_green_1','green_generic_0','red_generic_0'),12841:('white_0','no_token_0','foe_token_0','noncreature_token_0'),7575:('zero_MV_0','regeneration_allowed_0','gain_event_0'),7725:('no_hand_0','threshold_fail_0','hand_up_0','hand_down_0','regeneration_allowed_0'),5002:('no_match_0','decline_0','mana_spend_0'),12844:('fresh_token_0','token_combat_0'),4939:('MV_three_0','invalid_type_0'),8613:('basic_0','nonforest_guard_0','no_match_0','decline_0','mana_spend_0')}
MATRIX_GAPS=['All8 actual controls retain exact BODY/FULL. New physical target/reward/mana/search/response/seat scenarios are additive; typed followers remain held.','Artifact Mutation cannot-regenerate uses actual Liquimetal Coating on automatic Clergy, returned Coating, and a real paid Disenchant regeneration control before the primary. No optional-regeneration unused-input observer is needed for this rule. Any failed witness prerequisite stops before dependent target inputs.','Populate human chooses an already bound own creature token; AI identical Soldier copies use its actual automatic branch. Clue and opponent-only token negatives are real produced objects, not seeded proxies. Shrouded-token/late exotic-copy interactions remain held until their precise picker admits a safe independent witness.','Conditional Rending hand changes are modeled chronologically through actual paid Recall/Ritual responses; resolve_response drains response AND parent, so no halfway stack or damage assertion is fabricated.','Printed source descriptor defines token P/T/color/subtype; generic Goblin token-name2/1-Haste collision remains pinned as such. Fresh attack denial and later real Goblin combat independently test no inherited Haste and actual1power.','No terminal loss, callback/history/type/counter setters, forced illegal targets, AI strategy or unused-choice-knowns. Cast rejection/failed prerequisite claims end at their actual executed boundary.']
def matrix_variants(p):return ([] if p['csvid']==7948 else [CONTROLS[p['csvid']].rsplit('_',1)[0]+'_1'])+[v for v in COMMON if not(p['csvid']==4939 and v=='indestructible_0')]+list(EXTRA[p['csvid']])
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[c for c in self.setup if c['ref']!=ref]
 def replace(self,ref,name):
  self.cards[ref].update(name=name,power=int(self.o[name].get('power','0') or '0'),toughness=int(self.o[name].get('toughness','0') or '0'));next(c for c in self.setup if c['ref']==ref)['name']=name
 def build(self):
  super().build();p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.green_spent=m not in ('no_green','red_generic');self.keep_target=False
  if m=='own_target':self.cards['victim'].update(player=p,owner=p);next(c for c in self.setup if c['ref']=='victim')['player']=p
  if m=='foreign':self.cards['victim']['owner']=p;next(c for c in self.setup if c['ref']=='victim')['state']=['opponent_owned']+(['tapped'] if self.cards['victim']['tapped'] else [])
  if m=='indestructible':
   self.replace('victim','Darksteel Citadel' if k in ('basic_search','Forest_search','Goblin') else 'Darksteel Ingot');self.cards['victim']['tapped']=True;next(c for c in self.setup if c['ref']=='victim')['state']=['tapped'];self.keep_target=True
   if k=='hand_threshold_draw':
    for i in range(2):self.add('Forest','extra_hand'+str(i),p,'hand')
  if m=='zero_MV':self.replace('victim','Memnite')
  if m=='regeneration_boundary':
   self.replace('victim','Clergy of the Holy Nimbus');self.cards['victim'].update(player=p,owner=p);next(c for c in self.setup if c['ref']=='victim')['player']=p;self.add('Liquimetal Coating','coating',p,'hand');self.add('Boomerang','return_coating',p,'hand');self.add('Disenchant','reg_control',p,'hand')
  if m=='regeneration_allowed':
   self.replace('victim','Clay Statue');self.keep_target=True
   if k=='hand_threshold_draw':
    for i in range(3):self.add('Forest','extra_hand'+str(i),p,'hand')
  if m=='no_token':self.remove('producer')
  if m=='foe_token':self.cards['producer'].update(player=q,owner=q);next(c for c in self.setup if c['ref']=='producer')['player']=q
  if m=='noncreature_token':self.replace('producer','Thraben Inspector')
  if m=='gain_event':self.add('Archangel of Thune','observer',p,'hand')
  if m=='no_hand':self.remove('hand_count')
  if m=='threshold_fail':self.replace('victim','Mind Stone');self.cards['victim']['tapped']=True;next(c for c in self.setup if c['ref']=='victim')['state']=['tapped']
  if m=='hand_up':self.replace('victim','Thran Dynamo');self.cards['victim']['tapped']=True;next(c for c in self.setup if c['ref']=='victim')['state']=['tapped'];self.add('Forest','fourth_draw',p,'library')
  if m=='hand_down':self.remove('hand_count')
  if m in ('countered','target_removed','hand_up','hand_down'):
   self.add({'countered':'Counterspell','target_removed':'Boomerang','hand_up':'Ancestral Recall','hand_down':'Dark Ritual'}[m],'response',p if m in ('hand_up','hand_down') else q,'hand')
  if m=='no_match':self.replace('find_land','Darksteel Citadel')
  if m=='MV_three':self.replace('victim','Fervor')
  if m=='invalid_type':self.replace('victim','Bonesplitter')
  if m=='basic' or m=='mana_spend' and k=='Forest_search':self.replace('find_land','Forest')
  if m=='mana_spend':self.add('Elvish Mystic','spend',p,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):
  if self.p['kind']=='green_spent':return [3,0,0,0,0,1] if self.mode=='no_green' else [2,0,0,0,1,1] if self.mode=='red_generic' else [2,0,0,1,0,1]
  if self.mode=='white':return [0,0,0,0,0,2]
  return super().source_price()
 def real_tokens(self,name,number):
  if name!='Clue':return super().real_tokens(name,number)
  p=self.owner;self.emit('assert_zone_multiplicity',player=p,zone='battlefield',index=self.rows[name]['csvid'],value=number)
  for i in range(number):
   ref='token_Clue_'+str(i);self.cards[ref]=dict(name=name,player=p,owner=p,zone='battlefield',tapped=False,damage=0,counters=0,boost=0,attached=None,token=True,power=0,toughness=0,printed_types=['Artifact'],color_mask=0,subtype='Clue');self.emit('bind_permanent_copy',ref=ref,player=p,index=i,value=self.rows[name]['csvid'])
 def prepare(self):
  p,q,m=self.owner,self.foe,self.mode
  if 'producer' in self.cards:
   if m=='noncreature_token':self.play('producer',destination='battlefield');self.real_tokens('Clue',1)
   else:
    who=self.cards['producer']['player'];self.play('producer')
    if who==p:self.real_tokens('Soldier',2)
    else:
     for i in range(2):
      ref='foe_Soldier_'+str(i);self.cards[ref]=dict(name='Soldier',player=q,owner=q,zone='battlefield',tapped=False,damage=0,counters=0,boost=0,attached=None,token=True,power=1,toughness=1,printed_types=['Creature'],color_mask=32,subtype='Soldier');self.emit('bind_permanent_copy',ref=ref,player=q,index=i,value=self.rows['Soldier']['csvid'])
  if 'observer' in self.cards:self.play('observer',destination='battlefield');self.emit('assert_card',ref='observer',property='plus1_counters',value=0)
  if m=='regeneration_boundary':
   self.play('coating',destination='battlefield');self.emit('choose_target',player=p,ref='victim');self.emit('activate',ref='coating',value=1);self.stack=1;self.cards['coating']['tapped']=True;self.settle();self.cards['victim']['printed_types']=['Creature','Artifact'];self.emit('assert_matching_permanents',player=p,index=self.rows['Clergy of the Holy Nimbus']['csvid'],property='artifact',value=1)
   self.play('return_coating',target='coating');self.cards['coating'].update(zone='hand',tapped=False)
   self.fund(p,price(self.o['Disenchant']));self.emit('require_can_cast',ref='reg_control',value=1);self.cast('reg_control',target='victim');self.emit('announce_spell',ref='reg_control');self.settle();self.finish('reg_control');self.cards['victim']['tapped']=True;self.emit('require_card',ref='victim',property='in_play',value=1);self.receipts()
 def cast_source(self,allowed=True):
  p,m=self.owner,self.mode;due=self.source_price();pool=[0]*6 if m=='unfunded' else [sum(self.p['normal_mana']),0,0,0,0,0] if m=='wrong_color' else due;self.fund(p,pool)
  if allowed:
   if self.p['kind']=='green_spent' and p==0 and self.green_spent:self.emit('choose_dialog',player=p,value=0 if m=='green_generic' else 1)
   if p==0 and m in ('green_generic','red_generic'):self.emit('choose_mana',player=p,color=3 if m=='green_generic' else 4)
   if m=='regeneration_boundary':self.emit('require_can_cast',ref='source',value=1)
   self.emit('choose_target',player=p,ref='victim')
  self.emit('cast',ref='source',value=int(allowed));self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=int(not allowed))
  if allowed:self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6
  self.emit('assert_stack',value=self.stack);self.money()
 def drawn(self,p,n=1):
  cards=[c for c in self.cards.values() if c['owner']==p and c['zone']=='library'];assert len(cards)>=n
  for c in cards[:n]:c['zone']='hand'
 def resolve_source(self):
  p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.emit('announce_spell',ref='source');fizzled=m in ('countered','target_removed')
  if m in ('countered','target_removed','hand_up','hand_down'):
   if m=='hand_up':self.emit('choose_player',player=p,value=p)
   self.cast('response',target='victim' if m=='target_removed' else None,response=True);self.settle(response=True);self.finish('response')
   if m=='target_removed':self.cards['victim'].update(zone='hand',tapped=False,damage=0,counters=0,boost=0)
   if m=='hand_up':self.drawn(p,3)
   if m=='hand_down':self.pools[p][1]+=3
  else:
   if m=='regeneration_allowed':self.fund(q,[2,0,0,0,0,0]);self.emit('choose_regeneration',ref='victim')
   if k=='populate' and p==0 and any(c['zone']=='battlefield' and c['player']==p and c['token'] and self.typ(c,'Creature') for c in self.cards.values()):self.emit('choose_target',player=p,ref='token_Soldier_0')
   if k in ('basic_search','Forest_search'):
    self.emit('observe_search_filters',value=1)
    self.emit('choose_optional_zone',player=p,value=self.rows[self.cards['find_land']['name']]['csvid']) if m in ('no_match','decline') else self.emit('choose_zone_card',player=p,value=self.rows[self.cards['find_land']['name']]['csvid'])
   self.settle()
  if not fizzled:
   amount=int(self.o[self.cards['victim']['name']]['cmc']);hand=sum(c['zone']=='hand' and c['owner']==p for c in self.cards.values());destroy=k!='hand_threshold_draw' or amount<=hand
   if destroy and not self.keep_target:self.cards['victim'].update(zone='graveyard',tapped=False,damage=0,counters=0,boost=0)
   if m=='regeneration_allowed':self.cards['victim']['tapped']=True;self.pools[q]=[0]*6
   if k in ('mutation_artifact','mutation_enchantment'):self.real_tokens('Saproling',amount)
   elif k=='green_spent' and self.green_spent:self.real_tokens('Saproling',2)
   elif k=='populate' and any(c['zone']=='battlefield' and c['player']==p and c['token'] and self.typ(c,'Creature') for c in self.cards.values()):self.real_tokens('Soldier',1)
   elif k=='life_MV':
    self.life[p]+=amount
    if 'observer' in self.cards and amount>0:self.cards['observer']['counters']+=1
   elif k=='hand_threshold_draw':self.drawn(p)
   elif k in ('basic_search','Forest_search'):
    self.shuffled[p]+=1;self.unordered.add(p);self.emit('assert_offered_legal_card',index=self.rows['Mountain']['csvid'],value=0) if k=='Forest_search' and m not in ('basic','no_match') else None;self.emit('assert_offered_selection_required',value=0);self.emit('assert_offered_legal_card',index=self.rows[self.cards['find_land']['name']]['csvid'],value=int(m!='no_match'))
    if m not in ('no_match','decline'):self.cards['find_land'].update(zone='battlefield',tapped=True);self.emit('bind_permanent_copy',ref='find_land',player=p,index=0,value=self.rows[self.cards['find_land']['name']]['csvid'])
   elif k=='Goblin':self.real_tokens('Goblin',1)
  self.finish('source');self.receipts()
 def after(self):
  p,q,m=self.owner,self.foe,self.mode
  if m in ('mana_spend','token_combat'):
   self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q);self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('turn',player=p,value=0)
   for c in self.cards.values():
    if c['zone']=='battlefield':c['tapped']=False
  if m=='mana_spend':
   self.emit('activate',ref='find_land',value=1);self.cards['find_land']['tapped']=True;self.settle();self.pools[p][3]+=1;self.money();self.emit('cast',ref='spend',value=1);self.emit('assert_choices_consumed');self.cards['spend']['zone']='stack';self.stack=1;self.pools[p][3]-=1;self.money();self.emit('announce_spell',ref='spend');self.settle();self.finish('spend','battlefield');self.receipts()
  if m in ('fresh_token','token_combat'):
   ref='token_Goblin_0';self.emit('begin_attackers');self.emit('attack',ref=ref,value=int(m=='token_combat'));self.emit('finish_attackers')
   if m=='token_combat':self.cards[ref]['tapped']=True;self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.life[q]-=1;self.emit('end_combat')
   self.emit('assert_card',ref=ref,property='attacking',value=0);self.receipts()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);b=MatrixBoard(name,p,mode,int(seat),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.receipts();b.prepare();b.receipts();denied=mode in ('unfunded','wrong_color','invalid_type');b.cast_source(allowed=not denied)
 if denied:b.receipts()
 else:
  cut=len(b.steps);b.resolve_source();b.after()
  if mode=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def one_case(name,cid,d,p,v,rows,o):return pilot_case(name,cid,d,p,v,rows,o) if v in CALIBRATED_VARIANTS[cid] else matrix_case(name,cid,d,p,v,rows,o)

PILOT_IDS=(4935,7948,12841,7575,7725,5002,12844)
FOLLOWER_IDS=(4939,8613)
