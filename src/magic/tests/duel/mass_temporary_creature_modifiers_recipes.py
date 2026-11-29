"""Whole-Oracle, paid one-shot mass creature modifiers with real combat."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='mass_temporary_creature_modifiers'
PREFIX='MassTemporaryCreatureModifiersRecipe'
PROFILE=Path(__file__).parent/'data/mass_temporary_creature_modifiers_wave9_profiles.json'
KINDS={1871:'color_team',4694:'x_global',11156:'max_team',8711:'domain_team',12115:'vampire_team',11818:'intimidate_team',2118:'attacking',11702:'infect_team',5842:'swamp_global',5419:'domain_global',15061:'attacking',2813:'attacking_flying',17104:'trample_draw'}
COMMON=('effect_0','effect_1','unfunded_0','wrong_color_1','countered_0','cleanup_0','cleanup_1','replay_0')
EXTRA={1871:('multicolor_0','foreign_1','late_entry_0','color_response_0'),4694:('x0_0','x1_0','x3_0','indestructible_0'),11156:('power_up_0','max_removed_1','empty_0','trample_0','trample_1','late_entry_0'),8711:('domain0_0','domain1_1','domain5_0','dual_0','duplicate_1','land_response_0','trample_0','trample_1','late_entry_0'),12115:('first_strike_0','first_strike_1','changeling_0','foreign_1','late_entry_0'),11818:('different_block_0','different_block_1','same_block_0','same_block_1','artifact_block_0','artifact_block_1','colorless_block_0','multicolor_same_1','cleanup_block_0'),2118:('attacking_0','attacking_1','defender_cast_0','defender_cast_1','trample_0','trample_1'),11702:('player_poison_0','player_poison_1','creature_counters_0','creature_counters_1','trample_poison_0','cleanup_no_infect_0','late_entry_0','foreign_1')}
EXTRA.update({5842:('swamp0_0','swamp1_1','swamp4_0','dual_0','duplicate_1','land_response_0','indestructible_0','opponent_only_0'),5419:('domain0_0','domain1_1','domain5_0','dual_0','duplicate_1','land_response_0','indestructible_0'),15061:('attacking_0','attacking_1','defender_cast_0','defender_cast_1','trample_0','trample_1'),2813:('flying_block_0','flying_block_1','ground_attack_0','defender_cast_0','defender_cast_1','small_flyer_0','small_flyer_1','cleanup_flying_0'),17104:('trample_0','trample_1','empty_board_0','one_card_0','late_haste_0','cleanup_trample_0')})
CONTROLS={1871:'multicolor_0',4694:'x1_0',11156:'trample_0',8711:'dual_0',12115:'first_strike_0',11818:'different_block_0',2118:'defender_cast_0',11702:'creature_counters_0'}
CONTROLS.update({5842:'dual_0',5419:'domain5_0',15061:'trample_1',2813:'cleanup_flying_0',17104:'late_haste_0'})
WITNESSES={'Grizzly Bears','Hill Giant','Scathe Zombies','Memnite','Watchwolf','Barony Vampire','Amoeboid Changeling','Siege Mastodon','Darksteel Myr','Savannah Lions','Spellbook','Forest','Island','Mountain','Swamp','Plains','Tropical Island','Darksteel Citadel','Counterspell','Unsummon','Boomerang','Giant Growth','Thoughtlace',"Sea Kings' Blessing"}
WITNESSES|={'Underground Sea','Air Elemental','Wind Drake','Goblin Chariot','Wall of Wood'}
STATIC={'Grizzly Bears','Hill Giant','Scathe Zombies','Memnite','Watchwolf','Barony Vampire','Siege Mastodon','Savannah Lions'}
STATIC|={'Air Elemental','Wind Drake','Wall of Wood'}
GAPS=['Flowstone Slide positive X casting is human0 only until actual AI X-choice behavior is separately calibrated; seat1 wrong-color rejection requires no X payment. No guessed unoffered X prompt.','No multiplayer, control-changing spells during combat, multi-block damage allocation, text-changing hacks or synthetic state/history. Real one-attacker/one-blocker witnesses suffice.','Intimidate late-entry-only keyword receipt is not selected: meaningful evasion is observed by actual legal block permission on original recipients and after cleanup, never raw special-keyword storage.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get((o or {}).get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal' or o.get('type_line') not in ('Instant','Sorcery'):raise ValueError('whole exact normal modifier source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('unpiloted source')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],instant=o['type_line']=='Instant',clauses=[o['oracle_text']])
def variants(p):return [v for v in COMMON if p['kind']!='x_global' or v not in ('effect_1','cleanup_1')]+list(EXTRA[p['csvid']])
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('exact complete modifier contract required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('whole source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('source/witness binding changed: '+n)
   if o[n].get('layout')!='normal':raise ValueError('normal complete record required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def emit(self,op,**v):
  super().emit(op,**v)
  if self.mode=='color_response' and op=='choose_target' and v.get('ref')=='first':
   # Actual song() permits Done after the first real creature target.
   super().emit('choose_optional_target',player=self.owner,ref='enemy')
 def add(self,*args,**kwargs):
  super().add(*args,**kwargs);c=self.cards[args[1]];c.update(dp=0,dt=0,minus=0,attacking=False,grant=False)
 def stats(self,c,prop):return c[prop]+c['counters']+c['boost']-c['minus']+c['dp' if prop=='power' else 'dt']
 def build(self):
  p,q,m,k=self.owner,self.foe,self.mode,self.p['kind'];self.effect_live=False;self.poison=[0,0];self.combat_ref='first';self.block_ref='blocker';self.selected=[]
  first='Barony Vampire' if k=='vampire_team' else 'Hill Giant' if k=='max_team' else 'Grizzly Bears'
  if k in ('x_global','swamp_global','domain_global'):first='Hill Giant'
  if k=='attacking_flying':first='Wind Drake' if m=='small_flyer' else 'Air Elemental'
  if m=='colorless_block':first='Memnite'
  if m=='multicolor_same':first='Watchwolf'
  if not(k=='max_team' and m=='empty' or k=='trample_draw' and m=='empty_board'):self.add(first,'first',p,foreign=m=='foreign')
  if not(k=='max_team' and m=='empty' or k=='trample_draw' and m=='empty_board'):self.add('Scathe Zombies' if k=='color_team' else 'Memnite' if k=='infect_team' else 'Grizzly Bears','other',p)
  self.add('Air Elemental' if k=='attacking_flying' else 'Hill Giant','enemy',q);self.add('Spellbook','artifact',p)
  if k=='color_team':self.add('Memnite','colorless',p)
  if m=='multicolor':self.add('Watchwolf','multicolor',p)
  if m=='changeling':self.add('Amoeboid Changeling','changeling',p)
  if k in ('x_global','swamp_global','domain_global'):self.add('Siege Mastodon','foe_survivor',q)
  if m=='indestructible':self.add('Darksteel Myr','indestructible',q)
  if k in ('domain_team','domain_global','swamp_global'):
   lands=() if m=='domain0' else ('Forest',) if m=='domain1' else ('Forest','Island','Mountain','Swamp','Plains') if m=='domain5' else ('Tropical Island',) if m=='dual' else ('Forest','Forest','Island') if m=='duplicate' else ('Forest','Island','Mountain')
   if k=='swamp_global':lands=('Forest','Island','Mountain') if m=='swamp0' else ('Swamp',) if m=='swamp1' else ('Swamp',)*4 if m=='swamp4' else ('Underground Sea',) if m=='dual' else ('Swamp',)*3 if m=='duplicate' else ('Forest','Island') if m=='opponent_only' else ('Swamp','Swamp','Forest')
   for i,n in enumerate(lands):self.add(n,'land_'+str(i),p,tapped=True)
   self.add('Swamp','foe_land',q,tapped=True);
   if m=='opponent_only':
    for i in range(2):self.add('Swamp','foe_extra_'+str(i),q,tapped=True)
   self.add('Darksteel Citadel','colorless_land',p,tapped=True)
  for pl in (0,1):
   for i in range(1 if k=='trample_draw' and m=='one_card' and pl==p else 3):self.add('Island','library_'+str(pl)+'_'+str(i),pl,'library')
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m in ('power_up','max_removed','color_response','land_response'):self.add({'power_up':'Giant Growth','max_removed':'Unsummon','color_response':"Sea Kings' Blessing",'land_response':'Boomerang'}[m],'response',p,'hand')
  if m in ('late_entry','late_haste'):self.add('Goblin Chariot' if m=='late_haste' else 'Grizzly Bears','late',p,'hand')
  if self.is_combat():
   blocked=m not in ('player_poison','cleanup_no_infect','attacking','defender_cast')
   if k=='attacking_flying':blocked=m in ('flying_block','cleanup_flying')
   if blocked:
    n='Grizzly Bears' if k=='vampire_team' or m in ('same_block','cleanup_block') else 'Siege Mastodon' if m=='creature_counters' else 'Memnite' if m in ('artifact_block','trample','trample_poison') else 'Savannah Lions' if m=='multicolor_same' else 'Hill Giant'
    if k=='attacking_flying' or m in ('late_haste','cleanup_trample'):n='Memnite'
    if k=='attacking_flying' and m=='cleanup_flying':n='Wall of Wood'
    self.add(n,'blocker',q)
   if m=='defender_cast':self.combat_ref='enemy'
   if m=='ground_attack':self.combat_ref='other'
   if m=='late_haste':self.combat_ref='late'
  self.x={'x0':0,'x1':1,'x3':3}.get(m,2);self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def is_combat(self):return self.mode in ('trample','first_strike','different_block','same_block','artifact_block','colorless_block','multicolor_same','cleanup_block','attacking','defender_cast','player_poison','creature_counters','trample_poison','cleanup_no_infect','flying_block','ground_attack','small_flyer','cleanup_flying','late_haste','cleanup_trample')
 def source_price(self):return price(self.o[self.name],self.x)
 def cast(self,ref,**kwargs):
  if ref=='source' and self.p['kind']=='x_global' and kwargs.get('allowed',True):self.emit('choose_x',player=self.owner,value=self.x)
  super().cast(ref,**kwargs)
 def age(self):
  self.advance();self.advance();self.emit('untap_step',player=self.owner);self.emit('turn',player=self.owner,value=0)
  for pl in (0,1):self.fund(pl,[0]*6)
  for c in self.cards.values():
   if c['zone']=='battlefield' and c['player']==self.owner:c['tapped']=False
 def begin_attack(self):
  if self.mode=='defender_cast':self.advance();self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe,value=0)
  self.emit('begin_attackers');self.emit('attack',ref=self.combat_ref,value=1);self.cards[self.combat_ref]['tapped']=True;self.cards[self.combat_ref]['attacking']=True;self.emit('finish_attackers');self.settle()
 def apply(self):
  p,k=self.owner,self.p['kind'];eligible=[r for r,c in self.cards.items() if c['zone']=='battlefield' and self.typ(c,'Creature') and (k in ('x_global','swamp_global','domain_global') or (c['attacking'] and (k!='attacking_flying' or 'Flying' in self.o[c['name']].get('keywords',[])) if k in ('attacking','attacking_flying') else c['player']==p))]
  if k=='vampire_team':eligible=[r for r in eligible if 'Vampire' in self.o[self.cards[r]['name']]['type_line'] or 'Changeling' in self.o[self.cards[r]['name']].get('keywords',[])]
  n=self.x if k=='x_global' else max([0]+[self.stats(c,'power') for c in self.cards.values() if c['zone']=='battlefield' and c['player']==p and self.typ(c,'Creature')]) if k=='max_team' else len({t for c in self.cards.values() if c['zone']=='battlefield' and c['player']==p and self.typ(c,'Land') for t in self.o[c['name']]['type_line'].partition('\u2014')[2].split() if t in ('Plains','Island','Swamp','Mountain','Forest')}) if k=='domain_team' else 0
  if k=='domain_global':n=len({t for c in self.cards.values() if c['zone']=='battlefield' and c['player']==p and self.typ(c,'Land') for t in self.o[c['name']]['type_line'].partition('\u2014')[2].split() if t in ('Plains','Island','Swamp','Mountain','Forest')})
  if k=='swamp_global':n=sum(c['zone']=='battlefield' and c['player']==p and self.typ(c,'Land') and 'Swamp' in self.o[c['name']]['type_line'].partition('\u2014')[2].split() for c in self.cards.values())
  self.selected=eligible;self.effect_live=True
  for r in eligible:
   c=self.cards[r];a,b=(1,int('G' in self.o[c['name']]['colors'] and not(self.mode=='color_response' and r=='first'))) if k=='color_team' else (n,-n) if k=='x_global' else (n,n) if k in ('max_team','domain_team') else (2,0) if k=='vampire_team' else (2 if self.p['csvid']==15061 else 1,0) if k=='attacking' else (-n,-n) if k in ('swamp_global','domain_global') else (-2,-2) if k=='attacking_flying' else (1,1) if k=='infect_team' else (0,0)
   c['dp']+=a;c['dt']+=b;c['grant']=True
  for c in self.cards.values():
   if c['zone']=='battlefield' and self.typ(c,'Creature') and self.stats(c,'toughness')<=0:c['zone']='graveyard'
  if k=='trample_draw':self.cards['library_'+str(p)+'_0']['zone']='hand'
 def receipts(self):
  super().receipts()
  if self.mode=='color_response' and self.effect_live:self.emit('assert_card',ref='first',property='color',value=4)
  for pl in (0,1):self.emit('assert_poison',player=pl,value=self.poison[pl])
  for r,c in self.cards.items():
   if c['zone']=='battlefield' and self.typ(c,'Creature'):self.emit('assert_counter',ref=r,counter_kind='minus1',value=c['minus'])
 def cleanup(self):
  self.emit('cleanup');self.emit('refresh');self.effect_live=False
  for c in self.cards.values():c.update(dp=0,dt=0,boost=0,damage=0,grant=False)
 def combat(self):
  if self.p['kind'] not in ('attacking','attacking_flying'):self.begin_attack()
  if self.cards[self.combat_ref]['zone']!='battlefield':return
  self.emit('begin_blockers');a=self.cards[self.combat_ref];block='blocker' in self.cards;allowed=block and not(self.p['kind']=='intimidate_team' and self.effect_live and self.mode in ('different_block','colorless_block'))
  if self.p['kind']=='attacking_flying' and block and 'Flying' in self.o[a['name']].get('keywords',[]) and not a['grant']:allowed=False
  if block:self.emit('block',ref='blocker',other=self.combat_ref,value=int(allowed))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');a['attacking']=False
  pa=self.stats(a,'power');infect=self.p['kind']=='infect_team' and a['grant'];trample=self.p['kind'] in ('max_team','domain_team','attacking','infect_team','trample_draw') and a['grant'];first=self.p['kind']=='vampire_team' and a['grant']
  defender=1-a['player']
  if allowed:
   d=self.cards['blocker'];pd=self.stats(d,'power');td=self.stats(d,'toughness');lethal=max(0,td-d['damage']);dealt=min(pa,lethal) if trample else pa;spill=max(0,pa-lethal) if trample else 0
   if infect:d['minus']+=dealt
   else:d['damage']+=dealt
   dies=self.stats(d,'toughness')<=0 or d['damage']>=self.stats(d,'toughness')
   if not(first and dies):a['damage']+=pd
   if dies:d['zone']='graveyard'
   if a['damage']>=self.stats(a,'toughness'):a['zone']='graveyard'
   if infect:self.poison[defender]+=spill
   else:self.life[defender]-=spill
  elif infect:self.poison[defender]+=pa
  else:self.life[defender]-=pa
 def run(self):
  self.emit('turn',player=self.owner,value=0)
  for pl in (0,1):self.fund(pl,[0]*6)
  if self.is_combat():self.age()
  if self.p['kind'] in ('attacking','attacking_flying') and self.is_combat():self.begin_attack()
  self.receipts();denied=self.mode in ('unfunded','wrong_color');pool=self.source_price()
  if self.mode=='unfunded':pool=[0]*6
  if self.mode=='wrong_color':
   color=next(i for i in range(1,6) if pool[i]);pool[2 if color!=2 else 4]+=pool[color];pool[color]=0
  self.emit('require_can_cast',ref='source',value=1);self.cast('source',pool=pool,allowed=not denied)
  if denied:self.receipts();return
  cut=len(self.steps);self.emit('announce_spell',ref='source')
  if self.mode=='countered':self.cast('response',response=True);self.settle(response=True);self.finish('response');self.finish('source')
  elif self.mode in ('power_up','max_removed','color_response','land_response'):
   target='land_1' if self.mode=='land_response' else 'first';self.cast('response',target=target,response=True);self.settle(response=True);self.finish('response')
   if self.mode=='power_up':self.cards['first']['boost']+=3
   elif self.mode in ('max_removed','land_response'):self.cards[target]['zone']='hand'
   self.apply();self.finish('source')
  else:self.settle();self.apply();self.finish('source')
  self.receipts()
  if self.mode in ('late_entry','late_haste'):self.play('late',destination='battlefield');self.receipts()
  if self.mode in ('cleanup','cleanup_block','cleanup_no_infect','cleanup_trample'):self.cleanup();self.receipts()
  if self.is_combat():
   if self.mode in ('cleanup_block','cleanup_no_infect','cleanup_trample'):self.age()
   self.combat();self.receipts()
  if self.mode=='cleanup_flying':
   self.cleanup();self.age();self.mode='flying_restored';self.begin_attack();self.combat();self.receipts()
  if self.mode in ('creature_counters','trample_poison','first_strike','trample'):self.cleanup();self.receipts()
  if self.mode=='replay':
   suffix=self.steps[cut:];self.steps=self.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct supported modifier variants required')
 validate_witnesses(o,rows);out=[]
 for v in selected:
  mode,seat=v.rsplit('_',1);b=Board(name,p,mode,int(seat),rows,o);b.run();out.append(dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS)))
 return out
