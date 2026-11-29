"""Whole pinned graveyard/library shuffles through paid spells and genuine mill triggers."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='graveyard_library_shuffle_spells';PREFIX='GraveyardLibraryShuffleSpellsRecipe'
PROFILE=Path(__file__).parent/'data/graveyard_library_shuffle_spells_wave9_profiles.json'
KINDS={5802:'subset',2979:'blessing',7903:'both',12134:'life',3022:'exile',5978:'exchange'}
PILOT_IDS=(5802,2979,7903,12134,3022,5978)
FOLLOWER_KINDS={6233:'target_all',14950:'target_draw',19579:'target_draw'}
KINDS.update(FOLLOWER_KINDS)
CONTROLS={cid:'effect_0' for cid in KINDS};CONTROLS[2979]='mill_0'
BASE=('effect_0','effect_1','unfunded_0','wrong_color_1','countered_0','replay_0')
EXTRA={5802:('zero_0','one_0','self_0','grave_removed_0'),2979:('empty_0','zero_0','self_0','mill_0','mill_1','discard_0','discard_1','grave_removed_0'),7903:('empty_0','owner_empty_1','duplicates_0','offturn_0'),12134:('empty_0','many_0','duplicates_1'),3022:('one_0','duplicates_0','empty_library_0'),5978:('empty_library_0','empty_grave_0','empty_0','duplicates_0')}
WITNESSES={'Grizzly Bears','Hill Giant','Forest','Island','Mountain','Plains','Nameless Inversion','Counterspell',"Tormod's Crypt",'Tome Scour','Mind Rot'}
STATIC={'Grizzly Bears','Hill Giant'}
GAPS=['Generic off-turn Sorcery rejection is held: direct cast mode0 bypasses timing. All successful Sorcery actions select an actual legal main turn.','Paradigm empty-original-grave intention is preserved as an unexecuted safety probe: source helper dereferences selected0 despite an empty grave. No weaker expectation or source-only known is substituted.','Exact random postshuffle order and statistical uniformity are not claimed. Exact multisets/counts and homogeneous self-shuffle draw endpoints avoid fitting RNG outcomes.','Morality atomic-exchange versus reactive mill-card composition is a separate external-trigger discriminator; initial exchange boards avoid reshuffle cards inside the old library.','No AI optional-choice preference, unconsumed input or observer sentinel can become a rules known; root qualifies actual independent game-state captures.']
WITNESSES.add('Gilded Light')
FOLLOWER_EXTRA=('empty_0','self_0','duplicates_1','grave_removed_0','player_shroud_0','player_shroud_1')
FOLLOWER_GAPS=['Target-player-only source countered by a real Gilded Light response must perform no instruction, including cantrip draw; this differs from calibrated partial grave-target invalidity with a still-legal player.','Clear the Mind shares Learn source callback but retains its own2U Sorcery cost and timing; no inherited3U/Instant metadata.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole pinned normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],normal_mana=price(o),instant=o['type_line']=='Instant',clauses=[o['oracle_text']])
def variants(p):return list(BASE)+(list(FOLLOWER_EXTRA)+(['offturn_0'] if p['instant'] else []) if p['csvid'] in FOLLOWER_KINDS else list(EXTRA[p['csvid']]))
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
   if o[n].get('layout')!='normal':raise ValueError('normal record required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def build(self):
  p,q,k,m=self.owner,self.foe,self.p['kind'],self.mode;self.target=p if m=='self' else q;self.chosen=[]
  self.add('Grizzly Bears','own_creature',p);self.add('Hill Giant','enemy',q)
  if m=='mill':self.setup[0]['zone']='library';self.cards['source']['zone']='library'
  if m=='mill':self.add('Tome Scour','mill_spell',p,'hand')
  if m=='discard':self.add('Mind Rot','discard_spell',q,'hand');self.add('Forest','discard_card',p,'hand')
  for pl in (p,q):
   names=['Forest']*3 if m in ('self','duplicates') else ['Plains','Mountain','Island']
   if m=='mill' and pl==p:names=['Forest','Mountain','Plains','Island','Forest']
   if m in ('empty_library','empty') and k in ('exile','exchange') and pl==p:names=[]
   for i,n in enumerate(names):self.add(n,f'l{pl}_{i}',pl,'library')
  for pl in (p,q):
   names=['Grizzly Bears','Forest','Nameless Inversion']
   if k in ('subset','blessing') and pl==self.target:names=['Grizzly Bears','Hill Giant','Forest','Nameless Inversion']
   if m=='self' and pl==p:names=['Forest','Forest']
   if m=='duplicates':names=['Forest','Forest','Grizzly Bears']
   if m=='one' and pl==p:names=['Nameless Inversion']
   if m=='many' and pl==p:names=['Forest','Forest','Nameless Inversion','Grizzly Bears','Hill Giant']
   if m=='empty' or m=='owner_empty' and pl==p or m=='empty_grave' and pl==p:names=[]
   if m=='empty_library' and k in ('exile','exchange') and pl==p:names=['Grizzly Bears','Nameless Inversion']
   for i,n in enumerate(names):self.add(n,f'g{pl}_{i}',pl,'graveyard')
  if k in ('subset','blessing'):
   refs=[r for r,c in self.cards.items() if c['owner']==self.target and c['zone']=='graveyard'];maximum=4 if k=='subset' else 3
   self.chosen=[] if m=='zero' else refs[:1] if m=='one' else refs[:maximum]
   if m=='empty':
    for r in refs:self.cards.pop(r);self.setup=[s for s in self.setup if s['ref']!=r]
    self.chosen=[]
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m=='grave_removed':self.add("Tormod's Crypt",'crypt',q)
  if m=='player_shroud':self.add('Gilded Light','protection',q,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def prechoices(self):
  if self.p['kind'] in ('target_all','target_draw'):
   self.emit('choose_player',player=self.owner,value=self.target);return
  if self.p['kind'] not in ('subset','blessing'):return
  p=self.owner;self.emit('choose_player',player=p,value=self.target)
  total=sum(c['zone']=='graveyard' and c['owner']==self.target for c in self.cards.values());maximum=4 if self.p['kind']=='subset' else 3
  for ref in self.chosen:self.emit('choose_zone_card',player=p,value=self.rows[self.cards[ref]['name']]['csvid'])
  if len(self.chosen)<min(total,maximum):self.emit('choose_optional_zone',player=p,value=self.rows['Forest']['csvid'])
 def shuffle_owner(self,pl,refs=None):
  selected=refs if refs is not None else [r for r,c in self.cards.items() if c['owner']==pl and c['zone']=='graveyard']
  for r in selected:
   if self.cards[r]['zone']=='graveyard':self.cards[r]['zone']='library'
  self.shuffled[pl]+=1;self.unordered.add(pl)
 def apply_effect(self):
  p,k,m=self.owner,self.p['kind'],self.mode
  if k in ('subset','blessing'):
   self.shuffle_owner(self.target,self.chosen)
   if k=='blessing':
    # Foe-target draw keeps our top known; self-target is homogeneous Forest.
    ref=next(r for r,c in self.cards.items() if c['owner']==p and c['zone']=='library');self.cards[ref]['zone']='hand'
  elif k=='both':
   for pl in (p,self.foe):self.shuffle_owner(pl)
  elif k=='life':
   self.life[p]+=2*sum(c['owner']==p and c['zone']=='graveyard' for c in self.cards.values());self.shuffle_owner(p)
  elif k=='exile':
   for c in self.cards.values():
    if c['owner']==p and c['zone']=='library':c['zone']='exile'
   self.shuffle_owner(p)
  elif k in ('target_all','target_draw'):
   if m!='player_shroud':
    self.shuffle_owner(self.target)
    if k=='target_draw':
     ref=next(r for r,c in self.cards.items() if c['owner']==p and c['zone']=='library');self.cards[ref]['zone']='hand'
  elif k=='exchange':
   for c in self.cards.values():
    if c['owner']==p and c['zone'] in ('library','graveyard'):c['zone']='graveyard' if c['zone']=='library' else 'library'
   self.shuffled[p]+=1;self.unordered.add(p)
  self.finish('source')
 def receipts(self):
  super().receipts()
  for pl in (0,1):self.emit('assert_shuffle_count',player=pl,value=self.shuffled[pl])
 def mill_or_discard(self):
  p,q,m=self.owner,self.foe,self.mode
  if m=='mill':
   self.fund(p,price(self.o['Tome Scour']));self.emit('choose_player',player=p,value=p);self.emit('cast',ref='mill_spell',value=1);self.emit('assert_choices_consumed');self.cards['mill_spell']['zone']='stack';self.pools[p]=[0]*6;self.stack=1;self.emit('assert_stack',value=1);self.money();self.emit('announce_spell',ref='mill_spell')
   if p==0:self.emit('choose_dialog',player=p,value=0)  # actual measured reveals: information acknowledgement
   self.settle()
   # The triggered ability resolves after the milling spell finishes: its grave card also shuffles.
   self.cards['mill_spell']['zone']='graveyard'
   for c in self.cards.values():
    if c['owner']==p and c['zone']=='library':c['zone']='graveyard'
   self.shuffle_owner(p);self.receipts()
  else:
   self.emit('turn',player=q,value=0);self.active=q;self.fund(q,price(self.o['Mind Rot']));self.emit('choose_player',player=q,value=p);self.emit('cast',ref='discard_spell',value=1);self.emit('assert_choices_consumed');self.cards['discard_spell']['zone']='stack';self.pools[q]=[0]*6;self.stack=1;self.emit('assert_stack',value=1);self.money();self.emit('announce_spell',ref='discard_spell');self.emit('discard_policy',value=1);self.settle();self.finish('discard_spell');self.finish('source');self.finish('discard_card');self.receipts()
def one_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);owner=int(seat);b=Board(name,p,mode,owner,rows,o);e=b.emit;e('turn',player=owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6)
 if mode in ('mill','discard'):b.mill_or_discard()
 else:
  if mode=='offturn':e('turn',player=b.foe,value=0);b.active=b.foe
  due=b.source_price();pool=list(due);denied=mode in ('unfunded','wrong_color')
  if mode=='unfunded':pool=[0]*6
  if mode=='wrong_color':
   for i in range(1,6):
    if pool[i]:pool[0]+=pool[i];pool[i]=0
  b.fund(owner,pool)
  if not denied:b.prechoices()
  e('cast',ref='source',value=int(not denied));e('assert_choices_consumed')
  if not denied:
   e('require_card',ref='source',property='in_hand',value=0);b.cards['source']['zone']='stack';b.stack=1;b.pools[owner]=[a-z for a,z in zip(pool,due)];e('assert_stack',value=1);b.money();cut=len(b.steps);e('announce_spell',ref='source')
   if mode=='countered':b.cast('response',response=True);b.settle(response=True);b.finish('response');b.finish('source')
   else:
    if mode=='player_shroud':
     b.cast('protection',response=True);b.finish('protection');b.settle(response=True)
    elif mode=='grave_removed':
     e('choose_player',player=b.foe,value=b.target);e('activate_response',ref='crypt',value=1);b.cards['crypt']['zone']='graveyard';b.stack=2;e('assert_choices_consumed');e('assert_stack',value=2)
     for c in b.cards.values():
      if c['owner']==b.target and c['zone']=='graveyard':c['zone']='exile'
     b.settle(response=True)
    else:b.settle()
    b.apply_effect()
   b.receipts()
   if mode=='replay':
    suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
  else:b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+(FOLLOWER_GAPS if cid in FOLLOWER_KINDS else [])))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct supported variants required')
 validate_witnesses(o,rows)
 return [one_case(name,cid,d,p,v,rows,o) for v in selected]
