"""Paid equal-damage selectors, real block restrictions and resolution Hellbent."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='equal_multi_target_damage_spells';PREFIX='EqualMultiTargetDamageSpellsRecipe'
PROFILE=Path(__file__).parent/'data/equal_multi_target_damage_spells_wave9_profiles.json'
KINDS={13785:'mandatory_any',15794:'optional_creature',15683:'optional_block2',11082:'optional_block3',8308:'hellbent_pair'}
WITNESSES={'Hill Giant','Armored Cancrix','Scaled Wurm','Forest','Island','Mountain'}
STATIC={'Hill Giant','Armored Cancrix','Scaled Wurm'}
GAPS=['Five Human0 paid controls only. Numeric follower16386 remains outside this pilot scope. Calibrate actual selectors, damage, block rider and Hellbent before broad variants; no source-inferred Known.',
 'Whole Oracle permits any-target creatures/players/planeswalkers for Pinnacle, but other four sources target only creatures. Mandatory distinct two targets are not an optional one-target spell. No illegal duplicate/insufficient picker or guessed raw-query rejection is forced.',
 'Dual Shot uses one actual target followed by native optional Cancel with an explicit legal second fallback. Sparkmage and Wrap choose full2/3 maxima. Human zero/remaining count and actual independent-validity response paths await calibrated expansion; unoffered input is protocol, never Known.',
 'Pinnacle explicit AI target preferences are not Oracle limitations. Arbitrary actor1 player/planeswalker preferences and voluntary optional counts remain held until an honest actual choice contract is qualified.',
 'Sparkmage/Wrap cannot-block is observed by real legal block attempts with an untargeted control. Normal cleanup/next-turn expiry and prevention-independent restriction remain future full-matrix cases, not guessed ability flags.',
 'Twinstrike has only its source card in the caster hand. Real cast empties the hand; targets are5-toughness creatures and are destroyed at resolution, not damage2 or sacrifice. Nonempty hand, actual hand-changing response, ordinary regeneration/indestructible contrast await full matrix.',
 'No synthetic callback/history/card-state/counter setters, damage-object halfway response, terminal loss, sentinel counters or AI-strategy Known. Proper real main timing, exact printed costs, physical source/owner zones and actual combat are required.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get((o or {}).get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal' or o.get('type_line') not in ('Instant','Sorcery'):raise ValueError('whole exact normal damage source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('unqualified source identity')
 optional=c in (15794,15683,11082)
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],printed_type=o['type_line'],normal_mana=price(o),damage=3 if c==13785 else 2 if c==8308 else 1,minimum_targets=0 if optional else 2,maximum_targets=3 if c==11082 else 2,distinct_targets=True,target_type='any' if c==13785 else 'creature',cannot_block=c in (15683,11082),hellbent_destroy=c==8308,clauses=[o['oracle_text']])
def variants(p):return ['effect_0']
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('complete exact equal damage contract required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC or o[n].get('layout')!='normal':raise ValueError('implemented source/witness changed: '+n)
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,c=self.owner,self.foe,self.p['csvid'];self.chosen=['first','second']
  self.add('Armored Cancrix' if c in (13785,8308) else 'Hill Giant','first',q);self.add('Armored Cancrix','second',q)
  if c==11082:self.add('Scaled Wurm','third',q);self.chosen.append('third')
  if c==15794:self.chosen=['first']
  self.add('Armored Cancrix' if self.p['cannot_block'] else 'Hill Giant','untargeted',q)
  if self.p['cannot_block']:self.add('Hill Giant','attacker',p)
  for seat in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain')):self.add(n,'library'+str(seat)+'_'+str(i),seat,'library')
  self.seen={(self.zone_player(x),x['zone'],self.rows[x['name']]['csvid']) for x in self.cards.values()}
 def prepare(self):
  if self.p['cannot_block']:
   for seat in (self.foe,self.owner):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
   self.emit('turn',player=self.owner,value=0)
 def source_price(self):return list(self.p['normal_mana'])
 def cast_source(self):
  p=self.owner;self.fund(p,self.source_price())
  for ref in self.chosen:self.emit('choose_target',player=p,ref=ref)
  if self.p['csvid']==15794:self.emit('choose_optional_target',player=p,ref='second')
  self.emit('cast',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=0);self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6;self.emit('assert_stack',value=1);self.money()
 def apply(self):
  self.emit('announce_spell',ref='source');self.settle()
  for ref in self.chosen:
   c=self.cards[ref]
   if self.p['hellbent_destroy']:c.update(zone='graveyard',damage=0,tapped=False)
   else:c['damage']+=self.p['damage']
  self.finish('source');self.receipts()
 def combat(self):
  if not self.p['cannot_block']:return
  self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.cards['attacker']['tapped']=True;self.emit('finish_attackers');self.emit('begin_blockers')
  for ref in self.chosen:self.emit('block',ref=ref,other='attacker',value=0)
  self.emit('block',ref='untargeted',other='attacker',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.cards['untargeted']['damage']+=3;self.cards['attacker']['damage']+=2;self.receipts()
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or selected!=['effect_0']:raise ValueError('calibration controls only')
 validate_witnesses(o,rows);b=Board(name,p,'control',0,rows,o);b.emit('turn',player=0,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts();b.cast_source();b.apply();b.combat()
 return [dict(name=f'{PREFIX}_{cid}_effect_0',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant='effect_0',params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))]

# Literal calibrated five controls are dispatched unchanged.
pilot_expand=expand
pilot_classify=classify
KINDS[16386]='mandatory_any2'
WITNESSES|={'Darksteel Myr','Darksteel Sentinel','Jace Beleren','Counterspell','Boomerang','Heroic Intervention','Safe Passage','Gilded Light','Inspiration','Clergy of the Holy Nimbus'}
COMMON=('effect_1','unfunded_0','wrong_color_1','countered_0','first_removed_0','second_removed_0','all_illegal_0','prevention_0','own_target_0','foreign_0','indestructible_0','cleanup_0','replay_0')
EXTRA={13785:('two_players_0','walker_0','player_shroud_0','mixed_targets_0'),16386:('two_players_0','walker_0','player_shroud_0','mixed_targets_0'),15794:('zero_0','two_0','no_creatures_0','only_removed_0'),15683:('zero_0','one_0','no_creatures_0','prevented_blocks_0','expiry_0','new_object_0'),11082:('zero_0','one_0','two_0','no_creatures_0','prevented_blocks_0','expiry_0','new_object_0'),8308:('damage_mode_0','hand_response_0','prevention_damage_0','indestructible_damage_0','regeneration_0')}
MATRIX_GAPS=['Exact five calibrated controls remain literal BODY/FULL. Follower16386 has actual independent paid equal2 target control before complement; no coverage is inferred solely from numeric alias.',
 'Human optional zero/one/two and actual maximum counts use real optional Cancel with a legal unselected fallback when picker remains; no-creature legal zero-target cast has no unoffered hint. Full-count actor1 creature-only choices are selected, but arbitrary voluntary AI count or Pinnacle/Furious player/planeswalker preference stays held.',
 'Mandatory and optional distinctness is preserved by legal selected objects. No forced duplicate/extra fourth target, unoffered Done, raw can_cast AI-policy or unsupported negative admission is baselined.',
 'Actual Safe Passage prevents damage but cannot prevent the block restriction or Hellbent destruction. Actual combat/normal cleanup/scheduled turn observes rider expiry; real Boomerang then paid Flash Sentinel is a fresh object with legal blocking, not a fabricated flag reset.',
 'Twinstrike real source cast empties a sole-card hand; extra Forest selects damage mode. Actual opponent Inspiration draws two pinned library cards before parent resolution, selecting damage rather than destruction. Human0 own Clergy automatic regeneration is independent of the older seat1 witness bug; no invented activation/fee.',
 'Actual paid Jace with fatal live guard precedes loyalty reads; dead Jace is proved through physical zones. Responses drain parent and response together. No midway damage objects, sentinel counters, synthetic callbacks/history or terminal/AI-strategy Known.']
def classify(o,cid=None):
 if (o or {}).get('name')!='Furious Reprisal':return pilot_classify(o,cid)
 pin=profiles()['sources'].get(o['name'])
 if not pin or not exact(pin['oracle'],o) or cid not in (None,16386) or pin['registry']['csvid']!=16386:raise ValueError('whole exact follower source required')
 return dict(schema=1,csvid=16386,kind=KINDS[16386],printed_cost=o['mana_cost'],printed_type=o['type_line'],normal_mana=price(o),damage=2,minimum_targets=2,maximum_targets=2,distinct_targets=True,target_type='any',cannot_block=False,hellbent_destroy=False,clauses=[o['oracle_text']])
def variants(p):return ['effect_0']+list(COMMON)+list(EXTRA[p['csvid']])
class MatrixBoard(Board):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[x for x in self.setup if x['ref']!=ref]
 def replace(self,ref,name):
  self.cards[ref].update(name=name,power=int(self.o[name].get('power','0') or '0'),toughness=int(self.o[name].get('toughness','0') or '0'));next(x for x in self.setup if x['ref']==ref)['name']=name
 def build(self):
  super().build();p,q,c,m=self.owner,self.foe,self.p['csvid'],self.mode
  self.chosen=['first','second']+(['third'] if c==11082 else [])
  if m=='zero':self.chosen=[]
  if m in ('one','only_removed'):self.chosen=['first']
  if m=='two':self.chosen=['first','second']
  if m=='no_creatures':
   for ref in list(self.cards):
    if self.cards[ref]['zone']=='battlefield' and self.typ(self.cards[ref],'Creature'):self.remove(ref)
   self.chosen=[]
  if m in ('own_target','regeneration'):
   self.cards['first'].update(player=p,owner=p);next(x for x in self.setup if x['ref']=='first')['player']=p
  if m=='foreign':self.cards['first']['owner']=p;next(x for x in self.setup if x['ref']=='first')['state']=['opponent_owned']
  if m in ('indestructible','indestructible_damage'):self.replace('first','Darksteel Myr')
  if m=='new_object':self.replace('first','Darksteel Sentinel');self.add('Boomerang','return_spell',q,'hand')
  if m=='regeneration':self.replace('first','Clergy of the Holy Nimbus')
  if m in ('damage_mode','prevention_damage','indestructible_damage'):self.add('Forest','hand_buffer',p,'hand')
  if m=='two_players':self.chosen=[q,p]
  if m in ('mixed_targets','player_shroud'):self.chosen=['first',q]
  if m=='walker':self.add('Jace Beleren','walker',q,'hand');self.cards['walker']['loyalty']=3;self.chosen=['first','walker']
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m in ('first_removed','second_removed','only_removed'):self.add('Boomerang','response',q,'hand');self.response_target='second' if m=='second_removed' else 'first'
  else:self.response_target=None
  if m=='all_illegal':self.add('Heroic Intervention','response',q,'hand')
  if m in ('prevention','prevented_blocks','prevention_damage'):self.add('Safe Passage','response',q,'hand')
  if m=='player_shroud':self.add('Gilded Light','response',q,'hand')
  if m=='hand_response':self.add('Inspiration','response',q,'hand')
  self.restricted=set();self.seen={(self.zone_player(x),x['zone'],self.rows[x['name']]['csvid']) for x in self.cards.values()}
 def prepare(self):
  if 'attacker' in self.cards:
   for seat in (self.foe,self.owner):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
   self.emit('turn',player=self.owner,value=0)
  if 'walker' in self.cards:
   self.emit('turn',player=self.foe,value=0);self.play('walker',destination='battlefield');self.emit('require_card',ref='walker',property='in_play',value=1);self.emit('assert_counter',ref='walker',counter_kind='loyalty',value=3);self.emit('turn',player=self.owner,value=0)
 def receipts(self):
  super().receipts()
  if 'walker' in self.cards and self.cards['walker']['zone']=='battlefield':self.emit('require_card',ref='walker',property='in_play',value=1);self.emit('assert_counter',ref='walker',counter_kind='loyalty',value=self.cards['walker']['loyalty'])
 def cast_source(self):
  p,m=self.owner,self.mode;due=self.source_price();denied=m in ('unfunded','wrong_color');pool=[0]*6 if m=='unfunded' else [sum(due),0,0,0,0,0] if m=='wrong_color' else due;self.fund(p,pool)
  if not denied:
   for target in self.chosen:
    if isinstance(target,int):self.emit('choose_player',player=p,value=target)
    else:self.emit('choose_target',player=p,ref=target)
   if self.p['csvid']==16386 and p==1:
    for target in self.chosen:self.emit('choose_target',player=p,ref=target)
   if len(self.chosen)<self.p['maximum_targets'] and self.mode!='no_creatures':self.emit('choose_optional_target',player=p,ref=next(r for r in ('first','second','third') if r in self.cards and r not in self.chosen))
  self.emit('cast',ref='source',value=int(not denied));self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=int(denied))
  if not denied:self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6
  self.emit('assert_stack',value=self.stack);self.money();return not denied
 def draw_cards(self,pl,n):
  refs=[r for r,c in self.cards.items() if c['owner']==pl and c['zone']=='library'][:n]
  for ref in refs:
   c=self.cards[ref];c['zone']='hand';self.emit('bind_hand_copy',ref=ref,player=pl,index=0,value=self.rows[c['name']]['csvid'])
 def hit(self,target,n):
  if isinstance(target,int):self.life[target]-=n;return
  c=self.cards[target]
  if 'loyalty' in c:
   c['loyalty']-=n
   if c['loyalty']<=0:c.update(zone='graveyard',damage=0,tapped=False)
   return
  c['damage']+=n
  if c['damage']>=self.stats(c,'toughness') and 'Indestructible' not in self.o[c['name']].get('keywords',[]):c.update(zone='graveyard',damage=0,tapped=False)
 def apply(self):
  p,q,m=self.owner,self.foe,self.mode;self.emit('announce_spell',ref='source');illegal=set();shield=None
  if 'response' in self.cards:
   if m=='hand_response':self.emit('choose_player',player=q,value=p)
   self.cast('response',target=self.response_target,response=True);self.settle(response=True);self.finish('response')
   if m in ('first_removed','second_removed','only_removed'):
    self.cards[self.response_target].update(zone='hand',tapped=False,damage=0,counters=0,boost=0);illegal.add(self.response_target)
   if m=='all_illegal':illegal|={r for r in self.chosen if isinstance(r,str) and self.cards[r]['player']==q}
   if m in ('prevention','prevented_blocks','prevention_damage'):shield=q
   if m=='player_shroud':illegal.add(q)
   if m=='hand_response':self.draw_cards(p,2)
  else:self.settle()
  destroy=self.p['hellbent_destroy'] and not any(c['owner']==p and c['zone']=='hand' for c in self.cards.values())
  if m!='countered':
   for ref in self.chosen:
    if ref in illegal:continue
    if destroy:
     c=self.cards[ref]
     if c['name']=='Clergy of the Holy Nimbus':c.update(tapped=True,damage=0)
     elif 'Indestructible' not in self.o[c['name']].get('keywords',[]):c.update(zone='graveyard',damage=0,tapped=False)
    else:
     if self.p['cannot_block']:self.restricted.add(ref)
     if not (ref==shield or isinstance(ref,str) and self.typ(self.cards[ref],'Creature') and self.cards[ref]['player']==shield):self.hit(ref,self.p['damage'])
  self.finish('source');self.receipts()
 def block_combat(self,*,expired=False,fresh=False):
  self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.cards['attacker']['tapped']=True;self.emit('finish_attackers');self.emit('begin_blockers')
  blocker='first' if expired or fresh else 'untargeted'
  for ref in self.chosen:
   if ref!=blocker and ref in self.restricted:self.emit('block',ref=ref,other='attacker',value=0)
  self.emit('block',ref=blocker,other='attacker',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');attack_power=self.stats(self.cards['attacker'],'power');block_power=self.stats(self.cards[blocker],'power');self.hit(blocker,0 if self.mode=='prevented_blocks' else attack_power);self.hit('attacker',block_power);self.receipts()
 def after(self):
  m=self.mode
  if m=='new_object':
   self.play('return_spell',target='first');c=self.cards['first'];c.update(zone='hand',damage=0,tapped=False,counters=0,boost=0);self.restricted.discard('first');self.emit('bind_hand_copy',ref='first',player=c['owner'],index=0,value=self.rows[c['name']]['csvid']);self.play('first',destination='battlefield');self.receipts();self.block_combat(fresh=True)
  if m in ('prevented_blocks','expiry'):self.block_combat()
  if m in ('cleanup','expiry'):
   self.emit('cleanup');self.emit('refresh');self.restricted.clear()
   for c in self.cards.values():
    if c['zone']=='battlefield':c['damage']=0
   self.receipts()
  if m=='expiry':
   for seat in (self.foe,self.owner):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
   for c in self.cards.values():
    if c['zone']=='battlefield':c['tapped']=False
   self.emit('turn',player=self.owner,value=0);self.block_combat(expired=True)
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);b=MatrixBoard(name,p,mode,int(seat),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts()
 if b.cast_source():
  cut=len(b.steps);b.apply();b.after()
  if mode=='replay':suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 else:b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+MATRIX_GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct declared full variants required')
 validate_witnesses(o,rows)
 return [pilot_expand(name,cid,d,p,[v],rows,o)[0] if v=='effect_0' and cid!=16386 else matrix_case(name,cid,d,p,v,rows,o) for v in selected]
