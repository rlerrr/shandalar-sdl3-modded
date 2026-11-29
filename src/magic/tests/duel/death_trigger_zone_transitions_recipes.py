"""Whole pinned death-zone pilots, using real paid native actions and rebinds."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step,cost_from_oracle
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES

FAMILY='death_trigger_zone_transitions';PREFIX='DeathTriggerZoneTransitionsRecipe';SEED=9008
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
ATHREOS,PUCA,SLAVER,BETRAYAL,GIFT,SEIZE,HAAKON,GATE=13845,9493,12353,12737,13448,8123,8381,16914
MODES={ATHREOS:('return','pay','low_life','foreign_death','stolen','devotion_high','indestructible','replay'),
 PUCA:('copy_blue','copy_black','decline','unfunded','foreign','retained','replay'),
 SLAVER:('marked','unmarked','mark_expired','owner_grave','black_zombie','replay'),
 BETRAYAL:('foe','own','source_removed','missing_corpse','owner_grave','replay'),
 GIFT:('own','foreign_host','source_removed','host_removed_before_end','unbound','replay'),
 SEIZE:('initial','haunt_death','wrong_white','wrong_black','haunt_target_gone','spirit_flying','replay'),
 HAAKON:('grave_cast','hand_denied','knight_creature','knight_instant','nonknight','death','short_cost','replay'),
 GATE:('life_only','loot','foreign_death','token_death','gift_hand','gift_grave','gift_library','threshold_five','replay')}
MODELS={ATHREOS:'owner_death_unless_opponent_pay3_with_devotion_and_indestructible',PUCA:'paid_hybrid_death_copy_with_retained_copy_ability',SLAVER:'marked_death_control_return_black_zombie',BETRAYAL:'foreign_death_next_end_step_return_counter_black_zombie',GIFT:'owner_host_return_and_next_end_step_aura_reattachment',SEIZE:'restricted_removal_and_real_haunt_repetition_with_spirits',HAAKON:'native_paid_grave_cast_and_knight_permission_plus_death_loss',GATE:'nontoken_death_life_loot_and_real_six_creature_named_search'}
GAPS={c:['Two-player whole-card scope; multiplayer and arbitrary priority scheduling are unobserved. Native input policy is separate from Oracle legality.'] for c in MODES}
GAPS[ATHREOS]+=['Actual stolen creature owner/controller contrast is paid Control Magic; devotion is real colored permanents, not a setter.']
GAPS[PUCA]+=['Single-color hybrid pools offer a unique actual casting payment. Copy selection and retained ability use the actual native menu, not fabricated identity changes.']
GAPS[SLAVER]+=['Damage is settled through actual combat before death/return receipts; returned identity is physically rebound.']
GAPS[SEIZE]+=['Physical native Spirit identity and creator-derived white1/1/Flying are used. Potential five-versus-three-argument native target-predicate ABI mismatch is source evidence only until actual platform capture.']
GAPS[HAAKON]+=['Uses the actual native Rules Engine provider and its Play Haakon menu; the narrow instant/sorcery cast_graveyard wrapper is not an Oracle gate. Native casting resolves inside its menu callback; a separately addressable counter-response window is unobserved. Casting permissions from exile/library are not directly exercised; actual grave casting and hand denial are.']
GAPS[GATE]+=['Actual six-creature grave threshold is seeded legitimate zone state plus a real sixth death, not invented death history. God-Pharaoh\'s Gift is observed entering before its next combat trigger. Unique Forest discard uses the existing legal offered-card discard policy.']

class Board(PaidBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  super().__init__(c,name,mode,owner,rows,oracle);self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=mode=='devotion_high';self.haunted=False
  p,q,m=owner,self.foe,mode
  if c==HAAKON:
   if m!='hand_denied':self.setup[0]=('source',p,3,c,0);self.objects['source']['zone']='graveyard'
   if m in ('knight_creature','knight_instant'):self.add('knight','Silver Knight' if m=='knight_creature' else 'Nameless Inversion',p,'graveyard')
   if m=='nonknight':self.add('nonknight','Spellbook',p,'graveyard')
   self.add('victim','Sage of Lat-Nam',q,'battlefield');self.add('kill','Murder',p,'hand')
  elif c==SEIZE:
   self.add('victim','Alabaster Mage' if m=='wrong_white' else 'Bloodthrone Vampire' if m=='wrong_black' else 'Wirewood Elf',q,'battlefield')
   if m not in ('wrong_white','wrong_black'):
    self.add('haunted','Sage of Lat-Nam',q,'battlefield');self.add('second','Furnace Whelp',q,'battlefield');self.add('kill','Murder',p,'hand');self.add('bounce','Boomerang',p,'hand')
    self.add('blocker','Wild Mongrel',q,'battlefield')
  elif c==GIFT:
   self.add('host','Sage of Lat-Nam',q if m=='foreign_host' else p,'battlefield');self.add('victim','Wirewood Elf',q,'battlefield');self.add('kill','Murder',p,'hand');self.add('kill2','Murder',p,'hand');self.add('remove','Naturalize',p,'hand')
  elif c==GATE:
   self.add('victim','Sage of Lat-Nam',q if m=='foreign_death' else p,'battlefield');self.add('kill','Murder',p,'hand')
   for i in range(4):self.add('deck'+str(i),'Forest',p,'library')
   if m in ('gift_hand','gift_grave','gift_library','threshold_five'):
    for i in range(4 if m=='threshold_five' else 5):self.add('oldgrave'+str(i),'Furnace Whelp',p,'graveyard')
    self.add('gift',"God-Pharaoh's Gift",p,{'gift_hand':'hand','gift_grave':'graveyard','gift_library':'library','threshold_five':'hand'}[m])
   if m=='token_death':self.add('factory','Dragon Fodder',p,'hand')
  else:
   seat=q if c in (SLAVER,BETRAYAL) and m!='own' or c==ATHREOS and m=='foreign_death' or c==PUCA and m=='foreign' else p
   self.add('victim','Dazzling Ramparts' if c==SLAVER and m=='mark_expired' else 'Sage of Lat-Nam',seat,'battlefield');self.add('kill','Murder',p,'hand');self.add('kill2','Murder',p,'hand')
   if c in (ATHREOS,BETRAYAL):self.add('remove','Naturalize',p,'hand')
   if c==ATHREOS:
    if m=='devotion_high':self.add('devotion_b','Underworld Dreams',p,'battlefield');self.add('devotion_w','Ivory Mask',p,'battlefield')
    if m=='stolen':self.add('theft','Control Magic',q,'hand')
    self.add('probe','Murder',q,'hand')
   if c==PUCA:self.add('second','Furnace Whelp',q,'battlefield')
   if c==BETRAYAL and m=='missing_corpse':self.add('crypt',"Tormod's Crypt",p,'hand')
  self.setup=[(r,s,z,i,8 if z==1 else flags) for r,s,z,i,flags in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped[r]=0
 def add(self,ref,name,seat,zone,**kw):
  super().add(ref,name,seat,zone,**kw)
  if hasattr(self,'owners'):self.owners[ref]=seat
 def move(self,r,zone,controller=None):
  super().move(r,zone)
  if zone!='battlefield':self.objects[r]['player']=self.owners[r]
  elif controller is not None:self.objects[r]['player']=controller
 def alive(self,r):return self.objects[r]['zone']=='battlefield'
 def creature(self,r):return r in self.token_meta or 'Creature' in self.oracle[self.objects[r]['name']]['type_line'] and not(r=='source' and self.csvid==ATHREOS and not self.athreos_creature)
 def cost(self,r):
  if r=='source' and self.csvid==PUCA:return [1,2,0,0,0,0] if self.mode=='copy_black' else [1,0,2,0,0,0]
  return list(ZERO) if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}' else super().cost(r)
 def stats(self,r):
  if r in self.token_meta:a,b=self.token_meta[r]['power'],self.token_meta[r]['toughness']
  else:o=self.oracle[self.objects[r]['name']];a,b=int(o['power']),int(o['toughness'])
  x,y=self.buffs.get(r,(0,0));return a+x+self.plus.get(r,0),b+y+self.plus.get(r,0)
 def fund(self,p,pool):super().fund(p,pool);self.wallet[p]=list(pool)
 def receipts(self,pools=(ZERO,ZERO)):
  start=len(self.steps);super().receipts(pools)
  if self.csvid==ATHREOS and self.mode=='devotion_high':
   physical=self.rows['Athreos, God of Passage Incarnate']['csvid']
   for i in range(start,len(self.steps)):
    op,ref,other,prop,p,v,z,idx,col=self.steps[i]
    if op=='assert_zone_multiplicity' and p==self.owner and z==1 and idx==ATHREOS:self.steps[i]=(op,ref,other,prop,p,v,z,physical,col)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  for r,o in self.objects.items():
   if not self.alive(r):continue
   self.observe(r,'in_play',1)
   if r in self.tapped:self.observe(r,'tapped',self.tapped[r])
   if self.creature(r):
    a,b=self.stats(r);self.observe(r,'power',a);self.observe(r,'toughness',b)
    if r in self.plus:self.emit('assert_counter',ref=r,prop='plus1',value=self.plus[r])
    if r in self.damage:self.observe(r,'damage',self.damage[r])
   if r in self.zombies:
    color=sum({'B':2,'U':4,'G':8,'R':16,'W':32}[v] for v in self.oracle[o['name']]['colors'])|2
    self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='color',value=color);self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='subtype_Zombie',value=1)
 def finish(self):self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=0)
 def resolve_plain(self):self.emit('resolve');self.emit('refresh')
 def begin_cast(self,r,target=None):
  p=self.objects[r]['player'];self.fund(p,self.cost(r))
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p)
 def spell(self,r,target=None):self.begin_cast(r,target);self.resolve_plain();self.move(r,'graveyard')
 def rebind(self,r,controller):
  o=self.objects[r];self.move(r,'battlefield',controller);self.tapped[r]=0;self.damage.pop(r,None)
  self.emit('assert_zone_multiplicity',player=controller,zone=1,index=self.rows[o['name']]['csvid'],value=sum(x['name']==o['name'] and x['zone']=='battlefield' and x['player']==controller for x in self.objects.values()))
  self.emit('assert_unused_choices',value=0);self.emit('bind_permanent_copy',ref=r,player=controller,value=self.rows[o['name']]['csvid'],index=0)
 def endstep(self):self.emit('cleanup');self.emit('refresh');self.damage.clear();self.buffs.clear()
 def optional(self,ref='source'):
  if self.owner==0:self.emit('choose_trigger_source',ref=ref,player=self.owner)
 def initialise(self):
  self.emit('turn',player=self.owner);self.fund(0,ZERO);self.fund(1,ZERO)
  if self.csvid in (ATHREOS,PUCA):self.emit('present_ai_dialogs',value=1)
  if self.csvid==GATE:self.emit('discard_policy',value=1)
  if self.csvid==ATHREOS and self.mode=='low_life':self.life[self.foe]=2;self.emit('set_life',player=self.foe,value=2)
 def start_permanent(self):
  self.begin_cast('source','host' if self.csvid==GIFT else None);self.resolve_plain();self.move('source','battlefield');self.tapped['source']=0;self.state();self.finish()
 def athreos(self):
  p,q,m=self.owner,self.foe,self.mode;self.start_permanent();self.emit('can_target_creature',ref='probe',other='source',value=int(self.athreos_creature))
  if m=='devotion_high':return
  if m=='indestructible':self.spell('remove','source');self.state();self.finish();return
  if m=='stolen':
   self.begin_cast('theft','victim');self.resolve_plain();self.move('theft','battlefield');self.move('victim','battlefield',q);self.rebind('victim',q);self.state();self.finish()
  self.begin_cast('kill','victim')
  eligible=self.owners['victim']==p
  if eligible and m!='low_life':self.emit('choose_dialog',player=q,value=int(m=='pay'))
  self.resolve_plain();self.move('kill','graveyard');self.move('victim','graveyard')
  if eligible:
   if m=='pay':self.life[q]-=3
   else:self.move('victim','hand')
  if m=='stolen':self.move('theft','graveyard')
  self.state();self.finish()
 def puca(self):
  p,m=self.owner,self.mode;self.start_permanent()
  def copy_death(r,spell):
   self.begin_cast(spell,r);paid=m!='unfunded';self.fund(p,[int(paid),0,0,0,0,0])
   if paid:self.optional('retained_trigger' if r=='second' else 'source');self.emit('choose_dialog',player=p,value=int(m=='decline'))
   self.resolve_plain();self.move(spell,'graveyard');self.move(r,'graveyard')
   if paid and m!='decline':self.wallet[p]=list(ZERO);self.objects['source']['name']=self.objects[r]['name'];self.observe('source','csvid',self.rows[self.objects[r]['name']]['csvid'])
   self.state();self.finish()
  copy_death('victim','kill')
  if m=='retained':
   if p==0:self.emit('bind_internal_effect',ref='retained_trigger',player=p,value=903)
   copy_death('second','kill2')
 def slaver(self):
  p,q,m=self.owner,self.foe,self.mode;self.start_permanent()
  if m=='unmarked':self.spell('kill','victim');self.move('victim','graveyard');self.state();self.finish();return
  self.emit('advance_turn');self.emit('advance_turn');self.emit('turn',player=p);self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.emit('require_card',ref='source',prop='attacking',value=1);self.tapped['source']=1
  self.emit('finish_attackers');self.resolve_plain();self.finish();self.emit('begin_blockers');self.emit('block',ref='victim',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat')
  if m=='mark_expired':
   self.damage['victim']=3;self.damage['source']=0;self.state();self.finish();self.emit('advance_turn');self.emit('untap_step',player=q);self.emit('refresh');self.damage.clear();self.buffs.clear();self.spell('kill','victim');self.move('victim','graveyard');self.state();self.finish();return
  self.move('victim','graveyard');self.rebind('victim',p);self.zombies.add('victim');self.damage['source']=1;self.state();self.finish()
  if m=='owner_grave':self.spell('kill2','victim');self.move('victim','graveyard');self.state();self.finish()
 def betrayal(self):
  p,q,m=self.owner,self.foe,self.mode;self.start_permanent();self.spell('kill','victim');self.move('victim','graveyard');self.state();self.finish()
  if m=='source_removed':self.spell('remove','source');self.move('source','graveyard');self.state();self.finish()
  if m=='missing_corpse':
   self.begin_cast('crypt');self.resolve_plain();self.move('crypt','battlefield');self.emit('choose_player',player=p,value=q);self.emit('activate',ref='crypt',value=1);self.move('crypt','graveyard');self.resolve_plain();self.move('victim','exile');self.state();self.finish()
  self.endstep()
  if m not in ('own','missing_corpse'):self.rebind('victim',p);self.plus['victim']=1;self.zombies.add('victim')
  self.state();self.finish()
  if m=='owner_grave':self.spell('kill2','victim');self.move('victim','graveyard');self.state();self.finish();self.endstep();self.state();self.finish()
 def gift(self):
  p,m=self.owner,self.mode;self.start_permanent()
  if m=='source_removed':self.spell('remove','source');self.move('source','graveyard');self.state();self.finish()
  target='victim' if m=='unbound' else 'host';self.spell('kill',target);self.move(target,'graveyard')
  if target=='host' and m!='source_removed':self.move('source','graveyard');self.rebind('host',self.owners['host'])
  self.state();self.finish()
  if m=='host_removed_before_end':self.spell('kill2','host');self.move('host','graveyard');self.state();self.finish()
  returns=target=='host' and m not in ('source_removed','host_removed_before_end')
  if returns:self.emit('choose_target',ref='host',player=self.owners['host'])
  self.endstep()
  if returns:self.rebind('source',p)
  self.state();self.finish()
  if m=='own':
   # A second real death after delayed return proves that the Aura actually reattached.
   self.spell('kill2','host');self.move('host','graveyard');self.move('source','graveyard');self.rebind('host',self.owners['host']);self.state();self.finish();self.emit('choose_target',ref='host',player=self.owners['host']);self.endstep();self.rebind('source',p);self.state();self.finish()
 def make_tokens(self,name,qty,power,toughness,color,old_count=0):
  refs=[]
  for i in range(qty):
   r=f'{name.lower().replace(" ","_")}{len(self.token_meta)}';refs.append(r);self.objects[r]=dict(name=name,player=self.owner,zone='battlefield');self.owners[r]=self.owner;self.token_meta[r]=dict(power=power,toughness=toughness,color=color);self.tapped[r]=0
  self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=self.rows[name]['csvid'],value=old_count+qty);self.emit('assert_unused_choices',value=0)
  for i,r in enumerate(refs):
   self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows[name]['csvid'],index=old_count+i)
   for prop,value in (('token',1),('color',color),('artifact',0)):self.emit('assert_matching_permanents',player=self.owner,index=self.rows[name]['csvid'],prop=prop,value=value)
  return refs
 def seize(self):
  p,q,m=self.owner,self.foe,self.mode
  if m in ('wrong_white','wrong_black'):
   self.fund(p,self.cost('source'));self.emit('require_can_cast',ref='source',value=0);self.state();self.finish();return
  self.begin_cast('source','victim');self.emit('choose_target',ref='haunted',player=p);self.resolve_plain();self.move('victim','graveyard');self.move('source','exile');self.haunted=True;spirits=self.make_tokens('Spirit',1,1,1,32);self.state();self.finish()
  if m=='haunt_target_gone':self.spell('bounce','haunted');self.move('haunted','hand');self.state();self.finish();return
  if m=='spirit_flying':
   self.emit('advance_turn');self.emit('advance_turn');self.emit('turn',player=p);self.emit('begin_attackers');self.emit('attack',ref=spirits[0],value=1);self.tapped[spirits[0]]=1;self.emit('finish_attackers');self.resolve_plain();self.finish();self.emit('begin_blockers');self.emit('block',ref='blocker',other=spirits[0],value=0);self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.life[q]-=1;self.state();self.finish();return
  if m in ('haunt_death','replay'):
   self.begin_cast('kill','haunted');self.emit('choose_target',ref='second',player=p);self.resolve_plain();self.move('kill','graveyard');self.move('haunted','graveyard');self.move('second','graveyard');self.make_tokens('Spirit',1,1,1,32,old_count=1);self.state();self.finish()
 def haakon(self):
  p,m=self.owner,self.mode
  if m=='hand_denied':self.fund(p,self.cost('source'));self.emit('cast',ref='source',value=0);self.state();self.finish();return
  self.emit('prepare_graveyard_abilities');self.emit('bind_internal_effect',ref='rules',player=p,value=24922);self.fund(p,[0,2,0,0,0,0] if m=='short_cost' else self.cost('source'))
  self.emit('require_can_activate',ref='rules',value=int(m!='short_cost'))
  if m=='short_cost':self.state();self.finish();return
  self.emit('choose_dialog',player=p,value=1);self.emit('activate',ref='rules',value=1);self.wallet[p]=list(ZERO);self.resolve_plain();self.rebind('source',p);self.mana('assert_mana',p);self.state();self.finish()
  if m in ('knight_creature','knight_instant'):
   self.fund(p,self.cost('knight'));self.emit('choose_zone_card',player=p,value=self.rows[self.objects['knight']['name']]['csvid'])
   if m=='knight_instant':self.emit('choose_target',ref='victim',player=p)
   self.emit('activate',ref='source',value=1);self.wallet[p]=list(ZERO);self.resolve_plain()
   if m=='knight_creature':self.rebind('knight',p)
   else:self.move('victim','graveyard')
   self.state();self.finish()
  if m=='nonknight':self.fund(p,[3,0,0,0,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state();self.finish()
  if m=='death':self.spell('kill','source');self.move('source','graveyard');self.life[p]-=2;self.state();self.finish()
 def gate(self):
  p,q,m=self.owner,self.foe,self.mode;self.start_permanent();target='victim'
  if m=='token_death':
   self.spell('factory');tokens=self.make_tokens('Goblin',2,1,1,16);self.state();self.finish();target=tokens[0]
  self.begin_cast('kill',target);eligible=m not in ('foreign_death','token_death')
  if eligible:self.emit('choose_dialog',player=p,value=0 if m=='loot' else 1)
  self.resolve_plain();self.move('kill','graveyard');self.move(target,'ceased' if target in self.token_meta else 'graveyard')
  if eligible:
   self.life[p]+=1
   if m=='loot':r=self.library[p][0];self.move(r,'hand');self.move(r,'graveyard')
  self.state();self.finish()
  if m.startswith('gift_') or m=='threshold_five':
   self.fund(p,[2,0,0,0,0,0]);self.emit('require_can_activate',ref='source',value=int(m!='threshold_five'))
   if m=='threshold_five':self.state();self.finish();return
   self.emit('activate',ref='source',value=1);self.wallet[p]=list(ZERO);self.move('source','graveyard');self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.state()
   # Actual enums are HAND4, GRAVE2, LIBRARY1. A hand hit short-circuits
   # the native hand tutor and offers only the later library search. Keep
   # Oracle Gift-entry expectations; omit that genuinely unoffered intent.
   if m=='gift_hand':self.emit('choose_optional_zone',player=p,value=self.rows['Forest']['csvid'])
   else:
    self.emit('choose_zone_card',player=p,value=self.rows["God-Pharaoh's Gift"]['csvid'])
    if m=='gift_grave':self.emit('choose_optional_zone',player=p,value=self.rows['Forest']['csvid'])
   self.resolve_plain()
   if m in ('gift_hand','gift_grave'):self.emit('assert_forced_zone_choices',value=0)
   self.rebind('gift',p)
   if m=='gift_library':self.emit('assert_shuffle_count',player=p,value=1)
   self.state();self.finish()
 def run(self):
  self.initialise();method={ATHREOS:self.athreos,PUCA:self.puca,SLAVER:self.slaver,BETRAYAL:self.betrayal,GIFT:self.gift,SEIZE:self.seize,HAAKON:self.haakon,GATE:self.gate}[self.csvid]
  if self.mode=='replay':
   # Capture the fully initialized setup, then replay only real paid operations.
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);self.steps[cut:]=[('capture','','','',0,0,0,0,0)]+tail+[('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model=MODELS[c])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o):raise ValueError('Whole pinned normal death-zone primary required')
 return parameters(o,c)
def variants(shape):return [f'{mode}_{p}' for mode in MODES[shape['csvid']] for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'))
 if not p:raise ValueError('Pinned primary required')
 shape=classify(o,p['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or any(type(x)is not str for x in v) or len(v)!=len(set(v)) or set(v)-set(variants(shape)):raise ValueError('Exact declaration and explicit distinct variants required')
 return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))) or rows[n]['handler'] in (None,'NULL','0','card_dummy'):raise ValueError('Changed substantive source/witness '+n)
 for n,p in profiles().get('native_forms',{}).items():
  if not exact(rows.get(n),p['registry']):raise ValueError('Changed native paired form '+n)
 for n,p in profiles()['tokens'].items():
  if rows.get(n)!=p['registry']:raise ValueError('Changed native token identity '+n)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
def operations(raw):
 zones={v:k for k,v in ZONES.items()}
 for op,ref,other,prop,p,v,z,i,color in raw:
  if op in ('prepare_graveyard_abilities',):yield step(op)
  elif op=='bind_internal_effect':yield step(op,ref=ref,player=p,value=v)
  elif op=='discard_policy':yield step(op,value=v)
  elif op=='assert_shuffle_count':yield step(op,player=p,value=v)
  elif op=='untap_step':yield step(op,player=p)
  elif op=='assert_counter':yield step(op,ref=ref,counter_kind=prop,value=v)
  elif op=='choose_trigger_source':yield step(op,ref=ref,player=p)
  else:
   data=dict(ref=ref,other=other,property=prop,player=p,value=v,zone=zones[z],index=i,color=color);yield step(op,**{k:v for k,v in data.items() if v!=''})
def expand(name,c,d,shape,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run()
  out.append(dict(name=label(c,mode,int(p)),card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped']} if flags==8 else {})) for r,p,z,i,flags in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out


# Additive follower routing; all eight calibrated pilot functions remain intact.
_PILOT_PARAMETERS,_PILOT_VARIANTS,_PILOT_EXPAND=parameters,variants,expand
import death_trigger_zone_transition_followers as followers
GAPS.update(followers.GAPS)
def parameters(o,c):return followers.parameters(o,c) if c in followers.IDS else _PILOT_PARAMETERS(o,c)
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in set(MODES)|followers.IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o):raise ValueError('Whole pinned normal death-zone primary required')
 return parameters(o,c)
def variants(shape):return followers.variants(shape) if shape['csvid'] in followers.IDS else _PILOT_VARIANTS(shape)
def expand(name,c,d,shape,selected,rows,oracle):
 if c in followers.IDS:return followers.expand(name,c,d,shape,selected,rows,oracle)
 return _PILOT_EXPAND(name,c,d,shape,selected,rows,oracle)
