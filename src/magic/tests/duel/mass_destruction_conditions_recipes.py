"""Whole-Oracle typed destruction, paid actions and owner-aware aftermath."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
from library_search_recipes import wave6_exact as exact
from counted_battlefield_damage_recipes import types
FAMILY='mass_destruction_conditions'
PREFIX='MassDestructionConditionsRecipe'
PROFILE=Path(__file__).parent/'data/mass_destruction_conditions_wave9_profiles.json'
KINDS={4806:'untapped_land',3719:'modal_land_creature',14267:'attachments',14459:'power_threshold',5097:'flash_two',17157:'nonland_threshold',5163:'typed_discard',11500:'destroy_token'}
PILOT_IDS=set(KINDS)
KINDS.update({3141:'tribal',1918:'enchantment_modes',16632:'undaunted',5184:'number_discard'})
COMMON=('effect','empty','unfunded','wrong_color','countered','guarded','foreign_owner','replay')
EXTRA={4806:('untapped','enemy_untapped','land_bounced'),3719:('lands','lands_land_creature','no_regen'),14267:('attached','host_indestructible','land_aura','unattached'),14459:('power_up','target_bounced','target_hexproof','strict_equal'),5097:('offturn','response','short_extra','no_regen'),17157:('threshold9','threshold10','threshold11','count_other_zones'),5163:('self_player','type_giant','hand_only','kindred_noncreature','player_shroud','changeling'),11500:('token_identity','one_destroyed','zero_destroyed')}
EXTRA.update({3141:('type_giant','changeling','other_zones'),1918:('nonwhite','all_auras','nonwhite_auras','foreign_enchantment'),16632:('short_discount','regenerate'),5184:('number0','number4','number3','self_player','player_shroud')})
STATIC={'Memnite','Grizzly Bears','Hill Giant','Deadly Insect'}
WITNESSES={'Sterling Grove','Memnite','Seat of the Synod','Sol Ring','Grizzly Bears','Hill Giant','Dazzling Ramparts','Deadly Insect','Darksteel Myr','Primal Rage','Fervor','Spellbook','Darksteel Relic','Darksteel Citadel','Forest','Mountain','Island','Jace Beleren','Holy Strength','Bonesplitter','Wild Growth','Drudge Skeletons','Black Knight','Slippery Bogle','Counterspell','Boomerang','Giant Growth',"Ranger's Guile",'Ivory Mask','Horror','Maze of Ith','Dryad Arbor','Demystify','Nameless Inversion','Amoeboid Changeling'}
GAPS=['Native AI type/mode choices for Catastrophe and Tsabo are not compelled by Oracle; positive source-seat1 modes remain held until an actually selectable native menu is calibrated. Denied and countered casts cover that seat.','Public reveal_target_player_hand returns immediately in headless mode; exact matching discard and retained identities are observed, not an independent hand-view widget.','Preemptive regeneration shield action is not assumed. No-regeneration controls give a genuine regenerator available black mana and preserve the expected death/unspent resource; no unoffered regeneration hint.','Multiplayer, arbitrary continuous type/color changes and complex death-trigger chains remain outside this duel pilot.']
FOLLOWER_GAPS=['Extinction, Essence Filter and Void positive native AI mode/type/number choices are held until an actually selectable legal response is calibrated; denial/countered source1 remain covered.','Undaunted is exactly one opponent in this duel. Ordinary regeneration uses the real destruction window, not a preemptive shield or counter setter.']
@lru_cache(None)
def profiles():return __import__('json').loads(PROFILE.read_bytes())
def classify(o,cid=None):
 from recipes import cost_from_oracle
 p=profiles()['sources'].get(o.get('name'))
 if not p or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('whole pinned destruction primary required')
 c=p['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('unsupported primary')
 p=dict(schema=1,csvid=c,kind=KINDS[c],mana=cost_from_oracle(o),instant=o['type_line']=='Instant',clauses=[o['oracle_text']])
 if c==11500:p['created_token']=dict(types=['Artifact','Creature'],subtypes=['Phyrexian','Horror'],colors=[],power='destroyed_count',toughness='destroyed_count')
 return p
def variants(p):
 out=[]
 for mode in COMMON+EXTRA[p['csvid']]:
  for who in (0,1):
   if p['csvid'] in (3719,5163,3141,1918,5184) and who==1 and mode not in ('unfunded','wrong_color','countered'):continue
   out.append(f'{mode}_{who}')
 return out
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('exact whole Oracle declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete pinned sources and witnesses required')
 for group,pins in data.items():
  for n,p in pins.items():
   r=rows.get(n,{})
   if not exact(o.get(n),p['oracle']) or not exact(r,p['registry']) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('implemented source/witness changed: '+n)
   if o[n].get('layout')!=('token' if n=='Horror' else 'normal'):raise ValueError('normal/token witness boundary')
   if group=='sources':classify(o[n])
class Board:
 def __init__(self,name,p,mode,owner,rows,o):
  self.name,self.p,self.mode,self.owner,self.foe,self.rows,self.o=name,p,mode,owner,1-owner,rows,o
  self.setup=[];self.steps=[];self.cards={};self.pools=[[0]*6,[0]*6];self.life=[20,20];self.stack=0;self.active=owner;self.target='first';self.seen=set();self.token_size=None
  self.add(name,'source',owner,'hand');self.build()
 def emit(self,op,**v):self.steps.append(dict(op=op,**v))
 def add(self,n,ref,who,z='battlefield',*,tapped=False,foreign=False):
  entry=dict(name=n,ref=ref,player=who,zone=z);state=[]
  if tapped:state.append('tapped')
  if foreign:state.append('opponent_owned')
  if state:entry['state']=state
  self.setup.append(entry);r=self.o[n]
  self.cards[ref]=dict(name=n,player=who,owner=1-who if foreign else who,zone=z,tapped=tapped,damage=0,attached=None,boost=0,power=int(r['power']) if str(r.get('power','')).isdigit() else 0,toughness=int(r['toughness']) if str(r.get('toughness','')).isdigit() else 0,loyalty=int(r.get('loyalty',0)),token=False)
 def is_type(self,c,t):return t in c.get('printed_types',types(self.o[c['name']]))
 def number(self,c,prop):
  boost=0
  for aura in self.cards.values():
   if aura['zone']=='battlefield' and aura.get('attached')==next((r for r,e in self.cards.items() if e is c),None):boost+=({'Holy Strength':(1,2),'Bonesplitter':(2,0)}.get(aura['name'],(0,0)))[prop=='toughness']
  return c[prop]+c['boost']+boost
 def build(self):
  p,q,m,k=self.owner,self.foe,self.mode,self.p['kind']
  self.chosen='Giant' if m=='type_giant' else 'Bear';self.chosen_number={'number0':0,'number4':4,'number3':3}.get(m,2)
  if m not in ('empty','zero_destroyed') and not(k=='typed_discard' and m=='hand_only'):
   self.add('Grizzly Bears','first',p,foreign=m=='foreign_owner');self.add('Dazzling Ramparts','wall',p);self.add('Grizzly Bears','enemy_bear',q);self.add('Hill Giant','giant',q)
  if m=='one_destroyed':
   for ref in ('wall','enemy_bear','giant'):
    del self.cards[ref];self.setup=[x for x in self.setup if x['ref']!=ref]
   self.add('Darksteel Myr','indestructible',q)
  if m=='zero_destroyed':self.add('Darksteel Myr','indestructible',q)
  if m!='empty':
   self.add('Primal Rage','own_enchantment',p,foreign=m=='foreign_owner' and k=='untapped_land');self.add('Fervor','enemy_enchantment',q);self.add('Spellbook','artifact',p);self.add('Darksteel Citadel','artifact_land',q,tapped=True);self.add('Forest','forest',p,tapped=True)
  if k=='untapped_land' and m!='empty':self.add('Maze of Ith','maze',q if m=='enemy_untapped' else p,tapped=m not in ('untapped','enemy_untapped','land_bounced','foreign_owner'))
  if k=='enchantment_modes' and m!='empty':
   self.add('Ivory Mask','white_enchantment',p);self.add('Sterling Grove','white_multicolor',q)
   if m=='foreign_enchantment':self.cards['own_enchantment']['owner']=q;next(x for x in self.setup if x['ref']=='own_enchantment')['state']=['opponent_owned']
  if k=='number_discard' and m=='number0':self.add('Memnite','zero_creature',p);self.add('Seat of the Synod','zero_land',q,tapped=True)
  if m in ('guarded','no_regen','regenerate'):
   if m=='guarded':
    for who in (p,q):
     for n,r in [('Darksteel Myr','myr'),('Deadly Insect','shroud'),('Slippery Bogle','hexproof'),('Black Knight','protection')]:self.add(n,r+'_'+str(who),who)
   if m in ('no_regen','regenerate'):self.add('Drudge Skeletons','regenerator',q)
  if m=='lands_land_creature':self.add('Dryad Arbor','land_creature',p)
  if k=='power_threshold' and m=='target_hexproof':self.target='enemy_bear'
  if k=='power_threshold' and m=='strict_equal':self.add('Grizzly Bears','equal',q)
  if k=='nonland_threshold' and m!='empty':
   self.add('Jace Beleren','walker',q)
   goal={'threshold9':9,'threshold10':10,'threshold11':11}.get(m)
   if goal:
    n=sum(c['zone']=='battlefield' and not self.is_type(c,'Land') for c in self.cards.values())
    for i in range(goal-n):self.add('Spellbook','extra_'+str(i),p if i%2==0 else q)
  if k=='enchantment_modes' and m in ('all_auras','nonwhite_auras'):self.add('Holy Strength','aura',q,'hand');self.add('Bonesplitter','equipment',p,'hand')
  if k=='attachments' and m in ('attached','host_indestructible','land_aura','unattached'):
   if m=='host_indestructible':self.add('Darksteel Myr','host',p)
   self.add('Wild Growth' if m=='land_aura' else 'Holy Strength','aura',q,'hand');self.add('Bonesplitter','equipment',p,'hand')
  if k=='destroy_token' and m=='token_identity':
   for r in ('own_enchantment','enemy_enchantment'):
    del self.cards[r];self.setup=[x for x in self.setup if x['ref']!=r]
   self.add('Demystify','enchantment_probe',p,'hand')
  if k in ('typed_discard','number_discard'):
   self.target=p if m=='self_player' else q;self.chosen='Giant' if m=='type_giant' else 'Bear'
   for i,n in enumerate(('Grizzly Bears','Grizzly Bears','Hill Giant','Forest','Nameless Inversion')):self.add(n,'target_hand_'+str(i),self.target,'hand')
   if k=='number_discard' and m=='number0':self.add('Spellbook','hand_zero_artifact',self.target,'hand');self.add('Memnite','hand_zero_creature',self.target,'hand')
   if m=='changeling':self.add('Amoeboid Changeling','changeling',self.target)
   if m=='player_shroud':self.add('Ivory Mask','target_shroud',self.target);self.add('Ivory Mask','caster_shroud',p)
  if k=='tribal' and m=='changeling':self.add('Amoeboid Changeling','changeling',q)
  if k=='tribal' and m=='other_zones':
   for zone in ('hand','graveyard','exile','library'):self.add('Grizzly Bears','outside_'+zone,p,zone)
  for who in (0,1):
   for i in range(3):self.add('Hill Giant' if k in ('typed_discard','tribal') and m=='type_giant' else 'Grizzly Bears' if k in ('typed_discard','tribal') else 'Island','library_'+str(who)+'_'+str(i),who,'library')
  if m=='count_other_zones':
   for z in ('hand','graveyard','exile','library'):
    for i in range(3):self.add('Spellbook',z+'_extra_'+str(i),p,z)
  support={'countered':'Counterspell','power_up':'Giant Growth','target_bounced':'Boomerang','target_hexproof':"Ranger's Guile",'land_bounced':'Boomerang'}.get(m)
  if support:self.add(support,'response',p if m=='power_up' else q,'hand')
  if m=='response':self.add('Sol Ring','parent',q,'hand')
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def zone_player(self,c):return c['player'] if c['zone'] in ('battlefield','stack') else c['owner']
 def fund(self,who,pool):
  self.pools[who]=list(pool)
  for i,n in enumerate(pool):self.emit('set_mana',player=who,color=i,value=n)
  self.emit('refresh')
 def money(self):
  for who in (0,1):
   for i,n in enumerate(self.pools[who]):self.emit('assert_mana',player=who,color=i,value=n)
 def source_cost(self):
  pool=list(self.p['mana'])
  if self.p['kind']=='undaunted':pool[0]-=1
  if self.p['kind']=='nonland_threshold' and sum(c['zone']=='battlefield' and not self.is_type(c,'Land') for c in self.cards.values())>=10:pool[0]-=3
  if self.p['kind']=='flash_two' and self.mode in ('offturn','response','short_extra'):pool[0]+=2
  return pool
 def cast(self,ref,*,pool=None,target=None,response=False,allowed=True):
  from recipes import cost_from_oracle
  c=self.cards[ref];who=c['player'];due=self.source_cost() if ref=='source' else cost_from_oracle(self.o[c['name']]);pool=list(due if pool is None else pool);self.fund(who,pool)
  if allowed and target is not None:
   self.emit('choose_player',player=who,value=target) if type(target) is int else self.emit('choose_target',player=who,ref=target)
  if allowed and ref=='source' and (who==0 or self.mode=='countered') and self.p['kind']=='enchantment_modes':self.emit('choose_dialog',player=who,value=int(self.mode in ('nonwhite','nonwhite_auras')))
  self.emit('cast_response' if response else 'cast',ref=ref,value=int(allowed));self.emit('assert_choices_consumed')
  if allowed:c['zone']='stack';self.stack+=1;self.pools[who]=[0]*6
  self.emit('assert_stack',value=self.stack);self.money()
 def settle(self,response=False):self.emit('resolve_response' if response else 'resolve');self.emit('refresh');self.stack=0
 def move(self,ref,z):self.cards[ref]['zone']=z
 def advance(self):self.emit('advance_turn');self.active=1-self.active
 def prepare_attachments(self):
  if 'aura' not in self.cards:return
  m=self.mode;host='forest' if m=='land_aura' else 'host' if m=='host_indestructible' else 'first'
  self.advance();self.cast('aura',target=host);self.settle();self.move('aura','battlefield');self.cards['aura']['attached']=host
  self.advance();self.cast('equipment');self.settle();self.move('equipment','battlefield')
  if m!='unattached':
   host='host' if m=='host_indestructible' else 'first';self.fund(self.owner,[1,0,0,0,0,0]);self.emit('choose_target',ref=host,player=self.owner);self.emit('activate',ref='equipment',value=1);self.pools[self.owner]=[0]*6;self.stack=1;self.emit('assert_stack',value=1);self.settle();self.cards['equipment']['attached']=host
 def choose_mode(self):
  if self.p['kind']=='modal_land_creature':self.emit('choose_dialog',player=self.owner,value=int(self.mode.startswith('lands')))
  if self.p['kind'] in ('typed_discard','tribal'):self.emit('choose_dialog',player=self.owner,value=0)
  if self.p['kind']=='number_discard':self.emit('choose_number',player=self.owner,value=self.chosen_number)
 def destroy(self):
  p,q,m,k=self.owner,self.foe,self.mode,self.p['kind'];target=self.cards.get(self.target) if type(self.target) is str else None;threshold=self.number(target,'power') if target else None
  victims=[]
  if k in ('typed_discard','number_discard'):
   for ref,c in self.cards.items():
    if c['zone']=='hand' and c['owner']==self.target and ((k=='typed_discard' and self.is_type(c,'Creature') and (self.chosen in self.o[c['name']]['type_line'].partition('\u2014')[2].split() or 'Changeling' in self.o[c['name']].get('keywords',[]))) or (k=='number_discard' and not self.is_type(c,'Land') and int(self.o[c['name']]['cmc'])==self.chosen_number)):self.move(ref,'graveyard')
  def select(c):
   if k=='untapped_land':return self.is_type(c,'Enchantment') and (c['player']==q or any(x['zone']=='battlefield' and x['player']==p and self.is_type(x,'Land') and not x['tapped'] for x in self.cards.values()))
   if k=='modal_land_creature':return self.is_type(c,'Land' if m.startswith('lands') else 'Creature')
   if k=='enchantment_modes':return self.is_type(c,'Enchantment') and (m not in ('nonwhite','nonwhite_auras') or 'W' not in self.o[c['name']]['colors'])
   if k=='tribal':return self.is_type(c,'Creature') and (self.chosen in self.o[c['name']]['type_line'].partition('\u2014')[2].split() or 'Changeling' in self.o[c['name']].get('keywords',[]))
   if k=='number_discard':return (self.is_type(c,'Creature') or self.is_type(c,'Artifact')) and int(self.o[c['name']]['cmc'])==self.chosen_number
   if k=='nonland_threshold':return not self.is_type(c,'Land')
   if k=='power_threshold':return self.is_type(c,'Creature') and self.number(c,'power')>threshold
   if k=='typed_discard':return c['player']==self.target and self.is_type(c,'Creature') and (self.chosen in self.o[c['name']]['type_line'].partition('\u2014')[2].split() or 'Changeling' in self.o[c['name']].get('keywords',[]))
   if k=='attachments':return self.is_type(c,'Creature') or c['attached'] in self.cards and self.is_type(self.cards[c['attached']],'Creature')
   return self.is_type(c,'Creature')
  for ref,c in self.cards.items():
   if c['zone']=='battlefield' and not(m=='regenerate' and ref=='regenerator') and select(c) and 'Indestructible' not in self.o[c['name']].get('keywords',[]):victims.append(ref)
  destroyed_creatures=sum(self.is_type(self.cards[r],'Creature') for r in victims)
  for ref in victims:self.move(ref,'gone' if self.cards[ref]['token'] else 'graveyard')
  for c in self.cards.values():
   if c['zone']=='battlefield' and c['attached'] and self.cards[c['attached']]['zone']!='battlefield':
    if 'Aura' in self.o[c['name']]['type_line']:c['zone']='graveyard'
    c['attached']=None
  if k=='destroy_token':
   self.token_size=destroyed_creatures
   if destroyed_creatures:
    self.cards['horror']=dict(name='Horror',player=p,owner=p,zone='battlefield',tapped=False,damage=0,attached=None,boost=0,power=destroyed_creatures,toughness=destroyed_creatures,loyalty=0,token=True,printed_types=['Artifact','Creature']);self.emit('bind_permanent',ref='horror',player=p,value=self.rows['Horror']['csvid'])
 def receipts(self):
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=self.stack);self.money()
  counts=Counter((self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values() if c['zone'] not in ('gone','stack'));self.seen|=set(counts)
  for who in (0,1):
   self.emit('assert_life',player=who,value=self.life[who])
   for z in ('battlefield','hand','graveyard','exile','library'):self.emit('assert_zone',player=who,zone=z,value=sum(n for (pl,zone,_),n in counts.items() if pl==who and zone==z))
   for i,c in enumerate(c for c in self.cards.values() if c['owner']==who and c['zone']=='library'):self.emit('assert_zone_card',player=who,zone='library',index=i,value=self.rows[c['name']]['csvid'])
  for who,z,cid in sorted(self.seen):
   if z not in ('stack','gone'):self.emit('assert_zone_multiplicity',player=who,zone=z,index=cid,value=counts[who,z,cid])
  for ref,c in self.cards.items():
   if c['zone']!='battlefield':continue
   self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
   if self.is_type(c,'Creature'):
    for prop in ('power','toughness'):self.emit('assert_card',ref=ref,property=prop,value=self.number(c,prop))
    self.emit('assert_card',ref=ref,property='damage',value=c['damage'])
   if c['loyalty']:self.emit('assert_counter',ref=ref,counter_kind='loyalty',value=c['loyalty'])
  if self.token_size is not None:
   for z in ('battlefield','graveyard','exile'):self.emit('assert_zone_multiplicity',player=self.owner,zone=z,index=self.rows['Horror']['csvid'],value=int(z=='battlefield' and self.token_size>0))
   if self.token_size:
    for prop,value in [('token',1),('color',0),('artifact',1),('subtype_Horror',1),('subtype_Phyrexian',1)]:self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Horror']['csvid'],property=prop,value=value)
    if 'enchantment_probe' in self.cards:self.emit('can_cast',ref='enchantment_probe',value=0)

def one_case(name,cid,d,p,v,rows,o):
 m,s=v.rsplit('_',1);who=int(s);b=Board(name,p,m,who,rows,o);e=b.emit;k=p['kind'];e('turn',player=who,value=0)
 for pl in (0,1):b.fund(pl,[0]*6)
 b.prepare_attachments();b.receipts()
 if m in ('offturn','short_extra'):b.advance()
 if m=='response':
  b.advance();b.cast('parent');e('announce_spell',ref='parent')
 denied=m in ('unfunded','wrong_color','short_extra','short_discount','player_shroud') or k=='power_threshold' and m=='empty'
 pool=b.source_cost()
 if m in ('unfunded','short_extra','short_discount'):
  color=next(i for i,n in enumerate(pool) if n);pool[color]-=1
 if m=='wrong_color':
  color=next(i for i in range(1,6) if pool[i]);pool[2 if color!=2 else 4]+=pool[color];pool[color]=0
 legal=not(m=='player_shroud' or k=='power_threshold' and m=='empty');e('require_can_cast',ref='source',value=int(legal))
 b.cast('source',target=b.target if k in ('power_threshold','typed_discard','number_discard') and not denied else None,pool=pool,allowed=not denied,response=m=='response')
 if not denied:
  cut=len(b.steps);e('announce_spell',ref='source')
  if m in ('no_regen','regenerate'):b.fund(b.foe,[0,1,0,0,0,0])
  if m=='regenerate':e('choose_regeneration',ref='regenerator')
  if m not in ('countered','target_bounced','target_hexproof'):b.choose_mode()
  canceled=m in ('countered','target_bounced','target_hexproof')
  if 'response' in b.cards:
   target=b.target if m in ('power_up','target_bounced','target_hexproof') else 'maze' if m=='land_bounced' else None
   b.cast('response',target=target,response=True)
   if m in ('power_up','target_hexproof'):b.cards[b.target]['boost']+=3 if m=='power_up' else 1
   if m=='target_bounced':b.move(b.target,'hand')
   if m=='land_bounced':b.move('maze','hand')
   b.move('response','graveyard');b.settle(response=True)
  else:b.settle(response=m=='response')
  if not canceled:b.destroy()
  if m=='regenerate':b.cards['regenerator']['tapped']=True;b.pools[b.foe]=[0]*6
  b.move('source','graveyard')
  if m=='response':b.move('parent','battlefield')
  b.receipts()
  if m=='replay':
   suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 else:b.receipts()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS if cid in PILOT_IDS else GAPS+FOLLOWER_GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct supported destruction cases required')
 validate_witnesses(o,rows)
 return [one_case(name,cid,d,p,v,rows,o) for v in selected]
