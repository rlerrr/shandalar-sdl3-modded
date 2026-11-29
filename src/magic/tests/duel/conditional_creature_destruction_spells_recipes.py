"""Private positive controls; no runtime qualification implied."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='conditional_creature_destruction_spells';PREFIX='ConditionalCreatureDestructionSpellsRecipe'
PROFILE=Path(__file__).parent/'data/conditional_creature_destruction_spells_wave9_profiles.json'
KINDS={10539:'two_Vampires',13884:'enchanted_or_enchantment',5571:'nonblack_grave_count',15045:'red_black_combat',14351:'prior_plus1'}
WITNESSES={'Grizzly Bears','Vampire Nighthawk','Sengir Vampire','Holy Strength','Arbor Armament','Goblin Piker','Forest','Island','Plains','Snake'}
STATIC={'Grizzly Bears','Goblin Piker'}
GAPS=['Five sparse positive controls only. Current Batch029 context and canonical BODY/FULL are pinned; actual Native payment/target conditions await root capture, no behavior or failure inferred.',
 'Whole printed clauses remain authoritative. Selected drafts are positive effect0 only; both actors, negatives, counter/response/removal/replay and regeneration/indestructible contrasts await calibrated controls.',
 'No named Vampire observer exists. Real pinned normal Vampire creatures support the cast gate; authentic noncreature Vampire/text-change composition is held rather than narrowing printed Vampires to creatures.',
 'Feast Dreams equipment-only and unenchanted negatives must use a qualified source-specific admission observer before any illegal target input. Raw preliminary query does not prove a failed cast.',
 'Surge uses true attacker declarations after real scheduled turns. No attacking flag/history seeding, synthetic counter setters or guessed color masks. Post-combat completion is not claimed by the early combat-window effect draft.',
 'Ghastly own grave card cardinality counts duplicate lands and excludes its still-resolving source; resolution-time count/toughness changes need actual paid responses. AI low-value casting preferences are not rules obligations.',
 'Rite Snake characteristics come from printed producer Oracle and actual18821 generic token identity, not ambiguous generic token name text. Real Arbor Armament creates the counter. Token combat/expiry and multiple counters remain distinct pending fixtures.',
 'No unoffered optional AI menus, unused-choice/sentinel knowns, source-only knowns, or unexecuted-suffix effect claims. Actual Human0 Clergy control is required before any regeneration composition.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole exact normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source identity mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],normal_mana=price(o),clauses=[o['oracle_text']])
def variants(p):return ['effect_0']
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('whole exact declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!= {'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('source/witness changed: '+n)
   if o[n].get('layout')!=('token' if n=='Snake' else 'normal'):raise ValueError('layout changed')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k=self.owner,self.foe,self.p['kind'];self.add('Goblin Piker' if k=='red_black_combat' else 'Grizzly Bears','victim',q)
  if k=='two_Vampires':self.add('Vampire Nighthawk','vampire0',p);self.add('Sengir Vampire','vampire1',p)
  if k=='enchanted_or_enchantment':self.add('Holy Strength','aura',p,'hand')
  if k=='nonblack_grave_count':
   for i in range(2):self.add('Forest','grave'+str(i),p,'graveyard')
  if k=='prior_plus1':self.add('Arbor Armament','counter_spell',p,'hand')
  for seat in (0,1):
   for i,n in enumerate(('Plains','Island','Forest')):self.add(n,'library'+str(seat)+'_'+str(i),seat,'library')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def source_price(self):return list(self.p['normal_mana'])
 def prepare(self):
  k=self.p['kind']
  if k=='enchanted_or_enchantment':self.play('aura',target='victim',destination='battlefield');self.cards['aura']['attached']='victim'
  if k=='prior_plus1':self.play('counter_spell',target='victim');self.cards['victim']['counters']=1;self.emit('assert_card',ref='victim',property='plus1_counters',value=1)
  if k=='red_black_combat':
   for seat in (self.foe,self.owner):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
   self.emit('turn',player=self.foe,value=0);self.emit('begin_attackers');self.emit('attack',ref='victim',value=1);self.cards['victim']['tapped']=True;self.emit('finish_attackers');self.settle();self.emit('require_card',ref='victim',property='attacking',value=1)
 def receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money();counts=Counter((self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone']!='stack');self.seen|=set(counts)
  for seat in (0,1):
   self.emit('assert_life',player=seat,value=self.life[seat])
   for zone in ('hand','battlefield','graveyard','exile','library'):self.emit('assert_zone',player=seat,zone=zone,value=sum(n for(who,z,_),n in counts.items() if who==seat and z==zone))
  for seat,zone,cid in sorted(self.seen):self.emit('assert_zone_multiplicity',player=seat,zone=zone,index=cid,value=counts[seat,zone,cid])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   if self.typ(c,'Creature'):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.stats(c,prop))
    self.emit('assert_card',ref=ref,property='plus1_counters',value=c['counters'])
   if c['token']:
    self.emit('assert_card',ref=ref,property='color',value=8)
    for prop in ('token','subtype_Snake'):self.emit('assert_matching_permanents',player=c['player'],index=self.rows['Snake']['csvid'],property=prop,value=1)
 def apply(self):
  self.emit('announce_spell',ref='source');self.settle();v=self.cards['victim'];had_counter=v['counters']>0;v.update(zone='graveyard',damage=0,counters=0,tapped=False)
  if self.p['kind']=='enchanted_or_enchantment':self.cards['aura'].update(zone='graveyard',attached=None)
  if self.p['kind']=='two_Vampires':self.life[self.owner]+=4
  if self.p['kind']=='red_black_combat':self.life[self.owner]+=2
  if self.p['kind']=='prior_plus1' and had_counter:
   self.cards['snake']=dict(name='Snake',player=self.owner,owner=self.owner,zone='battlefield',power=1,toughness=1,counters=0,boost=0,damage=0,tapped=False,attached=None,token=True,printed_types=['Creature']);self.emit('bind_permanent_copy',ref='snake',player=self.owner,index=0,value=self.rows['Snake']['csvid'])
  self.finish('source');self.receipts()
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or selected!=['effect_0']:raise ValueError('positive source draft only')
 validate_witnesses(o,rows);b=Board(name,p,'control',0,rows,o);b.emit('turn',player=0,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts();b.cast('source',target='victim');b.emit('require_card',ref='source',property='in_hand',value=0);b.apply()
 return [dict(name=f'{PREFIX}_{cid}_effect_0',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant='effect_0',params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))]

# The five captured controls and their original FULL metadata stay literal.
pilot_expand=expand
COMMON=('effect_1','unfunded_0','wrong_color_1','countered_0','target_removed_0','target_hexproof_0','own_target_0','foreign_0','replay_0','indestructible_0')
EXTRA={10539:('gate_zero_0','gate_one_0','gate_opposing_0','gate_three_0','gate_removed_0','regeneration_0'),13884:('enchantment_creature_0','enchantment_creature_1','aura_removed_0'),5571:('grave_zero_0','grave_one_0','grave_three_0','opposing_graves_0','grave_up_response_0','toughness_up_response_0','large_toughness_0'),15045:('black_attacker_0','blocking_0'),14351:('no_counter_0','two_counters_0','counter_response_0','fresh_token_0','token_combat_0')}
WITNESSES|={'Counterspell','Boomerang','Mizzium Skin','Darksteel Myr','Chaoslace','Clergy of the Holy Nimbus','Nyxborn Shieldmate','Disenchant','Dark Ritual','Giant Growth','Hill Giant','Scathe Zombies','Murder'}
STATIC|={'Scathe Zombies','Hill Giant'}
MATRIX_GAPS=['The exact5 played controls retain their original BODY/FULL. Novel scenes cover actual paid source/response/conditional predicates and printed riders; no Native result is inferred.',
 'Invalid Black/noncombat/equipment-only target declarations are not forced. Original unsafe negative selector intentions remain held until a real source-specific admission/offer observer is qualified. Vampire0/1/opposing negatives use the actual source cast restriction with no target hint.',
 'Rite actual token creation is Boolean even with two real plus1 counters; an indestructible legal target still creates the printed token. Fresh-token denial and later actual combat independently test no Haste and printed1power.',
 'True snapshot replay uses capture/record_state/restore/ai_roundtrip around actual resolution; no history/counter/callback setter. resolve_response drains response AND parent, so all causal expectations are settled final observations.',
 'Human0 automatic Clergy is the regeneration target, avoiding known unqualified AI1 regeneration behavior. No optional AI hints, unused-choice assertions or sentinel-based knowns. Noncreature Vampire and text-change subtype compositions remain held.']
def variants(p):return ['effect_0']+list(COMMON)+list(EXTRA[p['csvid']])
class MatrixBoard(Board):
 def stats(self,c,prop):return super().stats(c,prop)+(c.get('toughness_boost',0) if prop=='toughness' else 0)
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[x for x in self.setup if x['ref']!=ref]
 def replace(self,ref,name):
  c=self.cards[ref];c.update(name=name,power=int(self.o[name].get('power','0') or '0'),toughness=int(self.o[name].get('toughness','0') or '0'));next(x for x in self.setup if x['ref']==ref)['name']=name
 def build(self):
  super().build();p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.keep_target=m in ('indestructible','regeneration')
  if m=='own_target':self.cards['victim'].update(player=p,owner=p);next(x for x in self.setup if x['ref']=='victim')['player']=p
  if m=='foreign':self.cards['victim']['owner']=p;next(x for x in self.setup if x['ref']=='victim')['state']=['opponent_owned']
  if m=='indestructible':
   self.replace('victim','Darksteel Myr')
   if k=='red_black_combat':self.add('Chaoslace','red_spell',p,'hand')
  if m=='regeneration':
   self.replace('victim','Clergy of the Holy Nimbus');self.cards['victim'].update(player=0,owner=0);next(x for x in self.setup if x['ref']=='victim')['player']=0
  if m in ('gate_zero','gate_opposing'):self.remove('vampire0');self.remove('vampire1')
  if m=='gate_one':self.remove('vampire1')
  if m=='gate_opposing':self.add('Vampire Nighthawk','opposing_vampire0',q);self.add('Sengir Vampire','opposing_vampire1',q)
  if m=='gate_three':self.add('Vampire Nighthawk','vampire2',p)
  if m=='gate_removed':self.add('Murder','response',p,'hand')
  if m=='enchantment_creature':self.replace('victim','Nyxborn Shieldmate');self.remove('aura')
  if m=='aura_removed':self.add('Disenchant','response',p,'hand')
  if m in ('grave_zero','grave_one','grave_up_response','opposing_graves'):
   self.remove('grave1')
   if m in ('grave_zero','opposing_graves'):self.remove('grave0')
   if m=='opposing_graves':
    for i in range(3):self.add('Forest','opposing_grave'+str(i),q,'graveyard')
  if m=='grave_three':self.add('Forest','grave2',p,'graveyard')
  if m=='grave_up_response':self.add('Dark Ritual','response',p,'hand')
  if m=='toughness_up_response':self.add('Giant Growth','response',q,'hand')
  if m=='large_toughness':self.replace('victim','Hill Giant')
  if m=='black_attacker':self.replace('victim','Scathe Zombies')
  if m=='blocking':self.add('Grizzly Bears','attacker',p)
  if m=='no_counter':self.remove('counter_spell')
  if m=='two_counters':self.add('Arbor Armament','counter_spell2',p,'hand')
  if m=='counter_response':self.remove('counter_spell');self.add('Arbor Armament','response',p,'hand')
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m=='target_removed':self.add('Boomerang','response',q,'hand')
  if m=='target_hexproof':self.add('Mizzium Skin','response',self.cards['victim']['player'],'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def prepare(self):
  k,m=self.p['kind'],self.mode
  if k=='enchanted_or_enchantment' and 'aura' in self.cards:self.play('aura',target='victim',destination='battlefield');self.cards['aura']['attached']='victim'
  if k=='prior_plus1':
   for ref in ('counter_spell','counter_spell2'):
    if ref in self.cards:self.play(ref,target='victim');self.cards['victim']['counters']+=1
   self.emit('assert_card',ref='victim',property='plus1_counters',value=self.cards['victim']['counters'])
  if k=='red_black_combat':
   for seat in (self.foe,self.owner):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
   actor=self.owner if m=='blocking' else self.cards['victim']['player'];self.emit('turn',player=actor,value=0)
   if 'red_spell' in self.cards:self.play('red_spell',target='victim');self.emit('assert_card',ref='victim',property='color',value=16)
   self.emit('begin_attackers');attacker='attacker' if m=='blocking' else 'victim';self.emit('attack',ref=attacker,value=1);self.cards[attacker]['tapped']=True;self.emit('finish_attackers');self.settle()
   if m=='blocking':self.emit('begin_blockers');self.emit('block',ref='victim',other='attacker',value=1);self.emit('advance_combat');self.settle();self.emit('require_card',ref='victim',property='blocking_count',value=1)
   else:self.emit('require_card',ref='victim',property='attacking',value=1)
 def source_cast(self):
  p,m=self.owner,self.mode;denied=m in ('unfunded','wrong_color','gate_zero','gate_one','gate_opposing');due=self.source_price();pool=list(due)
  if m=='unfunded':pool=[0]*6
  if m=='wrong_color':color=next(i for i in range(1,6) if pool[i]);pool[4 if color!=4 else 2]+=pool[color];pool[color]=0
  self.fund(p,pool)
  if not denied:self.emit('choose_target',player=p,ref='victim')
  self.emit('cast',ref='source',value=int(not denied));self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=int(denied))
  if not denied:self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6
  self.emit('assert_stack',value=self.stack);self.money();return not denied
 def snake(self):
  self.cards['snake']=dict(name='Snake',player=self.owner,owner=self.owner,zone='battlefield',power=1,toughness=1,counters=0,boost=0,damage=0,tapped=False,attached=None,token=True,printed_types=['Creature']);self.emit('bind_permanent_copy',ref='snake',player=self.owner,index=0,value=self.rows['Snake']['csvid'])
 def apply(self):
  p,k,m=self.owner,self.p['kind'],self.mode;self.emit('announce_spell',ref='source');v=self.cards['victim'];had_counter=v['counters']>0;fizzled=m in ('countered','target_removed','target_hexproof','aura_removed')
  if 'response' in self.cards:
   ref='vampire0' if m=='gate_removed' else 'aura' if m=='aura_removed' else 'victim'
   self.cast('response',target=None if m in ('countered','grave_up_response') else ref,response=True);self.settle(response=True);self.finish('response')
   if m=='gate_removed':self.cards['vampire0'].update(zone='graveyard',tapped=False,damage=0)
   if m=='aura_removed':self.cards['aura'].update(zone='graveyard',attached=None)
   if m=='target_removed':v.update(zone='hand',damage=0,counters=0,boost=0,tapped=False)
   if m=='target_hexproof':v['toughness_boost']=1
   if m=='grave_up_response':self.pools[p][1]+=3
   if m=='toughness_up_response':v['boost']+=3
   if m=='counter_response':v['counters']+=1;had_counter=True
  else:self.settle()
  if not fizzled:
   grave=sum(c['zone']=='graveyard' and c['owner']==p for c in self.cards.values());destroy=k!='nonblack_grave_count' or self.stats(v,'toughness')<=grave
   if destroy and not self.keep_target:
    v.update(zone='graveyard',damage=0,counters=0,boost=0,tapped=False)
    if 'aura' in self.cards and self.cards['aura']['zone']=='battlefield':self.cards['aura'].update(zone='graveyard',attached=None)
   if m=='regeneration':v['tapped']=True
   if k=='two_Vampires':self.life[p]+=4
   if k=='red_black_combat':self.life[p]+=2
   if k=='prior_plus1' and had_counter:self.snake()
  elif m=='target_removed' and 'aura' in self.cards and self.cards['aura']['zone']=='battlefield':self.cards['aura'].update(zone='graveyard',attached=None)
  self.finish('source');self.receipts()
 def after(self):
  if self.mode in ('fresh_token','token_combat'):
   if self.mode=='token_combat':
    for seat in (self.foe,self.owner):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
    self.emit('turn',player=self.owner,value=0)
   self.emit('begin_attackers');self.emit('attack',ref='snake',value=int(self.mode=='token_combat'));self.emit('finish_attackers')
   if self.mode=='token_combat':self.cards['snake']['tapped']=True;self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.foe]-=1
   self.receipts()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);b=MatrixBoard(name,p,mode,int(seat),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts()
 if b.source_cast():
  cut=len(b.steps);b.apply();b.after()
  if mode=='replay':suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 else:b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct declared variants required')
 validate_witnesses(o,rows);return [pilot_expand(name,cid,d,p,[v],rows,o)[0] if v=='effect_0' else matrix_case(name,cid,d,p,v,rows,o) for v in selected]
