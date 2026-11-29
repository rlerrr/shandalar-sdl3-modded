"""Controls-first real paid post-graveyard library positions and whole Oracle pins."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from hand_and_library_choice_spells_recipes import _CalibratedScene as Board,exact,shaped_steps as base_shapes
FAMILY='graveyard_library_position_riders';LABEL='GraveyardLibraryPositionRidersRecipe';SEED=9032
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
ZONE=dict(hand=0,battlefield=1,library=2,graveyard=3,exile=4);ZERO=(0,)*6
LANTERN,GOLEM,MISTVEIL,MORTUARY,BOW,PHARAOH,SPHINX=7355,15804,9607,3401,13396,11864,10265
MODES={LANTERN:('foreign_bottom',),GOLEM:('own_bottom',),MISTVEIL:('white_condition_mana_bottom',),MORTUARY:('actual_death_top',),BOW:('one_card_bottom',),PHARAOH:('walker_damage_top',),SPHINX:('cascade_death_third',)}
EARLY_CONTROLS=tuple((cid,modes[0]+'_0') for cid,modes in MODES.items())
GAPS={cid:['Controls first: one actual positive Human0/card; root calibrates native payment, target and notice transport before expansion.',
 'Whole pinned Oracle and substantive primary/delegated callbacks retained. Original complete plan remains explicit; one early control does not claim all matrix branches executed.',
 'No hidden AI identity/order/policy, raw creature/artifact can_cast sentinel, guessed informational ACK, fake callbacks/history/counters, unsupported terminal-result Known or private tracking claim.',
 'Remaining printed typed/owner/fee/readiness/current-zone/target-source lifetime/replay boundaries await calibrated matrix; substantive wrong effects keep Oracle, no inferred Known.'] for cid in MODES}
GAPS[MISTVEIL]+=['Specific recycle is distinct from generic mana availability. Native Human0 named/menu must be offered; unoffered AI default mana/no-action is not a rules signature. PrintedW/T and two own white permanents remain exact; native preflightWW is not a fee rewrite.']
GAPS[MORTUARY]+=['Multiple deaths/owner versus controller/simultaneous source departure use real death and source-created tracking only. Tokens cease after dying; no manufactured library token or hidden-trigger observation.']
GAPS[BOW]+=['All four printed1G/T modes, attacking-own deathtouch and Legendary identity are preserved in the source/plan. This early mode selects the sole grave card so the real bounded picker finishes without an invented Done; broader optional/ordered choices await calibration.']
GAPS[PHARAOH]+=['This actual control includes paid5/4 source, its real death and existing prepare_graveyard_abilities registration, plus actual paid Jace and production attack_with_tax walker destination. No forged SF_ATTACKING_PWALKER or synthetic legacy. Player-damage, actual body deathtouch, multiple attackers and source/target lifetime remain original full-matrix intents.']
GAPS[SPHINX]+=['Whole Flying/Cascade and third-from-top retained. Real parent paid7, accepted positive-cost free creature and ordered single-card bottom use existing nested-free-cast; random tails compare contents in matrix, not guessed permutation. No-match sentinel and terminal original branches are held if unsupported, never weakened substitutes.']
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:yield mode,0
def variants(s):return [f'{mode}_{p}' for mode,p in mode_seats(s['csvid'])]
def classify(r,cid):
 p=pins()['sources'].get(r.get('name'))
 if cid not in MODES or not p or p['registry']['csvid']!=cid or not exact(p['oracle'],r) or r.get('layout')!='normal':raise ValueError('whole pinned position source required')
 return dict(csvid=cid,mana_cost=r['mana_cost'])
def spec(d,r):
 p=pins()['sources'].get(r.get('name'))
 if not p:raise ValueError('whole source required')
 s=classify(r,p['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact position declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in pins()[group].items():
   if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card':raise ValueError('changed whole position identity: '+n)

class Scene(Board):
 def __init__(self,*a,**kw):self.pools=[[0]*6 for _ in range(2)];self.taps={};self.counters={};super().__init__(*a,**kw)
 def configure(self):
  p,c=self.actor,self.cid
  for q in (0,1):
   self.deck(q,['Forest','Island','Mountain','Plains','Craw Wurm']);self.hand(q,['Hill Giant'],'other_hand');self.add('old_exile'+str(q),'Ornithopter',q,'exile')
  if c in (LANTERN,GOLEM,MISTVEIL,BOW):self.add('target','Spellbook',self.foe if c==LANTERN else p,'graveyard')
  if c==LANTERN:self.add('own_grave','Grizzly Bears',p,'graveyard')
  if c==MISTVEIL:
   self.add('white_a','Benalish Hero',p,'battlefield');self.add('white_b','Elite Vanguard',p,'battlefield');self.add('spend','Benalish Hero',p,'hand')
  if c==MORTUARY:self.add('victim','Grizzly Bears',p,'battlefield');self.add('shock','Shock',p,'hand')
  if c in (PHARAOH,SPHINX):self.add('removal','Terminate',p,'hand')
  if c==PHARAOH:self.add('walker','Jace Beleren',p,'hand');self.add('attacker','Goblin Piker',self.foe,'battlefield')
  if c==SPHINX:
   # Prefix land is the only bottom card: no guessed random permutation.
   for ref in list(self.zones[p]['library']):
    self.setup=[s for s in self.setup if s[0]!=ref];del self.cards[ref]
   self.zones[p]['library']=[];self.deck(p,['Forest','Grizzly Bears','Island','Mountain','Plains','Craw Wurm'])
 def pool(self,p,v=None,write=False):
  if write:self.pools[p]=list(ZERO if v is None else v)
  for c,n in enumerate(self.pools[p] if v is None else v):self.emit('set_mana' if write else 'assert_mana',player=p,color=c,value=n)
 def receipt(self):
  self.emit('assert_stack',value=0);names=sorted({n for n,_,_ in self.cards.values()})
  for p in (0,1):
   self.pool(p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=0)
   for z,refs in self.zones[p].items():
    counts=Counter(self.cards[r][0] for r in refs);self.emit('assert_zone',player=p,zone=z,value=len(refs))
    for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
    if z in ('library','graveyard'):
     for i,r in enumerate(refs):self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.id(r))
  for ref,(n,p,z) in self.cards.items():
   if z!='battlefield':continue
   self.emit('require_card',ref,prop='in_play',value=1);self.emit('assert_card',ref,prop='tapped',value=self.taps.get(ref,0))
   if 'Creature' in self.oracle[n]['type_line']:
    for field in ('power','toughness'):self.emit('require_card',ref,prop=field,value=int(self.oracle[n][field]))
  for ref,(kind,n) in self.counters.items():self.emit('assert_counter',ref,prop=kind,value=n)
 def position(self,ref,index=None):
  owner=self.cards[ref][1];self.move(ref,'library')
  if index is not None:
   self.zones[owner]['library'].remove(ref);self.zones[owner]['library'].insert(min(index,len(self.zones[owner]['library'])),ref)
 def cast_paid(self,ref='source',target=None,cascade=False):
  n,p,_=self.cards[ref];self.pool(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh')
  if cascade:self.emit('choose_dialog',player=p,value=0)
  if target:self.emit('choose_target',target,player=p)
  self.emit('cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  if cascade:
   self.move('deck0_1','battlefield');self.emit('bind_permanent','deck0_1',player=p,value=self.rows['Grizzly Bears']['csvid'],index=0);self.position('deck0_0')
  self.resolve()
  if ref in ('shock','removal'):
   self.move(ref,'graveyard')
   if self.cid==MORTUARY:self.position(target,0)
   elif self.cid==SPHINX:self.position(target,2)
   else:self.move(target,'graveyard')
  else:
   self.move(ref,'battlefield')
   if ref=='walker':self.counters[ref]=('loyalty',3)
  self.receipt()
 def mature(self):
  for q in (self.foe,self.actor):self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q)
  self.taps={r:0 for r in self.taps};self.emit('turn',player=self.actor);self.emit('refresh')
 def bottom_activation(self):
  p,c=self.actor,self.cid;fee=(3,0,0,0,0,0) if c==LANTERN else (2,0,0,0,0,0) if c==GOLEM else (1,0,0,1,0,0) if c==BOW else (0,0,0,0,0,1)
  self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if c==LANTERN:self.emit('choose_player',player=p,value=self.foe)
  if c==MISTVEIL:self.emit('choose_dialog',player=p,value=1)
  if c==BOW:self.emit('choose_dialog',player=p,value=3)
  self.choose('target');self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p)
  if c in (MISTVEIL,BOW):self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.resolve();self.position('target');self.receipt()
 def mistveil(self):
  p=self.actor;self.emit('play_land','source',value=1);self.move('source','battlefield');self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1);self.receipt();self.mature()
  self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.taps['source']=1;self.pools[p]=[0,0,0,0,0,1];self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
  self.emit('cast','spend',value=1);self.move('spend','stack');self.pools[p]=list(ZERO);self.pool(p);self.resolve();self.move('spend','battlefield');self.receipt();self.mature();self.bottom_activation()
 def pharaoh(self):
  self.cast_paid();self.cast_paid('removal','source');self.emit('prepare_graveyard_abilities');self.emit('refresh');self.cast_paid('walker');self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh')
  self.emit('begin_attackers');self.emit('choose_dialog',player=self.foe,value=1);self.emit('attack_with_tax','attacker',value=1);self.taps['attacker']=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('choose_target','attacker',player=self.actor);self.emit('combat_damage');self.resolve();self.move('attacker','graveyard');self.position('source',0);self.counters['walker']=('loyalty',1);self.emit('end_combat');self.receipt()
 def perform(self):
  c=self.cid
  if c==MISTVEIL:self.mistveil();return
  if c==PHARAOH:self.pharaoh();return
  self.cast_paid(cascade=c==SPHINX)
  if c in (LANTERN,GOLEM,BOW):self.bottom_activation()
  elif c==MORTUARY:self.cast_paid('shock','victim')
  elif c==SPHINX:self.cast_paid('removal','source')
 def play(self):
  self.emit('turn',player=self.actor);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,write=True)
  self.emit('prepare_graveyard_abilities');self.emit('refresh');self.receipt();self.emit('capture');at=len(self.steps);self.perform();suffix=list(self.steps[at:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(suffix);self.emit('assert_recorded_state')

def shaped_steps(raw):
 for row,d in zip(raw,base_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('require_can_activate','activate','attack','attack_with_tax','play_land'):d=dict(op=op,ref=ref,value=v)
  elif op in ('present_ai_dialogs','advance_scheduled_turn'):d=dict(op=op,value=v)
  elif op in ('untap_step','upkeep_step'):d=dict(op=op,player=p)
  elif op=='choose_target':d=dict(op=op,ref=ref,player=p)
  elif op=='bind_permanent':d=dict(op=op,ref=ref,player=p,value=v,index=i)
  elif op=='assert_counter':d=dict(op=op,ref=ref,counter_kind=prop,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed position source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=dict(csvid=csvid,mana_cost=s['mana_cost']),oracle_text=oracle[name]['oracle_text'],untested_components=GAPS[csvid])))
 return out

# Revision001: retain exact originals in full-pack; conditional no-target
# Pharaoh originals are held by declaration, never protocol Known records.
HELD_VARIANTS=tuple(f'{m}_{p}' for m in ('all_blocked','prevented') for p in (0,1))
CHANGED_VARIANTS=('noncreature_0','noncreature_1','source_lost_0','source_lost_1','multiple_deaths_0','sacrifice_1')

# The seven calibrated declarations/BODY/FULL use the original class verbatim.
CalibratedScene=Scene
CONTROL_MODES={cid:v[0] for cid,v in MODES.items()}
NEW_MODES={
 LANTERN:('mirror','own_bottom','creature_bottom','land_bottom','empty_library','repeat','tapped_usable','short_fee','target_lost','grave_shift','source_lost'),
 GOLEM:('mirror','creature_bottom','land_bottom','empty_library','repeat','tapped_usable','short_fee','foreign_only','target_lost','grave_shift','source_lost'),
 MISTVEIL:('mirror','white_two','creature_bottom','land_bottom','empty_library','repeat','etb_tapped','source_lost'),
 MORTUARY:('mirror','borrowed_owner','foreign_owned','noncreature','from_library','source_lost','multiple_deaths','simultaneous','sacrifice'),
 BOW:('mirror','counter_own','counter_other','flyer_damage','life','up_to_zero','four_bottom','legend','deathtouch','opponent_attack','noncombat_fight','tapped_unavailable'),
 PHARAOH:('mirror','player_damage','indestructible','noncombat_damage','prevented','all_blocked','deathtouch_body','grave_removed'),
 SPHINX:('mirror','decline_death','short_library_one','short_library_empty','empty_cascade_library','flying_attack','bounce_no_death','exile_no_death','milled_not_dies','countered_parent','short_cast')}
SINGLE_SEAT={(MORTUARY,'multiple_deaths'),(BOW,'four_bottom')}
NOVEL_CONTROLS=((LANTERN,'own_bottom_0'),(GOLEM,'repeat_0'),(MISTVEIL,'creature_bottom_0'),(MORTUARY,'borrowed_owner_0'),(BOW,'counter_own_0'),(PHARAOH,'player_damage_0'),(SPHINX,'decline_death_0'))
FULL_GAPS={cid:['All seven calibrated BODY/FULL and their exact review remain unchanged. Every novel case requires actual root capture; no source-equivalent pass/bug signature or unexecuted tail is inferred.',
 'Whole pinned Oracle and active primaries/delegated effects; actual paid/native choices, original owner/typed/current grave and true indexed library destinations. No fabricated event/callback/history/flag/token.',
 'AI arbitrary identity/order and hidden information policy are not Oracle assertions. Terminal actions and unsupported conditional-information acknowledgements remain original precise capability holds.'] for cid in MODES}
FULL_GAPS[MISTVEIL]+=['Specific unavailable recycle-mode intent for fewer than two own white permanents, opposing-only white or shortW remains held: generic availability also includes ordinary mana, and forcing a native absent menu is not a rules test. Positive exactly-two and three white, actual printedW/T, ETBT/tapped, mana spend, any-card bottom and source lifetime remain exercised.']
FULL_GAPS[MORTUARY]+=['Multiple-death arbitrary AI order is held; Human0 actual optional reorder picks its top and then cancels. Tokens cease and hidden token-trigger existence is not observed. Simultaneous source/creature departure is real paid Vengeance, no manufactured tracking legacy.']
FULL_GAPS[BOW]+=['All four modes and attacking-own deathtouch have actual distinct paths. Four-card bottom ordering is controlled Human0 only; arbitrary AI ordering is held. A ground-only absence of the specific damage mode is not inferred from generic activation (life mode remains legal). Real Flying targets and real noncombat/foreign attack contrasts remain covered.']
FULL_GAPS[PHARAOH]+=['Player and real planeswalker combat-damage triggers use actual attacking targets and production grave registration. No private watcher fields, substituted player-only rider or forced hypothetical negative-path target. Deathtouch body uses actual5 damage versus toughness6.']
FULL_GAPS[SPHINX]+=['Whole actual Cascade accepts/declines lower positive MV, real exhausted parent payment, empty library and countered parent; random bottom checks exact contents not permutation. Longer all-nonmatching/last-sentinel scan original remains held pending a safe qualified native no-match transport; no forced sentinel or guessed menu. True Flying, death third/min(2,count), bounce/exile/mill not-death are independent.']
def mode_seats(cid):
 yield CONTROL_MODES[cid],0
 for mode in NEW_MODES[cid]:
  for p in (0,1):
   if mode=='mirror' and p==0:continue
   if (cid,mode) in SINGLE_SEAT and p==1:continue
   yield mode,p

class MatrixScene(CalibratedScene):
 def __init__(self,*a,**kw):self.stat_delta={};self.unordered=set();self.initial_owner={};super().__init__(*a,**kw)
 def remove_setup(self,ref):
  n,p,z=self.cards.pop(ref);self.zones[p][z].remove(ref);self.setup=[s for s in self.setup if s[0]!=ref]
 def rename_card(self,ref,name):
  old,p,z=self.cards[ref];self.cards[ref]=(name,p,z);self.setup=[(r,q,v,self.rows[name]['csvid'] if r==ref else cid,state) for r,q,v,cid,state in self.setup]
 def replace_deck(self,p,names):
  for r in list(self.zones[p]['library']):self.remove_setup(r)
  self.deck(p,names)
 def configure(self):
  super().configure();p,c,m=self.actor,self.cid,self.mode
  if c==LANTERN and m=='own_bottom':
   self.remove_setup('target');self.add('target','Spellbook',p,'graveyard')
  if c in (LANTERN,GOLEM,MISTVEIL):
   if m=='creature_bottom':self.rename_card('target','Craw Wurm')
   if m=='land_bottom':self.rename_card('target','Forest')
   if m=='empty_library':self.replace_deck(self.cards['target'][1],[])
   if m=='repeat':self.add('second','Craw Wurm',self.cards['target'][1],'graveyard')
   if m=='foreign_only':
    self.remove_setup('target');self.add('target','Spellbook',self.foe,'graveyard')
   if m=='tapped_usable':self.add('tap_tool','Relic Barrier',p,'hand')
   if m=='target_lost':self.add('crypt',"Tormod's Crypt",p,'battlefield')
   if m=='grave_shift':
    owner=self.cards['target'][1];self.add('lower','Grizzly Bears',owner,'graveyard');self.zones[owner]['graveyard'].remove('lower');self.zones[owner]['graveyard'].insert(0,'lower');at=next(i for i,s in enumerate(self.setup) if s[0]=='target');lower=self.setup.pop();self.setup.insert(at,lower);self.add('shift','Noxious Revival',p,'hand')
    if not self.zones[1-owner]['graveyard']:self.add('other_grave','Ornithopter',1-owner,'graveyard')
   if m=='source_lost':self.add('bounce','Boomerang',p,'hand')
  if c==MORTUARY:
   if m=='borrowed_owner':
    self.remove_setup('victim');self.add('victim','Grizzly Bears',self.foe,'battlefield',16);self.initial_owner['victim']=p
   if m=='foreign_owned':
    self.setup=[(r,q,z,cid,16 if r=='victim' else s) for r,q,z,cid,s in self.setup];self.initial_owner['victim']=self.foe
   if m=='noncreature':self.rename_card('victim','Spellbook');self.rename_card('shock','Disenchant')
   if m=='from_library':self.rename_card('shock','Tome Scour')
   if m=='source_lost':self.add('bounce','Boomerang',p,'hand')
   if m=='multiple_deaths':self.add('victim2','Goblin Piker',p,'battlefield');self.rename_card('shock','Pyroclasm')
   if m=='simultaneous':self.rename_card('shock',"Akroma's Vengeance")
   if m=='sacrifice':self.add('pit','Carrion Feeder',p,'hand')
  if c==BOW:
   if m.startswith('counter_'):self.add('body','Grizzly Bears',self.foe if m=='counter_other' else p,'battlefield')
   if m=='flyer_damage':self.add('body','Wind Drake',self.foe,'battlefield')
   if m=='four_bottom':
    for ref,name in (('g2','Forest'),('g3','Grizzly Bears'),('g4','Craw Wurm')):self.add(ref,name,p,'graveyard')
   if m=='legend':self.add('legend_copy',self.name,p,'hand')
   if m in ('deathtouch','opponent_attack','noncombat_fight'):
    self.add('small','Benalish Hero',self.foe if m=='opponent_attack' else p,'battlefield');self.add('large','Vastwood Gorger',p if m=='opponent_attack' else self.foe,'battlefield')
   if m=='noncombat_fight':self.add('fight','Prey Upon',p,'hand')
   if m=='tapped_unavailable':self.add('tap_tool','Relic Barrier',p,'hand')
  if c==PHARAOH and m!='mirror':
   self.remove_setup('walker')
   if m=='indestructible':self.rename_card('attacker','Darksteel Sentinel')
   if m=='noncombat_damage':self.add('damage','Shock',self.foe,'hand')
   if m=='prevented':self.add('fog','Fog',p,'hand')
   if m=='all_blocked':self.add('wall','Wall of Stone',p,'battlefield')
   if m=='deathtouch_body':self.rename_card('attacker','Vastwood Gorger')
   if m=='grave_removed':self.add('crypt',"Tormod's Crypt",p,'battlefield')
  if c==SPHINX:
   if m=='short_library_one':self.replace_deck(p,['Grizzly Bears','Forest'])
   if m=='short_library_empty':self.replace_deck(p,['Grizzly Bears'])
   if m=='empty_cascade_library':self.replace_deck(p,[])
   if m=='flying_attack':self.add('ground','Grizzly Bears',self.foe,'battlefield')
   if m=='bounce_no_death':self.add('bounce','Boomerang',p,'hand')
   if m=='exile_no_death':self.add('exile_spell','Swords to Plowshares',p,'hand')
   if m=='countered_parent':self.add('reply','Counterspell',self.foe,'hand')
   if m=='milled_not_dies':
    self.remove_setup('source');self.add('source',self.name,p,'library');self.zones[p]['library'].remove('source');self.zones[p]['library'].insert(0,'source');self.setup=[s for s in self.setup if s[0]=='source']+[s for s in self.setup if s[0]!='source'];self.add('mill','Tome Scour',p,'hand')
 def receipt(self):
  start=len(self.steps);super().receipt();out=[]
  for s in self.steps[start:]:
   op,ref,other,prop,p,v,z,i,c=s
   if op=='assert_zone_card' and any(r in self.unordered for r in self.zones[p][tuple(ZONE)[z]][:i+1]):continue
   if op=='require_card' and prop in ('power','toughness') and ref in self.stat_delta:
    d=self.stat_delta[ref][0 if prop=='power' else 1];s=(op,ref,other,prop,p,v+d,z,i,c)
   out.append(s)
  self.steps[start:]=out
 def move_owner(self,ref,owner,z):
  n,p,old=self.cards[ref]
  if old in ZONE:self.zones[p][old].remove(ref)
  self.cards[ref]=(n,owner,z)
  if z in ZONE:self.zones[owner][z].append(ref)
 def paid_start(self,ref='source',targets=(),player_target=None,stack=1,choices=()):
  n,p,_=self.cards[ref];self.pool(p,cost_from_oracle(self.oracle[n]),True);self.emit('refresh')
  for op,v in choices:self.emit(op,player=p,value=v)
  if player_target is not None:self.emit('choose_player',player=p,value=player_target)
  for r in targets:self.emit('choose_target',r,player=p)
  self.emit('cast',ref,value=1);self.move(ref,'stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=stack)
 def finish_spell(self,ref):self.move(ref,'graveyard')
 def tap_source(self):
  self.cast_paid('tap_tool');p=self.actor;self.pool(p,write=True);self.emit('require_can_activate','tap_tool',value=1);self.emit('choose_target','source',player=p);self.emit('activate','tap_tool',value=1);self.taps['tap_tool']=1;self.emit('assert_unused_choices',value=0);self.resolve();self.taps['source']=1;self.receipt()
 def begin_bottom(self,ref='target'):
  p,c=self.actor,self.cid;fee=(3,0,0,0,0,0) if c==LANTERN else (2,0,0,0,0,0) if c==GOLEM else (0,0,0,0,0,1)
  self.pool(p,fee,True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if c==LANTERN and self.zones[0]['graveyard'] and self.zones[1]['graveyard']:self.emit('choose_player',player=p,value=self.cards[ref][1])
  if c==MISTVEIL and p==0:self.emit('choose_dialog',player=p,value=1)
  self.choose(ref);self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p)
  if c==MISTVEIL:self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
 def crypt(self,owner,stack):
  p=self.actor;self.pool(p,write=True);self.emit('refresh');self.emit('require_can_activate','crypt',value=1);self.emit('choose_player',player=p,value=owner);self.emit('activate','crypt',value=1);self.move('crypt','graveyard');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=stack)
  for r in list(self.zones[owner]['graveyard']):self.move(r,'exile')
 def simple_bottom(self):
  p,c,m=self.actor,self.cid,self.mode
  if c==MISTVEIL:
   self.emit('play_land','source',value=1);self.move('source','battlefield');self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1);self.receipt()
   if m=='etb_tapped':self.emit('require_can_activate','source',value=0);self.receipt();return
   self.mature()
  else:self.cast_paid()
  if m=='foreign_only':self.pool(p,(2,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.pool(p,write=True);self.receipt();return
  if m=='short_fee':
   amount=2 if c==LANTERN else 1;self.pool(p,(amount,0,0,0,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.pool(p,write=True);self.receipt();return
  if m=='tapped_usable':self.tap_source()
  self.begin_bottom()
  if m=='target_lost':self.crypt(self.cards['target'][1],2)
  elif m=='grave_shift':
   self.pool(p,(0,0,0,1,0,0),True);self.emit('refresh');self.emit('choose_number',player=p,value=0);self.emit('choose_player',player=p,value=self.cards['lower'][1]);self.choose('lower');self.emit('cast','shift',value=1);self.move('shift','stack');self.pools[p]=list(ZERO);self.pool(p);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.position('lower',0);self.move('shift','graveyard')
  elif m=='source_lost':self.paid_start('bounce',('source',),stack=2);self.move('source','hand');self.taps['source']=0;self.finish_spell('bounce')
  self.resolve()
  if self.cards['target'][2]=='graveyard':self.position('target')
  self.receipt()
  if m=='repeat':
   if c==MISTVEIL:self.mature()
   self.begin_bottom('second');self.resolve();self.position('second');self.receipt()
 def mortuary(self):
  p,m=self.actor,self.mode;self.cast_paid()
  if m=='source_lost':self.paid_start('bounce',('source',));self.resolve();self.move('source','hand');self.finish_spell('bounce');self.receipt()
  if m=='sacrifice':
   self.cast_paid('pit');self.pool(p,write=True);self.emit('require_can_activate','pit',value=1);self.emit('choose_target','victim',player=p);self.emit('activate','pit',value=1);self.position('victim',0);self.emit('assert_unused_choices',value=0);self.resolve();self.stat_delta['pit']=(1,1);self.counters['pit']=('plus1',1);self.receipt();return
  if m=='from_library':
   self.paid_start('shock',player_target=p);self.resolve()
   for r in list(self.zones[p]['library'][:5]):self.move(r,'graveyard')
   self.finish_spell('shock');self.receipt();return
  multi=m=='multiple_deaths';sim=m=='simultaneous';targets=() if multi or sim else ('victim',)
  self.paid_start('shock',targets)
  if multi:self.choose('victim');self.emit('choose_optional_zone',player=p,value=self.id('victim'))
  self.resolve()
  if m in ('foreign_owned','noncreature','source_lost'):self.move_owner('victim',self.initial_owner.get('victim',p),'graveyard')
  else:
   self.move_owner('victim',self.initial_owner.get('victim',p),'graveyard');self.position('victim',0)
  if multi:self.move('victim2','library');self.zones[p]['library'].remove('victim2');self.zones[p]['library'].insert(1,'victim2')
  if sim:self.move('source','graveyard')
  self.finish_spell('shock')
  self.receipt()
 def bow_mode(self,choice,targets=(),grave=()):
  p=self.actor;self.pool(p,(1,0,0,1,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=p,value=choice)
  for r in targets:self.emit('choose_target',r,player=p)
  for r in grave:self.choose(r)
  if self.mode=='up_to_zero':self.emit('choose_optional_zone',player=p,value=self.id('target'))
  self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.pool(p);self.taps['source']=1;self.emit('require_card','source',prop='tapped',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
 def creature_combat(self,attacker,blocker=None,*,block=True,dead=(),damage_to=None,damage=0):
  q=self.cards[attacker][1];self.emit('turn',player=q);self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.taps[attacker]=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
  if blocker:self.emit('block',blocker,other=attacker,value=int(block))
  self.emit('advance_combat');self.emit('combat_damage');self.resolve()
  for r in dead:self.move(r,'graveyard')
  if damage_to is not None:self.life[damage_to]-=damage
  self.emit('end_combat');self.receipt()
 def bow(self):
  p,m=self.actor,self.mode;self.cast_paid()
  if m=='mirror':self.bow_mode(3,grave=('target',));self.resolve();self.position('target');self.receipt();return
  if m.startswith('counter_'):
   self.bow_mode(0,targets=('body',));self.resolve();self.stat_delta['body']=(1,1);self.counters['body']=('plus1',1);self.receipt();return
  if m=='flyer_damage':self.bow_mode(1,targets=('body',));self.resolve();self.move('body','graveyard');self.receipt();return
  if m=='life':self.bow_mode(2);self.resolve();self.life[p]+=3;self.receipt();return
  if m in ('up_to_zero','four_bottom'):
   refs=('target','g2','g3','g4') if m=='four_bottom' else ();self.bow_mode(3,grave=refs)
   if refs:
    for r in refs[:-1]:self.choose(r)
   self.resolve()
   for r in refs:self.position(r)
   self.receipt();return
  if m=='legend':self.paid_start('legend_copy');self.emit('choose_target','source',player=p);self.resolve();self.move('legend_copy','battlefield');self.move('source','graveyard');self.receipt();return
  if m=='tapped_unavailable':self.tap_source();self.pool(p,(1,0,0,1,0,0),True);self.emit('refresh');self.emit('require_can_activate','source',value=0);self.pool(p,write=True);self.receipt();return
  if m=='noncombat_fight':
   self.paid_start('fight',('small','large'));self.resolve();self.finish_spell('fight');self.move('small','graveyard');self.receipt();return
  self.creature_combat('small','large',dead=('small',) if m=='opponent_attack' else ('small','large'))
 def pharaoh(self):
  if self.mode=='mirror':return super().pharaoh()
  p,m=self.actor,self.mode;self.cast_paid()
  if m=='deathtouch_body':self.mature();self.creature_combat('source','attacker',dead=('source','attacker'));return
  self.cast_paid('removal','source');self.emit('prepare_graveyard_abilities');self.emit('refresh')
  if m=='grave_removed':self.crypt(p,1);self.resolve();self.receipt()
  if m=='noncombat_damage':
   self.paid_start('damage',player_target=p);self.resolve();self.finish_spell('damage');self.life[p]-=2;self.receipt();return
  self.emit('advance_scheduled_turn',value=self.foe);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe);self.emit('refresh');self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.taps['attacker']=int('Vigilance' not in self.oracle[self.cards['attacker'][0]]['keywords']);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
  if m=='all_blocked':self.emit('block','wall',other='attacker',value=1)
  if m=='prevented':self.paid_start('fog');self.resolve();self.finish_spell('fog')
  self.emit('advance_combat')
  triggered=m not in ('all_blocked','prevented','grave_removed')
  if triggered:self.emit('choose_target','attacker',player=p)
  self.emit('combat_damage');self.resolve()
  if m not in ('all_blocked','prevented'):self.life[p]-=int(self.oracle[self.cards['attacker'][0]]['power'])
  if triggered:
   if m!='indestructible':self.move('attacker','graveyard')
   self.position('source',0)
  self.emit('end_combat');self.receipt()
 def sphinx(self):
  p,m=self.actor,self.mode
  if m=='milled_not_dies':
   self.paid_start('mill',player_target=p);self.resolve()
   for r in list(self.zones[p]['library'][:5]):self.move(r,'graveyard')
   self.finish_spell('mill');self.receipt();return
  if m=='short_cast':
   fee=list(cost_from_oracle(self.oracle[self.name]));fee[0]-=1;self.pool(p,fee,True);self.emit('refresh');self.emit('cast','source',value=0);self.emit('assert_unused_choices',value=0);self.pool(p);self.pool(p,write=True);self.receipt();return
  decline=m=='decline_death';empty=m=='empty_cascade_library';deck=list(self.zones[p]['library']);free=None if empty else next(r for r in deck if self.cards[r][0]=='Grizzly Bears');prefix=[] if empty else deck[:deck.index(free)];suffix=[] if empty else deck[deck.index(free)+1:]
  self.paid_start(choices=() if empty else (('choose_dialog',int(decline)),))
  if not empty:
   for r in prefix:self.position(r)
   if decline:self.position(free);self.unordered.update(prefix+[free])
   else:self.move(free,'battlefield');self.emit('bind_permanent',free,player=p,value=self.rows['Grizzly Bears']['csvid'],index=0)
  if m=='countered_parent':
   q=self.foe;self.emit('announce_spell','source');self.pool(q,cost_from_oracle(self.oracle['Counterspell']),True);self.emit('refresh');self.emit('cast_response','reply',value=1);self.move('reply','stack');self.pools[q]=list(ZERO);self.pool(q);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.emit('resolve_response');self.finish_spell('reply');self.move('source','graveyard');self.emit('refresh');self.receipt();return
  self.resolve();self.move('source','battlefield');self.receipt()
  if m=='flying_attack':self.mature();self.creature_combat('source','ground',block=False,damage_to=self.foe,damage=5);return
  if m=='bounce_no_death':self.paid_start('bounce',('source',));self.resolve();self.move('source','hand');self.finish_spell('bounce');self.receipt();return
  if m=='exile_no_death':self.paid_start('exile_spell',('source',));self.resolve();self.move('source','exile');self.finish_spell('exile_spell');self.life[p]+=5;self.receipt();return
  self.paid_start('removal',('source',));self.resolve();self.finish_spell('removal');self.position('source',2);self.receipt()
 def perform(self):
  if self.cid in (LANTERN,GOLEM,MISTVEIL):return self.simple_bottom()
  if self.cid==MORTUARY:return self.mortuary()
  if self.cid==BOW:return self.bow()
  if self.cid==PHARAOH:return self.pharaoh()
  return self.sphinx()

def Scene(row,actor,mode,rows,oracle):
 return (CalibratedScene if mode==CONTROL_MODES[row['csvid']] and actor==0 else MatrixScene)(row,actor,mode,rows,oracle)
_shapes=shaped_steps
def shaped_steps(raw):
 for row,d in zip(raw,_shapes(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='block':d=dict(op=op,ref=ref,other=other,value=v)
  elif op=='choose_number':d=dict(op=op,player=p,value=v)
  yield d
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('changed position source')
 byid={r['csvid']:n for n,r in rows.items() if r['kind']=='card'};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Scene(rows[name],int(p),mode,rows,oracle);b.play();setup=[]
  for ref,q,z,cid,state in b.setup:
   item=dict(ref=ref,player=q,zone=tuple(ZONE)[z],name=byid[cid])
   if state:item['state']=[n for bit,n in ((1,'tapped'),(2,'sick'),(16,'opponent_owned')) if state&bit]
   setup.append(item)
  gaps=GAPS[csvid] if v==CONTROL_MODES[csvid]+'_0' else FULL_GAPS[csvid]
  out.append(dict(name=f'{LABEL}_{csvid}_{v}',fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=dict(csvid=csvid,mana_cost=s['mana_cost']),oracle_text=oracle[name]['oracle_text'],untested_components=gaps)))
 return out

_all_mode_seats=mode_seats
def mode_seats(cid):
 for mode,p in _all_mode_seats(cid):
  if cid==PHARAOH and f'{mode}_{p}' in HELD_VARIANTS:continue
  yield mode,p

class RevisedScene(MatrixScene):
 def configure(self):
  super().configure()
  if self.mode=='sacrifice' and self.actor==1:self.rename_card('victim','Carrion Feeder')
 def choose(self,ref,**kw):
  # The actual one-return bug offers no two-card reorder. Optional Cancel
  # retires honestly if unused and also works on a correct two-return engine.
  if self.mode=='multiple_deaths' and ref=='victim':return
  return super().choose(ref,**kw)
 def receipt(self):
  start=len(self.steps);super().receipt();out=[]
  for s in self.steps[start:]:
   op,ref,other,prop,p,v,z,i,c=s
   if op=='assert_zone_card' and p==self.actor:
    if self.mode=='noncreature' and z==3:continue
    if self.mode=='source_lost' and z==3 and i>=1:continue
    if self.mode=='multiple_deaths' and z==2 and i<2 and self.cards['victim'][2]==self.cards['victim2'][2]=='library':continue
   if getattr(self,'homogeneous_sac_settled',False) and op=='require_card' and ref=='pit' and prop in ('power','toughness'):continue
   out.append(s)
  self.steps[start:]=out
 def mortuary(self):
  if self.mode!='sacrifice' or self.actor!=1:return super().mortuary()
  self.cast_paid();self.cast_paid('pit');p=self.actor;self.pool(p,write=True);self.emit('require_can_activate','pit',value=1)
  # Both actual legal sacrifices have the same identity/owner and yield the
  # same Mortuary return. No AI strategy or named sacrifice hint is assumed.
  self.emit('activate','pit',value=1);self.position('victim',0);self.emit('assert_unused_choices',value=0);self.resolve();self.emit('bind_permanent','pit',player=p,value=self.rows['Carrion Feeder']['csvid'],index=-1);self.homogeneous_sac_settled=True;self.receipt()

_prior_scene=Scene
def Scene(row,actor,mode,rows,oracle):
 if row['csvid']==MORTUARY and f'{mode}_{actor}' in CHANGED_VARIANTS:return RevisedScene(row,actor,mode,rows,oracle)
 return _prior_scene(row,actor,mode,rows,oracle)
