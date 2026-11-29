"""Pinned fixed-cost mass damage, driven only by paid spells and real responses."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
from library_search_recipes import wave6_exact as exact
from counted_battlefield_damage_recipes import Game as BaseGame, types

FAMILY='fixed_cost_mass_damage'
PREFIX='FixedCostMassDamageRecipe'
PROFILE=Path(__file__).parent/'data/fixed_cost_mass_damage_wave9_profiles.json'
KINDS={3215:'flying',8690:'main_phase',17414:'non_pirate',11884:'discount',10742:'creature_count',15407:'converge',12550:'target_team',3538:'nonbasic'}
PILOT_IDS=set(KINDS)
KINDS.update({19633:'gates',3689:'lands',14467:'per_player_creatures',3367:'target_team'})
COMMON=('mixed','empty','own_only','enemy_only','unfunded','wrong_color','countered','cleanup','replay','guarded','other_zones')
EXTRA={3215:('ground_only','flyers_only'),8690:('offturn','combat','second_main'),17414:('pirates_only',),11884:('count0','count8','count9','short_red'),10742:('gain_tokens','lose_creature'),15407:('one_color','two_colors','three_colors'),12550:('own_player','walker','own_walker','walker_bounced','player_shroud'),3538:('basics_only','opponent_nonbasic','land_bounced','offturn')}
EXTRA.update({19633:('gate0','gate1','gate2','opponent_gates','gate_bounced'),3689:('basics_only','opponent_lands','land_bounced'),14467:('asymmetric','gain_tokens','lose_creature'),3367:('own_player','walker','own_walker','walker_bounced','player_shroud')})
NEW_WITNESSES={'Azorius Guildgate','Simic Guildgate','Selesnya Guildgate'}
WITNESSES=NEW_WITNESSES|{'Wind Drake','Grizzly Bears','Dazzling Ramparts','Hill Giant','Darksteel Myr','Abbey Gargoyles','Rishadan Airship','Slippery Bogle','Deadly Insect','Jace Beleren','Taiga','Tropical Island','Darksteel Citadel','Forest','Mountain','Island','Counterspell','Boomerang','Raise the Alarm','Soldier','Ivory Mask'}
STATIC={'Wind Drake','Grizzly Bears','Hill Giant','Deadly Insect'}
GAPS=['Sorcery timing rejection at raw UI permission layer and multiplayer. Actual positive sorcery casts remain own main only.','Independent cast-phase versus resolution-phase change for Sulfurous Blast is not fabricated; ordinary opponent-turn/combat/main boundaries are actual.','Terminal damage/duel exits, life-gain/deathtouch damage sources, regeneration and damage-prevention activations require separately calibrated compositions.','Pirate and Basic use pinned real type records and independent damage contrasts, not unknown named properties.']
@lru_cache(None)
def profiles():return __import__('json').loads(PROFILE.read_bytes())
def classify(record,csvid=None):
 from recipes import cost_from_oracle
 pin=profiles()['sources'].get(record.get('name'))
 if not pin or not exact(record,pin['oracle']) or record.get('layout')!='normal' or record.get('type_line') not in ('Instant','Sorcery'):raise ValueError('complete pinned normal mass-damage spell required')
 cid=pin['registry']['csvid']
 if cid not in KINDS or csvid not in (None,cid):raise ValueError('reviewed whole primary required')
 return dict(schema=1,csvid=cid,kind=KINDS[cid],mana=cost_from_oracle(record),instant=record['type_line']=='Instant',clauses=[record['oracle_text']])
def variants(p):return [f'{m}_{who}' for m in COMMON+EXTRA[p['csvid']] for who in (0,1)]
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or d.get('version')!=2 or type(d.get('version')) is not int or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('whole exact mass-damage declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 pins=profiles()
 if set(pins)!={'sources','witnesses'} or set(pins['witnesses'])!=WITNESSES:raise ValueError('exact complete witness set required')
 for group,entries in pins.items():
  for n,pin in entries.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented source/witness changed: '+n)
   if o[n].get('layout')!=('token' if n=='Soldier' else 'normal'):raise ValueError('unsupported witness layout')
   if group=='sources':classify(o[n])

class Board(BaseGame):
 def build(self):
  p,q,m=self.owner,self.foe,self.mode;self.life=[20,20];self.target=q;self.expected_stack=0
  if m not in ('empty','count0','pirates_only','ground_only','flyers_only','basics_only','opponent_nonbasic'):
   if m not in ('enemy_only',):self.add('Wind Drake','own_flyer',p);self.add('Dazzling Ramparts','own_wall',p)
   if m not in ('own_only',):self.add('Grizzly Bears','enemy_bear',q);self.add('Hill Giant','enemy_giant',q)
  if m=='ground_only':self.add('Grizzly Bears','own_bear',p);self.add('Hill Giant','enemy_giant',q)
  if m=='flyers_only':self.add('Wind Drake','own_flyer',p);self.add('Rishadan Airship','enemy_pirate',q)
  if m=='pirates_only':self.add('Rishadan Airship','own_pirate',p);self.add('Rishadan Airship','enemy_pirate',q)
  if self.shape['kind']=='non_pirate' and m not in ('empty','pirates_only'):self.add('Rishadan Airship','own_pirate',p);self.add('Rishadan Airship','enemy_pirate',q)
  if self.shape['kind']=='per_player_creatures' and m=='asymmetric':self.add('Wind Drake','third_enemy',q)
  if self.shape['kind']=='gates' and m!='empty':
   n={'gate0':0,'gate1':1,'gate2':2,'opponent_gates':0,'enemy_only':0}.get(m,2)
   for i,nm in enumerate(('Azorius Guildgate','Simic Guildgate')[:n]):self.add(nm,'gate_'+str(i),p,tapped=True)
   for i,nm in enumerate(('Selesnya Guildgate','Azorius Guildgate')[:2 if m in ('opponent_gates','enemy_only','gate0') else 1]):self.add(nm,'enemy_gate_'+str(i),q,tapped=True)
   self.add('Taiga','not_gate',p,tapped=True)
  if self.shape['kind']=='lands' and m!='empty':
   if m=='own_only':lands=((p,'Forest'),(p,'Taiga'))
   elif m=='enemy_only':lands=((q,'Forest'),(q,'Taiga'))
   elif m=='opponent_lands':lands=((q,'Forest'),(q,'Taiga'),(q,'Mountain'))
   elif m=='basics_only':lands=((p,'Forest'),(p,'Mountain'),(q,'Island'))
   else:lands=((p,'Forest'),(p,'Taiga'),(q,'Mountain'))
   for i,(who,nm) in enumerate(lands):self.add(nm,'land_'+str(i),who,tapped=True)
  if m=='guarded':
   for who in (p,q):
    self.add('Darksteel Myr','indestructible_'+str(who),who);self.add('Abbey Gargoyles','protected_'+str(who),who);self.add('Deadly Insect','shroud_'+str(who),who);self.add('Slippery Bogle','hexproof_'+str(who),who)
  if m in ('count8','count9'):
   for ref in list(self.cards):
    if self.cards[ref]['zone']=='battlefield':del self.cards[ref];self.setup=[c for c in self.setup if c['ref']!=ref]
   for i in range(int(m[5:])):self.add('Grizzly Bears','crowd_'+str(i),p if i%2==0 else q)
  if self.shape['kind']=='nonbasic' and m!='empty':
   if m=='basics_only':lands=((p,'Forest'),(p,'Mountain'),(q,'Island'))
   elif m=='opponent_nonbasic':lands=((p,'Forest'),(q,'Taiga'),(q,'Tropical Island'))
   elif m=='own_only':lands=((p,'Taiga'),(p,'Darksteel Citadel'),(q,'Forest'))
   elif m=='enemy_only':lands=((p,'Forest'),(q,'Taiga'),(q,'Tropical Island'))
   else:lands=((p,'Taiga'),(p,'Darksteel Citadel'),(p,'Forest'),(q,'Tropical Island'),(q,'Mountain'))
   for i,(who,n) in enumerate(lands):self.add(n,'land_'+str(i),who,tapped=True)
  if m=='other_zones':
   for zone in ('hand','graveyard','exile','library'):self.add('Wind Drake','outside_'+zone,p,zone);self.add('Taiga','land_outside_'+zone,q,zone)
  for who in (0,1):
   for i,n in enumerate(('Island','Forest','Mountain')):self.add(n,'library_'+str(who)+'_'+str(i),who,'library')
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m in ('lose_creature','walker_bounced','land_bounced','gate_bounced'):self.add('Boomerang','response',q,'hand')
  if m=='gain_tokens':self.add('Raise the Alarm','response',q,'hand')
  if m in ('walker','own_walker','walker_bounced'):
   self.add('Jace Beleren','walker',p if m=='own_walker' else q,'hand');self.cards['walker']['loyalty']=3;self.target='walker'
  if m=='own_player':self.target=p
  if m=='player_shroud':
   self.add('Ivory Mask','mask0',p);self.add('Ivory Mask','mask1',q)
  self.seen={(c['player'],c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def cost(self):
  result=list(self.shape['mana'])
  if self.shape['kind']=='discount':result[0]=max(0,result[0]-self.creature_count())
  return result
 def creature_count(self):return sum(c['zone']=='battlefield' and 'Creature' in types(self.oracle[c['name']]) for c in self.cards.values())
 def perform_cast(self,ref='source',*,response=False,target=None,pool=None,allowed=True):
  from recipes import cost_from_oracle
  c=self.cards[ref];who=c['player'];due=self.cost() if ref=='source' else cost_from_oracle(self.oracle[c['name']]);pool=list(due if pool is None else pool)
  self.fund(who,pool)
  if allowed and target is not None:
   self.emit('choose_player',player=who,value=target) if type(target) is int else self.emit('choose_target',ref=target,player=who)
  if allowed and who==0 and ref=='source' and self.mode in ('one_color','two_colors','three_colors'):
   for color in range(1,6):
    for _ in range(pool[color]-int(color==4)):self.emit('choose_mana',player=who,color=color)
  self.emit('cast_response' if response else 'cast',ref=ref,value=int(allowed));self.emit('assert_choices_consumed')
  if allowed:
   c['zone']='stack';self.expected_stack+=1;self.pools[who]=[0]*6
  self.emit('assert_stack',value=self.expected_stack);self.observe_mana()
 def resolve(self,*,response=False):
  self.emit('resolve_response' if response else 'resolve');self.emit('refresh');self.expected_stack=0
 def finish_card(self,ref,zone='graveyard'):
  c=self.cards[ref];self.seen.add((c['player'],c['zone'],self.rows[c['name']]['csvid']));c['zone']=zone
 def damage(self,colors):
  k=self.shape['kind'];m=self.mode;p=self.owner;q=self.foe;n=self.creature_count()
  amount={'flying':4,'main_phase':2 if m in ('offturn','combat') else 3,'non_pirate':2,'discount':13,'creature_count':n,'converge':colors,'target_team':1,'nonbasic':0,'gates':sum(c['zone']=='battlefield' and c['player']==p and 'Gate' in self.oracle[c['name']]['type_line'].partition('\u2014')[2].split() for c in self.cards.values()),'lands':0,'per_player_creatures':0}[k]
  if k in ('lands','per_player_creatures'):
   amounts={who:sum(c['zone']=='battlefield' and c['player']==who and ('Land' if k=='lands' else 'Creature') in types(self.oracle[c['name']]) for c in self.cards.values()) for who in (0,1)}
   for who in (0,1):self.life[who]-=amounts[who]
   if k=='lands':return
  if k=='nonbasic':
   for who in (0,1):self.life[who]-=2*sum(c['zone']=='battlefield' and c['player']==who and 'Land' in types(self.oracle[c['name']]) and 'Basic' not in types(self.oracle[c['name']]) for c in self.cards.values())
   return
  if self.shape['csvid']==3367:amount=4
  if k=='main_phase':self.life=[v-amount for v in self.life]
  team=q
  if k=='target_team':
   if type(self.target) is int:self.life[self.target]-=4;team=self.target
   else:
    t=self.cards[self.target];team=t['player'];t['loyalty']=max(0,t['loyalty']-4)
    if not t['loyalty']:t['zone']='graveyard'
  for c in list(self.cards.values()):
   if c['zone']!='battlefield' or 'Creature' not in types(self.oracle[c['name']]):continue
   o=self.oracle[c['name']]
   if k=='flying' and 'Flying' not in o.get('keywords',[]):continue
   if k=='non_pirate' and 'Pirate' in o['type_line'].partition('\u2014')[2].split():continue
   if k=='target_team' and c['player']!=team:continue
   dealt=amounts[c['player']] if k=='per_player_creatures' else amount
   hit=0 if c['name']=='Abbey Gargoyles' and k!='flying' else dealt
   c['damage']+=hit
   if c['damage']>=int(o['toughness']) and c['name']!='Darksteel Myr':c['zone']='gone' if c.get('token') else 'graveyard'
 def receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.expected_stack);self.observe_mana()
  quantities=Counter((c['player'],c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone'] not in ('gone','stack'))
  self.seen|=set(quantities)
  for who in (0,1):
   self.emit('assert_life',player=who,value=self.life[who])
   for z in ('battlefield','hand','graveyard','exile','library'):self.emit('assert_zone',player=who,zone=z,value=sum(n for (p,zone,_),n in quantities.items() if p==who and zone==z))
   for i,c in enumerate(c for c in self.cards.values() if c['player']==who and c['zone']=='library'):self.emit('assert_zone_card',player=who,zone='library',index=i,value=self.rows[c['name']]['csvid'])
  for who,z,cid in sorted(self.seen):
   if z not in ('stack','gone'):self.emit('assert_zone_multiplicity',player=who,zone=z,index=cid,value=quantities[who,z,cid])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   if 'Creature' in types(self.oracle[c['name']]):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=int(self.oracle[c['name']][prop]))
    self.emit('assert_card',ref=ref,property='damage',value=c['damage'])
   if c.get('loyalty') is not None:self.emit('assert_counter',ref=ref,counter_kind='loyalty',value=c['loyalty'])

def one_case(name,cid,d,p,variant,rows,o):
 from recipes import step
 m,suffix=variant.rsplit('_',1);who=int(suffix);b=Board(name,p,m,who,rows,o);e=b.emit
 e('turn',player=who,value=0)
 for actor in (0,1):b.fund(actor,[0]*6)
 if 'walker' in b.cards:
  e('turn',player=b.cards['walker']['player'],value=0);b.perform_cast('walker');b.resolve();b.finish_card('walker','battlefield');e('assert_counter',ref='walker',counter_kind='loyalty',value=3);e('turn',player=who,value=0)
 b.receipts()
 if m=='guarded':
  for actor in (0,1):e('can_target_creature',ref='source',other='shroud_'+str(actor),value=0)
  e('can_target_creature',ref='source',other='hexproof_'+str(b.foe),value=0)
 if m=='offturn':e('advance_turn')
 if m in ('combat','second_main'):
  e('begin_attackers');e('finish_attackers')
  if m=='second_main':e('begin_blockers');e('advance_combat');e('combat_damage');e('resolve');e('end_combat_step',value=0)
 due=b.cost();pool=list(due)
 if m=='unfunded':color=next(c for c,n in enumerate(pool) if n);pool[color]-=1
 if m in ('wrong_color','short_red'):
  color=next(c for c in range(1,6) if pool[c]);pool[2 if color!=2 else 5]+=pool[color];pool[color]=0
 if m=='one_color':pool=[0,0,0,0,3,0]
 if m=='two_colors':pool=[0,0,0,1,2,0]
 if m=='three_colors':pool=[0,0,1,1,1,0]
 allowed=m not in ('unfunded','wrong_color','short_red','player_shroud')
 if m=='player_shroud':e('can_cast',ref='source',value=0)
 else:e('can_cast',ref='source',value=1)
 target=b.target if p['kind']=='target_team' else None
 if m=='player_shroud':b.fund(who,pool)
 else:b.perform_cast(target=target,pool=pool,allowed=allowed)
 if not allowed:b.receipts()
 else:
  cut=len(b.steps)
  e('announce_spell',ref='source')
  canceled=m in ('countered','walker_bounced')
  if 'response' in b.cards:
   target={'lose_creature':'enemy_giant','walker_bounced':'walker','land_bounced':'land_0','gate_bounced':'gate_0'}.get(m)
   b.perform_cast('response',response=True,target=target)
   if m=='lose_creature':b.finish_card('enemy_giant','hand')
   if m=='walker_bounced':b.finish_card('walker','hand')
   if m=='gate_bounced':b.finish_card('gate_0','hand')
   if m=='land_bounced':b.finish_card('land_0','hand')
   if m=='gain_tokens':
    for i in range(2):
     ref='soldier_'+str(i);b.cards[ref]=dict(name='Soldier',player=b.foe,zone='battlefield',tapped=False,damage=0,boost=0,token=True)
   b.finish_card('response');b.resolve(response=True)
  else:b.resolve()
  if not canceled:b.damage(sum(n>0 for n in pool[1:]))
  b.finish_card('source')
  for i in range(2):
   ref='soldier_'+str(i)
   if ref in b.cards and b.cards[ref]['zone']=='battlefield':b.bind(ref,i)
  b.receipts()
  if m=='cleanup':
   e('cleanup')
   for c in b.cards.values():c['damage']=0
   b.receipts()
  if m=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[step('capture')]+suffix+[step('record_state'),step('restore'),step('ai_roundtrip')]+suffix+[step('assert_recorded_state')]
 return dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct reviewed mass-damage variants needed')
 validate_witnesses(o,rows)
 return [one_case(name,cid,d,p,v,rows,o) for v in selected]


