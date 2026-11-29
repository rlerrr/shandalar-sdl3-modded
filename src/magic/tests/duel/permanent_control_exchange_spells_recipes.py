"""Real paid permanent transfers with separate physical owner/controller ledgers."""
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations

FAMILY='permanent_control_exchange_spells';PREFIX='PermanentControlExchangeSpellsRecipe';SEED=9023
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
DONATE,POLITICAL,SWITCH,SHIFT,SHREWD,JUXT,CULTURAL,ORDER=4117,2562,12625,14623,16515,693,5526,13631
CONTROLS={DONATE:'donate_0',POLITICAL:'land_pair_0',SWITCH:'creature_pair_0',SHIFT:'shared_type_0',SHREWD:'artifact_creature_0',JUXT:'both_categories_0',CULTURAL:'one_pair_0',ORDER:'two_seat_0'}
MODES={c:{0:(v[:-2],),1:() if c==CULTURAL else (v[:-2],)} for c,v in CONTROLS.items()}
GAPS={c:[
 'Early positive controls only. Whole pinned Oracle and source primary callback remain independent of native outcomes; complete legal target/payment/response/turn/replay and printed rider matrix waits root calibration.',
 'Real paid Sorcery is cast on its actual own main turn, with both fixture pools explicitly cleared first. No direct control/type/counter/history mutation, synthetic legacy or artificial target-validation event.',
 'A native transfer may create a new controller-slot object: rebind each real unique-CSVID permanent under its expected new controller before ref-specific assertions. Original owners are tracked separately; a later actual paid Boomerang returns the first permanent to its original owner hand and binds that real hand instance.',
 'Control change does not untap a permanent or expire at cleanup. Current controls check retained tapped state and owner-zone movement; mature attack/tap, later cleanup persistence and responses are full-matrix obligations.',
 'Only source-backed offered selectors are queued; actual capture must qualify the protocol. No generic can_target proof, unused choice, hidden information sentinel or arbitrary AI choice becomes an Oracle Known.'
 ] for c in MODES}
GAPS[CULTURAL]+=['Current human0 control selects exactly one creature on each side at resolution. With exactly one eligible opponent creature, the first loop stops after its one real selection without a Done input. Player targets are native implicit caster/foe; creatures are chosen, not targeted. Actor1 optional number/stop strategy is held rather than assigned a mandatory exchange outcome.']
GAPS[ORDER]+=['Both physical player choices occur before either transfer, using actual chooser roles. Two players have the same next player in either direction; no unoffered direction dialog is queued. Three-or-more-player direction semantics remain outside this two-seat driver.']
GAPS[JUXT]+=['Unique greatest-mana-value creature and artifact on each side avoid a discretionary maximum tie. Both sequential categories are checked. Human tied maxima and target-self boundary remain full-matrix intentions; heterogeneous AI tie identity is held.']
GAPS[SWITCH]+=['Native AI branch first selects own then enemy; this positive uses that ordinary legal pair. Human same-controller pair legality and distinct-target restriction remain correct full-matrix intentions, never inferred from AI admission preferences.']
GAPS[SHIFT]+=['Oracle allows two target permanents sharing a card type, without an opposite-controller restriction. This ordinary positive shares Artifact through a real artifact creature and a pure artifact; same-controller and late shared-type boundaries remain correct full-matrix intentions.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True]
  self.build()
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
  self.setup=[(r,p,z,i,(1 if self.tapped.get(r) else 8) if z==1 else f) for r,p,z,i,f in self.setup]
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid
  first,second=('Forest','Mountain') if c==POLITICAL else ('Ornithopter','Darksteel Relic') if c==SHIFT else ('Darksteel Relic','Hill Giant') if c==SHREWD else ('Hill Giant','Grizzly Bears') if c==JUXT else ('Grizzly Bears','Hill Giant')
  self.add('first',first,p,'battlefield');self.tapped['first']=1
  if c!=DONATE:self.add('second',second,q,'battlefield')
  if c==JUXT:self.add('own_art','Darksteel Relic',p,'battlefield');self.add('foe_art','Spellbook',q,'battlefield')
  self.add('bounce','Boomerang',p,'hand')
  for player,names in ((p,['Plains','Island','Forest','Mountain']),(q,['Mountain','Forest','Island','Plains'])):
   for i,n in enumerate(names):self.add(f'deck{player}_{i}',n,player,'library')
 def transfer(self,pairs):
  # Update every controller before binding either moved identity; the native
  # exchange has completed both halves before any of these read-only receipts.
  for r,controller in pairs:self.objects[r]['player']=controller
  for r,controller in pairs:self.emit('bind_permanent',ref=r,player=controller,value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
 def cast_source(self):
  p,q,c=self.owner,self.foe,self.csvid
  self.fund(p,self.cost('source'))
  if c==DONATE:self.emit('choose_player',player=p,value=q);self.emit('choose_target',ref='first',player=p)
  elif c not in (JUXT,CULTURAL,ORDER):
   self.emit('choose_target',ref='first',player=p);self.emit('choose_target',ref='second',player=p)
  # Juxtapose's GS_CAN_ONLY_TARGET_OPPONENT and Cultural Exchange's two
  # players are populated by source code, not an offered player selector.
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO)
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c==CULTURAL:
   self.emit('choose_target',ref='first',player=p);self.emit('choose_target',ref='second',player=p)
  elif c==ORDER:
   # APNAP on the caster's actual main: caster chooses opposing creature,
   # then the other player chooses the caster's, before either changes side.
   self.emit('choose_target',ref='second',player=p);self.emit('choose_target',ref='first',player=q)
  self.resolve_plain();self.move('source','graveyard')
  transfers=[('first',q)]
  if c!=DONATE:transfers.append(('second',p))
  if c==JUXT:transfers.extend((('own_art',q),('foe_art',p)))
  self.transfer(transfers);self.done()
 def owner_return(self):
  p=self.owner;original_owner=self.owners['first'];assert original_owner==p and self.objects['first']['player']==self.foe
  self.fund(p,self.cost('bounce'));self.emit('choose_target',ref='first',player=p);self.emit('cast',ref='bounce',value=1);self.move('bounce','stack');self.wallet[p]=list(ZERO)
  self.emit('require_card',ref='bounce',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p)
  self.resolve_plain();self.move('bounce','graveyard');self.move('first','hand');self.tapped.pop('first',None)
  self.emit('assert_zone_multiplicity',player=original_owner,zone=0,index=self.rows[self.objects['first']['name']]['csvid'],value=1)
  self.emit('bind_hand',ref='first',player=original_owner,value=self.rows[self.objects['first']['name']]['csvid'],index=-1);self.emit('require_card',ref='first',prop='in_hand',value=1);self.done()
 def run(self):self.begin();self.done();self.cast_source();self.owner_return()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='permanent_control_transfer_separate_physical_owner')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal control-transfer spell required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for p in (0,1) for m in MODES[s['csvid']][p]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit control-transfer declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped' if f==8 else 'tapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Source-qualified native AI admission intent is held, not normalized.
# Original affirmative BODY/FULL remains in the immutable original packet.
MODES[SWITCH][1]=()

# Disjoint meaningful pilot matrix; calibrated early class/rows stay exact.
from copy import deepcopy
_EarlyBoard=Board
EARLY_MODES={c:{p:tuple(v) for p,v in seats.items()} for c,seats in MODES.items()}
MATRIX={
 DONATE:('self_recipient','land','artifact','foreign_owned','target_bounced','players_shroud','cleanup','countered','short','replay'),
 POLITICAL:('target_bounced','second_bounced','cleanup','countered','short','replay'),
 SWITCH:('same_controller','foreign_pair','target_bounced','cleanup','countered','short','replay'),
 SHIFT:('creature_pair','land_pair','enchantment_pair','target_bounced','second_bounced','cleanup','countered','short','replay'),
 SHREWD:('enemy_artifact','no_own_artifact','target_bounced','second_bounced','cleanup','countered','short','replay'),
 JUXT:('creatures_only','artifacts_only','missing_creature','players_shroud','countered','short'),
 CULTURAL:('players_shroud','countered','short'),
 ORDER:('hexproof','first_missing','second_missing','no_creatures','cleanup','countered','short','replay')}
for c in MODES:
 for p in (0,1):
  if c==SWITCH and p==1:continue
  MODES[c][p]=tuple(MODES[c][p])+MATRIX[c]
MODES[SHIFT][0]+=('same_controller','foreign_pair')
MODES[JUXT][0]+=('tied_creature','cleanup','replay')

class PilotBoard(_EarlyBoard):
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode
  self.key=CONTROLS[c][:-2] if k in ('countered','short','cleanup','replay','players_shroud') else k
  if c==CULTURAL:
   # Do not manufacture further inevitable resolutions of the confirmed loop.
   # These new cases stop through genuine payment/target/counter boundaries.
   first,second='Grizzly Bears','Hill Giant'
  elif c==POLITICAL or c==DONATE and k=='land' or c==SHIFT and k=='land_pair':first,second='Forest','Mountain'
  elif c==DONATE and k=='artifact' or c==SHREWD:first,second='Darksteel Relic','Spellbook' if k=='enemy_artifact' else 'Hill Giant'
  elif c==SHIFT and k not in ('creature_pair','enchantment_pair','same_controller','foreign_pair'):first,second='Ornithopter','Darksteel Relic'
  elif c==SHIFT and k=='enchantment_pair':first,second='Fervor','Glorious Anthem'
  elif c==JUXT:first,second='Hill Giant','Grizzly Bears'
  elif c==ORDER and k=='hexproof':first,second='Gladecover Scout','Slippery Bogle'
  else:first,second='Grizzly Bears','Hill Giant'
  if c==SHREWD and k=='no_own_artifact':first='Grizzly Bears'
  if not(c==ORDER and k in ('first_missing','no_creatures') or c==JUXT and k in ('artifacts_only','missing_creature')):
   self.add('first',first,q if k=='foreign_pair' or c==DONATE and k=='foreign_owned' else p,'battlefield');self.tapped['first']=1
  if c!=DONATE and not(c==ORDER and k in ('second_missing','no_creatures') or c==JUXT and k=='artifacts_only'):
   self.add('second',second,p if k=='same_controller' else q,'battlefield')
  if c==JUXT and k not in ('creatures_only','tied_creature'):
   self.add('own_art','Darksteel Relic',p,'battlefield');self.add('foe_art','Spellbook',q,'battlefield')
  if c==JUXT and k=='tied_creature':self.add('tied','Giant Spider',p,'battlefield')
  self.add('bounce','Boomerang',q if c==ORDER and k=='hexproof' else p,'hand')
  if k in ('target_bounced','second_bounced'):self.add('answer','Boomerang',p,'hand')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k=='foreign_owned':self.add('theft','Confiscate',p,'hand')
  if k=='players_shroud':
   self.add('foe_mask','Ivory Mask',q,'battlefield')
   if c==DONATE:self.add('own_mask','Ivory Mask',p,'battlefield')
  for player,names in ((p,['Plains','Island','Forest','Mountain']),(q,['Mountain','Forest','Island','Plains'])):
   for i,n in enumerate(names):self.add(f'deck{player}_{i}',n,player,'library')
 def pending_source(self):
  p,q,c=self.owner,self.foe,self.csvid;self.fund(p,self.cost('source'))
  if c==DONATE:
   self.emit('choose_player',player=p,value=p if self.mode=='self_recipient' else q);self.emit('choose_target',ref='first',player=p)
  elif c not in (JUXT,CULTURAL,ORDER):
   self.emit('choose_target',ref='first',player=p);self.emit('choose_target',ref='second',player=p)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def resolution_choices(self):
  p,q,c=self.owner,self.foe,self.csvid
  if c==CULTURAL:raise AssertionError('No additional Cultural resolutions are enrolled')
  if c==ORDER:
   if 'second' in self.objects:self.emit('choose_target',ref='second',player=p)
   if 'first' in self.objects:self.emit('choose_target',ref='first',player=q)
  if c==JUXT and self.mode=='tied_creature':self.emit('choose_target',ref='first',player=p)
 def transfer_effect(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;transfers=[]
  if c==DONATE:transfers=[('first',p if k=='self_recipient' else q)]
  elif c==ORDER:
   if 'first' in self.objects:transfers.append(('first',q))
   if 'second' in self.objects:transfers.append(('second',p))
  elif c==JUXT:
   if 'first' in self.objects and 'second' in self.objects:transfers.extend((('first',q),('second',p)))
   if 'own_art' in self.objects and 'foe_art' in self.objects:transfers.extend((('own_art',q),('foe_art',p)))
  else:
   # Same-controller pair is an Oracle-legal no-op; no partial exchange.
   first,second=self.objects['first']['player'],self.objects['second']['player']
   transfers=[('first',second),('second',first)]
  self.transfer(transfers)
 def bounce_owner(self,r):
  p=self.objects['bounce']['player'];owner=self.owners[r];self.fund(p,self.cost('bounce'));self.emit('choose_target',ref=r,player=p);self.emit('cast',ref='bounce',value=1);self.move('bounce','stack');self.wallet[p]=list(ZERO);self.emit('require_card',ref='bounce',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.resolve_plain();self.move('bounce','graveyard');self.move(r,'hand')
  if self.mode=='foreign_owned' and self.objects['theft']['zone']=='battlefield':self.move('theft','graveyard')
  self.tapped.pop(r,None)
  self.emit('assert_zone_multiplicity',player=owner,zone=0,index=self.rows[self.objects[r]['name']]['csvid'],value=1);self.emit('bind_hand',ref=r,player=owner,value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',ref=r,prop='in_hand',value=1);self.done()
 def scene(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode
  if k=='foreign_owned':
   # Actual paid Aura creates the initial foreign-owned, controlled object.
   # Its attachment persists, while a later permanent control effect wins.
   self.borrow('first');self.tapped['first']=1
  self.done()
  if k in ('short','players_shroud','no_own_artifact'):
   fee=self.cost('source')
   if k=='short':fee[2]-=1;assert fee[2]>=0
   self.fund(p,fee);self.emit('cast',ref='source',value=0);self.mana('assert_mana',p,fee);self.fund(p,ZERO);self.done();return
  self.pending_source()
  if k=='countered':self.counter();return
  if k in ('target_bounced','second_bounced'):
   r='second' if k=='second_bounced' else 'first';self.answer(r);self.tapped.pop(r,None);self.emit('bind_hand',ref=r,player=self.owners[r],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',ref=r,prop='in_hand',value=1);self.done();return
  self.resolution_choices();self.resolve_plain();self.move('source','graveyard');self.transfer_effect();self.done()
  if k=='cleanup':self.advance();self.done()
  r=next((r for r in ('first','own_art','second') if r in self.objects and self.alive(r)),None)
  if r is not None:self.bounce_owner(r)
 def run(self):
  self.begin()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()

def Board(c,name,mode,owner,*args,**kwargs):return (_EarlyBoard if mode in EARLY_MODES[c][owner] else PilotBoard)(c,name,mode,owner,*args,**kwargs)

# One disjoint fixed-opponent donation control; complete follower matrix held.
_PilotFactory=Board
PILOT_IDS=tuple(MODES)
OFFERING=16125
FOLLOWER_CONTROLS={OFFERING:'donate_0'}
CONTROLS.update(FOLLOWER_CONTROLS)
MODES[OFFERING]={0:('donate',),1:()}
GAPS[OFFERING]=list(GAPS[DONATE])+['Harmless Offering is a2R Sorcery with target OPPONENT, unlike Donate2U any player. Actual source target_opponent populates player slot0 without a player chooser, then the one controlled permanent is selected at slot1. Only this measured-source positive control is enrolled before capture; no generic selector probe, self-recipient or presumed AI branch. Complete negative/ownership/type/color/cleanup/replay follower matrix waits root calibration.']

class OfferingBoard(_EarlyBoard):
 def build(self):
  p,q=self.owner,self.foe;self.add('first','Grizzly Bears',p,'battlefield');self.tapped['first']=1;self.add('bounce','Boomerang',p,'hand')
  for player,names in ((p,['Plains','Island','Forest','Mountain']),(q,['Mountain','Forest','Island','Plains'])):
   for i,n in enumerate(names):self.add(f'deck{player}_{i}',n,player,'library')
 def cast_source(self):
  p=self.owner;self.fund(p,self.cost('source'));self.emit('choose_target',ref='first',player=p)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.resolve_plain();self.move('source','graveyard');self.transfer([('first',self.foe)]);self.done()

def Board(c,*args,**kwargs):return (OfferingBoard if c==OFFERING else _PilotFactory)(c,*args,**kwargs)

# Complete disjoint follower matrix, preserving the actual captured control.
_ControlOfferingBoard=OfferingBoard
_BeforeFullOffering=Board
OFFERING_MATRIX=('land','artifact','foreign_owned','target_bounced','players_shroud','own_player_shroud','own_hexproof','no_owned_permanent','red_protection','blue_protection','cleanup','countered','short','replay')
MODES[OFFERING]={p:('donate',)+OFFERING_MATRIX for p in (0,1)}

class FullOfferingBoard(PilotBoard):
 def build(self):
  # Reuse only the independent donor-world construction; Source's physical
  # name/Oracle/registry/cost and native callback remain Harmless Offering.
  actual=self.csvid;self.csvid=DONATE
  try:super().build()
  finally:self.csvid=actual
  p,q,k=self.owner,self.foe,self.mode
  if k=='players_shroud':
   self.objects.pop('own_mask');self.setup=[x for x in self.setup if x[0]!='own_mask']
  if k=='own_player_shroud':self.add('own_mask','Ivory Mask',p,'battlefield')
  if k in ('own_hexproof','red_protection','blue_protection'):
   name={'own_hexproof':'Gladecover Scout','red_protection':'Voice of Law','blue_protection':'Voice of Reason'}[k]
   self.objects['first']['name']=name;self.setup=[(r,seat,z,self.rows[name]['csvid'] if r=='first' else c,f) for r,seat,z,c,f in self.setup]
  if k=='own_hexproof':
   self.objects['bounce']['player']=q;self.owners['bounce']=q;self.setup=[(r,q if r=='bounce' else seat,z,c,f) for r,seat,z,c,f in self.setup]
  if k=='no_owned_permanent':
   self.objects['first']['player']=q;self.owners['first']=q;self.setup=[(r,q if r=='first' else seat,z,c,f) for r,seat,z,c,f in self.setup]
  if k in ('red_protection','blue_protection'):self.add('comparison','Donate',p,'hand')
 def pending_source(self):
  p=self.owner;self.fund(p,self.cost('source'));self.emit('choose_target',ref='first',player=p);self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO)
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def transfer_effect(self):self.transfer([('first',self.foe)])
 def reject(self,r,fee):
  p=self.owner;self.fund(p,fee);self.emit('cast',ref=r,value=0);self.emit('require_card',ref=r,prop='in_hand',value=1);self.mana('assert_mana',p,fee);self.fund(p,ZERO);self.done()
 def blue_comparison(self):
  p=self.owner;self.fund(p,self.cost('comparison'));self.emit('choose_player',player=p,value=self.foe);self.emit('choose_target',ref='first',player=p);self.emit('cast',ref='comparison',value=1);self.move('comparison','stack');self.wallet[p]=list(ZERO)
  self.emit('require_card',ref='comparison',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.resolve_plain();self.move('comparison','graveyard');self.transfer_effect();self.done()
 def scene(self):
  p,k=self.owner,self.mode
  if k=='short':
   self.done();fee=self.cost('source');fee[4]-=1;assert fee[4]>=0;self.reject('source',fee);return
  if k=='no_owned_permanent':self.done();self.reject('source',self.cost('source'));return
  if k=='red_protection':
   # Only the red-protected creature is an owned battlefield permanent.
   # Red Source cannot target it; actual blue Donate can, under the same board.
   self.done();self.reject('source',self.cost('source'));self.blue_comparison();self.bounce_owner('first');return
  if k=='blue_protection':
   # Blue Donate is genuinely unable to select the only controlled permanent.
   # Red Source then really transfers that same physical proBlue creature.
   self.done();self.reject('comparison',self.cost('comparison'));self.pending_source();self.resolve_plain();self.move('source','graveyard');self.transfer_effect();self.done();return
  super().scene()

def Board(c,name,mode,owner,*args,**kwargs):
 if c==OFFERING:return (_ControlOfferingBoard if mode=='donate' else FullOfferingBoard)(c,name,mode,owner,*args,**kwargs)
 return _BeforeFullOffering(c,name,mode,owner,*args,**kwargs)
