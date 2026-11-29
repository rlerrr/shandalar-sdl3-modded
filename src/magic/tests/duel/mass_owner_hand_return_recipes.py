"""Pinned mass owner-hand return; every effect follows real paid gameplay."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json,re
from library_search_recipes import wave6_exact as exact
FAMILY='mass_owner_hand_return'
PREFIX='MassOwnerHandReturnRecipe'
PROFILE=Path(__file__).parent/'data/mass_owner_hand_return_wave9_profiles.json'
KINDS={5188:'color',13831:'sea',10349:'battle_grave',15802:'island_toughness',15578:'surge',15114:'x_value',9727:'world',11508:'counsel',16594:'nonland'}
BASE=('normal_0','unfunded_0','wrong_color_1','countered_0','replay_0')
EXTRA={5188:('blue_0','green_0','attached_0','tokens_0','foreign_0'),13831:('sea_0','changeling_1','tokens_0','foreign_1','recast_0'),10349:('grave_only_0','foreign_1','attached_0','recast_0'),15802:('zero_islands_0','dual_island_1','toughness_response_0','land_response_0'),15578:('surge_0','surge_normal_0','surge_choice_0','foe_cast_0','prior_countered_0','token_type_0'),15114:('x0_0','x1_0','x4_0','short_blue_1','counters_0','foreign_0'),9727:('keep1_0','keep7_0','white_payment_0','excess_mana_0','opponent_tokens_0'),11508:('empty_grave_1','no_max_0','no_max_1','opponent_limit_0','recast_0'),16594:('attached_0','tokens_1','foreign_0','recast_0','full_budget_0','one_short_1')}
WITNESSES={'Grizzly Bears','Hill Giant','Wind Drake','Dazzling Ramparts','Fervor','Primal Rage','Spellbook','Darksteel Citadel','Forest','Island','Mountain','Tropical Island','Kraken Hatchling','Segovian Leviathan','Lorthos, the Tidemaker','Harbor Serpent','Amoeboid Changeling','Counterspell','Boomerang','Giant Growth','Sol Ring','Raise the Alarm','Soldier','Octopus','Whelming Wave','Holy Strength','Bonesplitter','Arbor Armament','Nameless Inversion','Memnite','Sterling Grove'}
STATIC={'Grizzly Bears','Hill Giant','Wind Drake','Kraken Hatchling','Segovian Leviathan','Memnite','Octopus'}
GAPS=['Unqualified native AI color/X/optional-keep choices are held; exact human menu cases and supported actor mirrors are selected explicitly, never AI strategy knowns.','Worldpurge starts with empty opposing hand; actual opposing tokens can return/cease without an unqualified defender keep menu. Nonempty defender optional keep selection awaits separate calibration.','Sea subtype aliases are absent; exact real exception witnesses and a calibrated actual Whelming Wave contrast observe the Octopus token type.','Worldpurge complex borrowed-Aura, bestow/SBA interactions, text changes and multiplayer remain later compositions.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def price(o,x=0,white=False):
 out=[0]*6
 for symbol in re.findall(r'\{([^}]+)\}',o['mana_cost']):
  if symbol=='X':out[0]+=x
  elif symbol.isdigit():out[0]+=int(symbol)
  elif symbol=='W/U':out[5 if white else 2]+=1
  elif symbol in 'BUGRW':out[{'B':1,'U':2,'G':3,'R':4,'W':5}[symbol]]+=1
  else:raise ValueError('unreviewed actual payment')
 return out
def classify(o,cid=None):
 pin=profiles()['sources'].get(o.get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole exact normal source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source identity mismatch')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],normal_mana=price(o),instant=o['type_line']=='Instant',clauses=[o['oracle_text']])
def variants(p):return list(BASE)+( ['normal_1'] if p['kind'] not in ('color','x_value','world') else [] )+list(EXTRA[p['csvid']])
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('whole pinned return declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented witness/source changed: '+n)
   if o[n].get('layout')!=('token' if n in ('Soldier','Octopus') else 'normal'):raise ValueError('witness layout changed')
   if group=='sources':classify(o[n])
class Board:
 def __init__(self,name,p,mode,owner,rows,o):
  self.name,self.p,self.mode,self.owner,self.foe,self.rows,self.o=name,p,mode,owner,1-owner,rows,o
  self.setup=[];self.steps=[];self.cards={};self.pools=[[0]*6,[0]*6];self.life=[20,20];self.stack=0;self.active=owner;self.seen=set();self.shuffled=[0,0];self.unordered=set();self.flex=set();self.surge=False;self.x={'x0':0,'x1':1,'x4':4,'counters':0}.get(mode,2);self.color={'blue':2,'green':3,'tokens':5,'attached':5}.get(mode,4)
  self.add(name,'source',owner,'hand');self.build()
 def emit(self,op,**v):self.steps.append(dict(op=op,**v))
 def add(self,n,ref,pl,z='battlefield',*,tapped=False,foreign=False):
  entry=dict(name=n,ref=ref,player=pl,zone=z);state=[]
  if tapped:state.append('tapped')
  if foreign:state.append('opponent_owned')
  if state:entry['state']=state
  self.setup.append(entry);o=self.o[n];self.cards[ref]=dict(name=n,player=pl,owner=1-pl if foreign else pl,zone=z,tapped=tapped,damage=0,counters=0,boost=0,attached=None,token=False,power=int(o.get('power','0')) if str(o.get('power','0')).isdigit() else 0,toughness=int(o.get('toughness','0')) if str(o.get('toughness','0')).isdigit() else 0)
 def typ(self,c,t):return t in c.get('printed_types',self.o[c['name']]['type_line'].partition('\u2014')[0].split())
 def stats(self,c,prop):
  n=c[prop]+c['counters']+c['boost']
  for a in self.cards.values():
   if a['zone']=='battlefield' and a['attached'] and self.cards[a['attached']] is c:n+=({'Holy Strength':(1,2),'Bonesplitter':(2,0)}.get(a['name'],(0,0)))[prop=='toughness']
  return n
 def build(self):
  p,q,m,k=self.owner,self.foe,self.mode,self.p['kind']
  if k=='world':
   if m!='empty':
    for n,r in [('Grizzly Bears','first'),('Wind Drake','flyer'),('Primal Rage','enchantment'),('Spellbook','artifact'),('Forest','forest'),('Island','island')]:self.add(n,r,p,tapped=n in ('Forest','Island'))
    for i,n in enumerate(('Mountain','Grizzly Bears','Hill Giant','Forest','Island')):self.add(n,'hand_'+str(i),p,'hand')
  elif k=='counsel':
   self.add('Grizzly Bears','first',p);self.add('Hill Giant','enemy',q);self.add('Forest','forest',p,tapped=True)
   for i in range(2):self.add('Island','hand_'+str(i),p,'hand')
   if m not in ('empty','empty_grave'):
    for i,n in enumerate(('Grizzly Bears','Grizzly Bears','Grizzly Bears','Grizzly Bears','Forest','Forest','Giant Growth','Spellbook')):self.add(n,'grave_'+str(i),p,'graveyard')
   self.add('Grizzly Bears','foe_grave',q,'graveyard')
   if m=='opponent_limit':
    # Only this failing hand-cap control reaches production discard via real AI turns.
    # No lands, castable free spells, or battlefield creatures can confound its receipts.
    for ref in ('first','enemy','forest'):del self.cards[ref]
    self.setup=[c for c in self.setup if c['ref'] not in ('first','enemy','forest')]
    for c in self.setup:
     if c['ref'].startswith(('hand_','grave_')):c['name']='Grizzly Bears';self.cards[c['ref']]['name']='Grizzly Bears'
    for i in range(10):self.add('Grizzly Bears','foe_hand_'+str(i),q,'hand')
  elif m!='empty':
   self.add('Wind Drake' if m=='recast' else 'Grizzly Bears','first',p,foreign=m=='foreign');self.add('Grizzly Bears' if m=='recast' else 'Wind Drake','flyer',p);self.add('Hill Giant','enemy',q);self.add('Primal Rage','enchantment',q);self.add('Spellbook','artifact',p)
   if m!='recast':self.add('Fervor','fervor',p)
   self.add('Forest','forest',p,tapped=True);self.add('Island','island',q,tapped=True);self.add('Darksteel Citadel','artifact_land',q,tapped=True)
   if k=='island_toughness':
    if m!='zero_islands':
     for i in range(2):self.add('Tropical Island' if m=='dual_island' and i==0 else 'Island','own_island_'+str(i),p,tapped=True)
    self.add('Dazzling Ramparts','wall',q)
   if k=='sea' and m=='sea':
    for i,n in enumerate(('Kraken Hatchling','Segovian Leviathan','Lorthos, the Tidemaker','Harbor Serpent')):self.add(n,'sea_'+str(i),p if i%2==0 else q)
   if k=='sea' and m=='changeling':self.add('Amoeboid Changeling','changeling',q)
   if k=='color' and m=='green':self.add('Sterling Grove','multicolor',p)
   if k=='x_value' and m in ('x0','counters'):self.add('Memnite','zero_creature',p)
  if k=='battle_grave':
   for pl in (p,q):
    for i,n in enumerate(('Grizzly Bears','Hill Giant','Forest','Nameless Inversion')):self.add(n,'grave_'+str(pl)+'_'+str(i),pl,'graveyard')
   if m=='grave_only':
    for r in list(self.cards):
     if self.cards[r]['zone']=='battlefield' and self.typ(self.cards[r],'Creature'):del self.cards[r];self.setup=[c for c in self.setup if c['ref']!=r]
  for pl in (0,1):
   for i in range(3):self.add('Grizzly Bears' if k=='counsel' and m=='opponent_limit' else 'Island','library_'+str(pl)+'_'+str(i),pl,'library')
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m=='toughness_response':self.add('Giant Growth','response',p,'hand')
  if m=='land_response':self.add('Boomerang','response',q,'hand')
  if m=='tokens' or m=='opponent_tokens':self.add('Raise the Alarm','tokens_spell',q if m=='opponent_tokens' else p,'hand')
  if m=='attached':self.add('Holy Strength','aura',q,'hand');self.add('Bonesplitter','equipment',p,'hand')
  if k=='surge' and m in ('surge','surge_normal','surge_choice','foe_cast','prior_countered','token_type'):
   self.add('Giant Growth' if m=='foe_cast' else 'Sol Ring','prelude',q if m=='foe_cast' else p,'hand')
   if m=='prior_countered':self.add('Counterspell','prelude_counter',q,'hand')
  if m in ('recast','counters') and k!='counsel':self.add('Arbor Armament','counter_spell',p,'hand')
  if m=='token_type':self.add('Lorthos, the Tidemaker','real_octopus',p,'hand');self.add('Grizzly Bears','check_creature',p,'hand');self.add('Whelming Wave','type_wave',p,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def zone_player(self,c):return c['player'] if c['zone'] in ('battlefield','stack') else c['owner']
 def fund(self,pl,pool):
  self.pools[pl]=list(pool)
  for i,n in enumerate(pool):self.emit('set_mana',player=pl,color=i,value=n)
  self.emit('refresh')
 def money(self):
  for pl in (0,1):
   if pl in self.flex:self.emit('assert_mana_total',player=pl,value=sum(self.pools[pl]));continue
   for i,n in enumerate(self.pools[pl]):self.emit('assert_mana',player=pl,color=i,value=n)
 def source_price(self):
  if self.p['kind']=='surge' and self.surge and self.mode!='surge_normal':return [3,0,2,0,0,0]
  due=price(self.o[self.name],self.x,white=self.mode=='white_payment')
  if self.p['kind']=='nonland':due[0]-=1  # Exactly one actual opponent; printed Undaunted.
  return due
 def cast(self,ref,*,target=None,response=False,pool=None,due=None,allowed=True):
  c=self.cards[ref];pl=c['player'];due=list(due if due is not None else self.source_price() if ref=='source' else price(self.o[c['name']]));pool=list(due if pool is None else pool);self.fund(pl,pool)
  if allowed:
   if target:self.emit('choose_target',player=pl,ref=target)
   if ref=='source' and self.p['kind']=='x_value':self.emit('choose_x',player=pl,value=self.x)
   if ref=='source' and self.p['kind']=='surge' and self.surge and self.mode!='prior_countered':self.emit('choose_dialog',player=pl,value=int(self.mode=='surge_normal'))
  self.emit('cast_response' if response else 'cast',ref=ref,value=int(allowed));self.emit('assert_choices_consumed')
  if allowed:c['zone']='stack';self.stack+=1;self.pools[pl]=[a-b for a,b in zip(pool,due)]
  self.emit('assert_stack',value=self.stack);self.money()
 def settle(self,response=False):self.emit('resolve_response' if response else 'resolve');self.emit('refresh');self.stack=0
 def finish(self,ref,z='graveyard'):self.cards[ref]['zone']=z
 def advance(self):self.emit('advance_turn');self.active=1-self.active
 def play(self,ref,*,target=None,destination='graveyard'):
  self.cast(ref,target=target);self.emit('announce_spell',ref=ref);self.settle();self.finish(ref,destination)
 def add_soldiers(self,pl):
  for i in range(2):
   r='soldier_'+str(i);self.cards[r]=dict(name='Soldier',player=pl,owner=pl,zone='battlefield',tapped=False,damage=0,counters=0,boost=0,attached=None,token=True,power=1,toughness=1,printed_types=['Creature']);self.emit('bind_permanent_copy',ref=r,player=pl,index=i,value=self.rows['Soldier']['csvid'])
 def prepare(self):
  m,k=self.mode,self.p['kind'];p=self.owner
  if 'aura' in self.cards:
   self.advance();self.play('aura',target='first',destination='battlefield');self.cards['aura']['attached']='first';self.advance();self.play('equipment',destination='battlefield');self.fund(p,[1,0,0,0,0,0]);self.emit('choose_target',player=p,ref='first');self.emit('activate',ref='equipment',value=1);self.stack=1;self.pools[p]=[0]*6;self.emit('assert_stack',value=1);self.settle();self.cards['equipment']['attached']='first'
  if 'tokens_spell' in self.cards:
   actor=self.cards['tokens_spell']['player']
   if actor!=self.active:self.advance()
   self.play('tokens_spell');self.add_soldiers(actor)
   if self.active!=p:self.advance()
  if 'counter_spell' in self.cards:
   target='zero_creature' if m=='counters' else 'first';self.play('counter_spell',target=target);self.cards[target]['counters']+=1
  if 'prelude' in self.cards:
   if m=='foe_cast':self.play('prelude',target='enemy');self.cards['enemy']['boost']+=3
   else:
    self.cast('prelude');self.emit('announce_spell',ref='prelude')
    if m=='prior_countered':self.cast('prelude_counter',response=True);self.settle(response=True);self.finish('prelude');self.finish('prelude_counter')
    else:self.settle();self.finish('prelude','battlefield')
    self.surge=True

 def is_sea(self,c):return bool(set(('Kraken','Leviathan','Octopus','Serpent'))&set(self.o[c['name']]['type_line'].partition('\u2014')[2].split())) or 'Changeling' in self.o[c['name']].get('keywords',[])
 def eligible(self,ref,c,kind=None):
  k=kind or self.p['kind']
  if c['zone']!='battlefield':return False
  if k=='color':return 'BUGRW'[self.color-1] in self.o[c['name']]['colors']
  if k=='sea':return self.typ(c,'Creature') and not self.is_sea(c) and c['name']!='Octopus'
  if k=='battle_grave':return self.typ(c,'Creature')
  if k=='island_toughness':
   n=sum(x['zone']=='battlefield' and x['player']==self.owner and self.typ(x,'Land') and 'Island' in self.o[x['name']]['type_line'].partition('\u2014')[2].split() for x in self.cards.values())
   return self.typ(c,'Creature') and self.stats(c,'toughness')<=n
  if k in ('surge','x_value','nonland'):return not self.typ(c,'Land') and (k!='x_value' or int(self.o[c['name']]['cmc'])<=self.x)
  if k=='world':return True
  return False
 def return_selected(self,kind=None):
  selected=[ref for ref,c in self.cards.items() if self.eligible(ref,c,kind)]
  for ref in selected:
   c=self.cards[ref];c['zone']='gone' if c['token'] else 'hand';c['counters']=0;c['boost']=0;c['damage']=0;c['attached']=None
  for c in self.cards.values():
   if c['zone']=='battlefield' and c['attached'] and self.cards[c['attached']]['zone']!='battlefield':
    if 'Aura' in self.o[c['name']]['type_line']:c['zone']='graveyard'
    c['attached']=None
 def queue_effect(self):
  if self.p['kind']=='color':self.emit('choose_color',player=self.owner,value=self.color)
  if self.p['kind']=='world':
   n=7 if self.mode=='keep7' else 1 if self.mode=='keep1' else 0;future=[r for r,c in self.cards.items() if c['owner']==self.owner and not c['token'] and (c['zone']=='hand' or self.eligible(r,c))]
   self.kept=future[:n]
   for ref in self.kept:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.cards[ref]['name']]['csvid'])
   if n<7:self.emit('choose_optional_zone',player=self.owner,value=self.rows['Darksteel Citadel']['csvid'])
 def apply(self):
  k=self.p['kind'];p=self.owner
  if k=='counsel':
   for c in self.cards.values():
    if c['owner']==p and c['zone']=='graveyard':c['zone']='hand'
  else:self.return_selected()
  if k=='battle_grave':
   for c in self.cards.values():
    if c['zone']=='graveyard' and self.typ(c,'Creature'):c['zone']='hand'
  if k=='surge' and self.surge and self.mode!='surge_normal':
   self.cards['octopus']=dict(name='Octopus',player=p,owner=p,zone='battlefield',tapped=False,damage=0,counters=0,boost=0,attached=None,token=True,power=8,toughness=8,printed_types=['Creature']);self.emit('bind_permanent',ref='octopus',player=p,value=self.rows['Octopus']['csvid'])
  if k=='world':
   for ref,c in self.cards.items():
    if c['zone']=='hand' and ref not in self.kept:c['zone']='library'
   self.pools=[[0]*6,[0]*6];self.flex.clear();self.shuffled=[1,1];self.unordered={0,1}
 def receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money()
  counts=Counter((self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone'] not in ('stack','gone'));self.seen|=set(counts)
  for pl in (0,1):
   self.emit('assert_life',player=pl,value=self.life[pl])
   for z in ('battlefield','hand','graveyard','exile','library'):self.emit('assert_zone',player=pl,zone=z,value=sum(n for (who,zone,_),n in counts.items() if who==pl and zone==z))
   if pl not in self.unordered:
    for i,c in enumerate(c for c in self.cards.values() if c['owner']==pl and c['zone']=='library'):self.emit('assert_zone_card',player=pl,zone='library',index=i,value=self.rows[c['name']]['csvid'])
   if self.p['kind']=='world':self.emit('assert_shuffle_count',player=pl,value=self.shuffled[pl])
  for pl,z,cid in sorted(self.seen):
   if z not in ('stack','gone'):self.emit('assert_zone_multiplicity',player=pl,zone=z,index=cid,value=counts[pl,z,cid])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   if self.typ(c,'Creature'):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.stats(c,prop))
    self.emit('assert_card',ref=ref,property='plus1_counters',value=c['counters']);self.emit('assert_card',ref=ref,property='damage',value=c['damage'])
   if c['token']:
    for prop,n in [('token',1),('color',4 if c['name']=='Octopus' else 32)]+([('subtype_Soldier',1)] if c['name']=='Soldier' else []):self.emit('assert_matching_permanents',player=c['player'],index=self.rows[c['name']]['csvid'],property=prop,value=n)
 def recast(self):
  old='grave_0' if self.p['kind']=='counsel' else 'first';c=self.cards.pop(old);self.cards['recast']=c;self.emit('bind_hand_copy',ref='recast',player=c['owner'],index=0,value=self.rows[c['name']]['csvid']);self.cast('recast');self.emit('announce_spell',ref='recast');self.settle();c['zone']='battlefield';c['player']=c['owner'];self.emit('assert_card',ref='recast',property='plus1_counters',value=0);self.emit('begin_attackers');self.emit('attack',ref='recast',value=0);self.receipts()

def one_case(name,cid,d,p,v,rows,o):
 m,s=v.rsplit('_',1);owner=int(s);b=Board(name,p,m,owner,rows,o);e=b.emit;k=p['kind'];e('turn',player=owner,value=0)
 for pl in (0,1):b.fund(pl,[0]*6)
 b.prepare();b.receipts()
 denied=m in ('unfunded','wrong_color','short_blue','one_short');due=b.source_price();pool=list(due)
 if m in ('unfunded','short_blue'):pool=[0]*6 if k!='x_value' else [0,0,1,0,0,0]
 if m=='wrong_color':
  color=next(i for i in range(1,6) if pool[i]);pool[4 if color!=4 else 2]+=pool[color];pool[color]=0
 if m=='surge_choice':pool=[4,0,2,0,0,0]
 if m=='full_budget':pool[0]+=1
 if m=='one_short':pool[0]-=1
 if m=='excess_mana':pool[1]+=2;b.flex.add(owner);b.fund(b.foe,[0,0,0,3,0,0])
 e('require_can_cast',ref='source',value=1)
 b.cast('source',pool=pool,due=due,allowed=not denied)
 if not denied:
  cut=len(b.steps);e('announce_spell',ref='source')
  if m=='countered':b.cast('response',response=True);b.settle(response=True);b.finish('response');b.finish('source')
  elif m in ('toughness_response','land_response'):
   target='first' if m=='toughness_response' else 'own_island_0';b.cast('response',target=target,response=True)
   if m=='toughness_response':b.cards['first']['boost']+=3
   else:b.cards[target]['zone']='hand'
   b.settle(response=True);b.finish('response');b.apply();b.finish('source')
  else:b.queue_effect();b.settle();b.apply();b.finish('source','exile' if k=='counsel' else 'graveyard')
  b.receipts()
  if m=='recast':b.recast()
  if m=='token_type':
   b.play('real_octopus',destination='battlefield');b.emit('bind_hand_copy',ref='check_creature',player=owner,index=0,value=rows['Grizzly Bears']['csvid']);b.play('check_creature',destination='battlefield');b.play('type_wave');b.return_selected('sea');b.receipts()
  if k=='counsel' and m in ('no_max','opponent_limit'):
   e('discard_policy',value=1);e('cleanup');b.receipts()
   if m=='opponent_limit':
    e('ai_turns',value=2)
    # run_duel_turn draws one real card per seat and reaches production discard.
    for pl in (0,1):b.cards['library_'+str(pl)+'_0']['zone']='hand'
    for i in range(4):b.cards['foe_hand_'+str(i)]['zone']='graveyard'
    b.receipts()
   else:b.advance();b.advance();e('cleanup');b.receipts()
  if m=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 else:b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct supported mass-return cases required')
 validate_witnesses(o,rows)
 return [one_case(name,cid,d,p,v,rows,o) for v in selected]
