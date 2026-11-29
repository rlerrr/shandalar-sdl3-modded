"""Append-only fixed-cost modal followers; inputs separate from Oracle effects."""
from copy import deepcopy
import modal_spell_effect_transitions_recipes as m
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO

MODES={
638:('destroy_red','bounce_mountain','own_mountain','wrong_color','lost_target','short','countered','replay'),
2282:('zombie','kill','own_kill','token_combat','ineligible','lost_target','short','replay'),
2581:('white','blue','lost_land','lost_creature','short','countered','replay'),
2710:('pump','shrink_lethal','discard_foe','discard_self','walk','no_land','expiry','short','replay'),
2717:('artifact_creature','attackers','foe_attackers','unblockable','power_boundary','expiry','short','replay'),
3052:('player','self','planeswalker','flyer','flyer_survives','ground_only','lost_target','short','replay'),
5210:('bounce_foe','bounce_own','kill','artifact','black_only','lost_target','short','replay'),
5324:('enchantment','attacker','not_attacking','loot','lost_target','short','replay'),
6224:('aura','soldier','not_soldier','vigilance','expiry','short','replay'),
8821:('pump','shrink_lethal','discard_foe','discard_self','walk','no_land','expiry','short','replay'),
9959:('enchantment','draw','discard_foe','discard_self','short','replay'),
9981:('bounce','shrink','shrink_lethal','team','expiry','lost_target','short','replay'),
12155:('artifact','flying','own_artifact','ground_only','lost_target','short','countered','replay'),
13003:('artifacts','creatures','enchantments','planeswalkers','short','countered','replay'),
14390:('monocolor','artifact','enchantment','loot','ineligible','lost_target','short','replay'),
14532:('dragons','non_dragons','short','countered','replay'),
14648:('indestructible','expiry','kill_three','kill_four','grown_four','lost_target','short','replay'),
14949:('pair01','pair02','pair03','pair12','pair13','pair23','damage_creature','damage_planeswalker','lost_artifact','short','countered','replay'),
15057:('artifact','land','both','lost_artifact','lost_land','short','replay'),
15515:('creatures3','opponent3','artifacts3','mixed','lost_artifact','short','countered','replay'),
15535:('knights3','exile3','life3','mixed','vigilance','lost_enchantment','short','countered','replay'),
16364:('target','team','vigilance','expiry','trample','short','replay'),
16735:('one','two','lost_first','expiry','trample','short','replay'),
17122:('creature','creature_none','hand','hand_lands','short','countered','replay'),
17377:('flying','enchantment','ground_only','lost_target','short','countered','replay'),
18895:('creatures','artifacts_enchantments','short','countered','replay'),
19325:('artifact','enchantment','both','lost_artifact','lost_enchantment','short','countered','replay')}
DEFAULT={c:v[0] for c,v in MODES.items()};DEFAULT.update({2581:'white',14949:'pair02',15515:'mixed',15535:'mixed',15057:'both',19325:'both'})
HUMAN_ONLY={(16364,'trample'),(16735,'trample')}
GAPS={c:['Whole fixed-cost printed modes and selected restrictions use independent pinned Oracle outcomes. Source-specific mode/target inputs are prospective UI annotations until actual capture. Arbitrary multiplayer and priority scheduling are unobserved.'] for c in MODES}
for c in (2282,5210):GAPS[c]+=['Printed cannot-be-regenerated destruction is retained independently; the native KILL_BURY path is exercised, but a separate live regeneration-shield replacement comparison is unobserved.']
for c in (2710,8821,9959,5324,14390,14949):GAPS[c]+=['Discard fixtures use identical Forests and real offered-card default policy, avoiding an expectation of a particular legal AI discard identity. Hand visibility is not inferred from the zone ledger.']
GAPS[12155]+=['Native Crushing Vines has a single union target selector, not a separate mode dialog. Exclusive flying-creature/noncreature-artifact targets exercise both printed alternatives; overlapping artifact-flyer modal presentation is unobserved.']
for c in (16364,16735):GAPS[c]+=['Single-blocker trample damage uses the calibrated human0 default assignment path. AI1 arbitrary legal damage allocation is unobserved; both actors exercise actual P/T changes, other modes and cleanup.']
GAPS[17122]+=['Native GS_PLAYER_OPPONENT sets the actual opponent without a player-choice dialog. Creature mode uses the real opponent-owned target chooser at resolution, with a unique eligible creature; hand mode uses the caster selecting an actual nonland.']
GAPS[13003]+=['Planeswalkers enter through a real paid Liliana Vess cast before the typed exile spell; no loyalty setter or fabricated source type is used.']

class Board(m._PilotBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner
  self.mode_key=DEFAULT[c] if mode in ('short','countered','replay') else mode
  for p in (0,1):
   for i in range(8):self.add(f'deck{p}_{i}','Forest',p,'library')
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if mode.startswith('lost_'):self.add('answer','Boomerang',owner,'hand')
  self.build()
  self.setup=[(r,p,z,i,(1 if p==owner and mode=='short' else 8) if z==1 else flags) for r,p,z,i,flags in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped[r]=int(mode=='short' and o['player']==owner)
 def addbf(self,r,n,p=None):self.add(r,n,self.foe if p is None else p,'battlefield')
 def build(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.mode_key
  if c==638:
   self.addbf('red','Sage of Lat-Nam' if k=='wrong_color' else 'Furnace Whelp');self.addbf('mountain','Mountain',p if k=='own_mountain' else q);self.addbf('other','Forest')
  elif c==2282:
   if k!='ineligible':self.addbf('victim','Sage of Lat-Nam',p if k=='own_kill' else q)
   self.addbf('black','Bloodthrone Vampire');self.addbf('artifact_creature','Leaden Myr')
  elif c==2581:
   for r,n in (('plains','Plains'),('white','Alabaster Mage'),('island','Island'),('blue','Sage of Lat-Nam'),('unmatched','Wild Mongrel')):self.addbf(r,n)
  elif c in (2710,8821):
   self.addbf('ally','Sage of Lat-Nam',p);self.addbf('blocker','Wild Mongrel')
   if k=='shrink_lethal':self.addbf('victim','Elvish Mystic')
   self.addbf('walk_land',('Swamp' if c==2710 else 'Island') if k!='no_land' else 'Forest');self.addbf('own_land','Swamp' if c==2710 else 'Island',p)
   if k.startswith('discard'):
    for i in range(2):self.add('discard'+str(i),'Forest',p if k=='discard_self' else q,'hand')
  elif c==2717:
   self.addbf('artifact_creature','Phyrexian Juggernaut' if k=='power_boundary' else 'Leaden Myr');self.addbf('ally','Loxodon Smiter' if k=='power_boundary' else 'Sage of Lat-Nam',p);self.addbf('blocker','Mardu Roughrider' if k=='power_boundary' else 'Wild Mongrel')
  elif c==3052:
   if k!='ground_only':self.addbf('flyer','Sphinx of Magosi' if k=='flyer_survives' else 'Furnace Whelp')
   self.addbf('ground','Wild Mongrel')
   if k=='planeswalker':self.add('walker','Liliana Vess',p,'hand')
  elif c==5210:
   if k!='black_only':self.addbf('victim','Sage of Lat-Nam',p if k=='bounce_own' else q)
   self.addbf('artifact','Spellbook');self.addbf('black','Bloodthrone Vampire')
  elif c==5324:
   self.addbf('enchantment','Fervor');self.addbf('attacker','Wild Mongrel')
  elif c==6224:
   self.addbf('ally','Wild Mongrel' if k=='not_soldier' else 'Loxodon Smiter',p);self.addbf('other','Sage of Lat-Nam',p);self.addbf('enemy','Wild Mongrel')
   if k=='aura':self.add('aura','Holy Strength',p,'hand')
  elif c==9959:
   self.addbf('enchantment','Fervor')
   if k.startswith('discard'):
    for i in range(3):self.add('discard'+str(i),'Forest',p if k=='discard_self' else q,'hand')
  elif c==9981:
   self.addbf('ally','Sage of Lat-Nam',p);self.addbf('ally2','Wild Mongrel',p);self.addbf('victim','Wild Mongrel' if k=='shrink_lethal' else 'Dazzling Ramparts');self.addbf('artifact','Spellbook')
  elif c==12155:
   if k!='ground_only':self.addbf('artifact','Spellbook',p if k=='own_artifact' else q);self.addbf('flyer','Furnace Whelp')
   self.addbf('ground','Wild Mongrel')
  elif c in (13003,18895):
   for seat in (p,q):
    for r,n in (('artifact','Spellbook'),('enchantment','Fervor'),('creature','Sage of Lat-Nam'),('indestructible','Darksteel Myr')):self.addbf(r+str(seat),n,seat)
   # More opposing permanents makes every source AI category productive.
   for r,n in (('extra_artifact','Darksteel Relic'),('extra_enchantment','Underworld Dreams'),('extra_creature','Wirewood Elf')):self.addbf(r,n,q)
   if c==13003:self.add('walker','Liliana Vess',p,'hand');self.add('foe_walker','Liliana Vess',q,'hand')
  elif c==14390:
   if k!='ineligible':self.addbf('mono','Sage of Lat-Nam')
   self.addbf('multi','Mardu Roughrider');self.addbf('colorless','Darksteel Myr');self.addbf('artifact','Spellbook');self.addbf('enchantment','Fervor')
  elif c==14532:
   for seat in (p,q):self.addbf('dragon'+str(seat),'Furnace Whelp',seat);self.addbf('other'+str(seat),'Sage of Lat-Nam',seat);self.addbf('shield'+str(seat),'Darksteel Myr',seat)
   self.addbf('extra','Wirewood Elf')
  elif c==14648:
   self.addbf('ally','Sage of Lat-Nam',p);self.addbf('victim','Wirewood Elf' if k=='grown_four' else 'Skyhunter Prowler' if k=='kill_three' else 'Loxodon Smiter');self.add('kill','Murder',p,'hand');self.add('kill2','Murder',p,'hand')
   if k=='grown_four':self.add('growth','Giant Growth',p,'hand')
  elif c==14949:
   self.add('corpse','Furnace Whelp',p,'graveyard');self.addbf('artifact','Spellbook');self.addbf('victim','Sage of Lat-Nam');self.add('discard','Forest',q,'hand')
   if k=='damage_planeswalker':self.add('walker','Liliana Vess',p,'hand')
  elif c==15057:self.addbf('artifact','Spellbook');self.addbf('land','Forest');self.addbf('creature','Sage of Lat-Nam')
  elif c==15515:
   self.addbf('own_wall','Dazzling Ramparts',p);self.addbf('foe_wall','Dazzling Ramparts');self.addbf('weak','Sage of Lat-Nam')
   for i in range(3):self.addbf('artifact'+str(i),'Spellbook')
  elif c==15535:
   for i,n in enumerate(('Fervor','Underworld Dreams','Goblin War Drums')):self.addbf('enchantment'+str(i),n)
   self.addbf('enemy','Wild Mongrel')
  elif c in (16364,16735):
   self.addbf('ally','Sage of Lat-Nam',p);self.addbf('ally2','Wild Mongrel',p);self.addbf('blocker','Sage of Lat-Nam');self.addbf('enemy','Dazzling Ramparts')
  elif c==17122:
   if k!='creature_none':self.addbf('victim','Sage of Lat-Nam')
   self.add('land','Forest',q,'hand')
   if k!='hand_lands':self.add('discard','Naturalize',q,'hand')
  elif c==17377:
   if k!='ground_only':self.addbf('flyer','Furnace Whelp');self.addbf('enchantment','Fervor')
   self.addbf('ground','Wild Mongrel')
  elif c==19325:self.addbf('artifact','Spellbook');self.addbf('enchantment','Fervor');self.addbf('creature','Sage of Lat-Nam')
  else:raise AssertionError(c)
 def begin(self):super().begin();self.emit('discard_policy',value=1)
 def start(self,indices,targets=()):
  # These native menus occur only on resolution, which Counterspell prevents.
  if self.mode=='countered' and self.csvid in (13003,14532):indices=[]
  self.source_pending(indices,targets)
  if self.mode=='countered':self.counter();return False
  return True
 def counter(self):
  # Actual displayed extra Nova CAST dialog when the response spell is cast.
  # Its handler lacks affect_me; this is input acknowledgement, not an Oracle mode change.
  if self.csvid==18895:self.emit('choose_dialog',player=self.owner,value=0)
  super().counter()
 def finish_effect(self):self.settle_source()
 def discard(self,seat,qty):
  refs=[r for r,o in self.objects.items() if o['player']==seat and o['zone']=='hand' and r!='source'];assert len({self.objects[r]['name'] for r in refs})<=1
  for r in refs[:qty]:self.move(r,'graveyard')
 def loot(self,qty):
  refs=self.library[self.owner][:qty];self.draw(self.owner,qty);self.move(refs[0],'graveyard')
 def pw(self,ref):
  seat=self.objects[ref]['player']
  if self.current!=seat:self.ready(seat)
  self.begin_cast(ref);self.resolve_plain();self.move(ref,'battlefield');self.tapped[ref]=0;self.emit('assert_counter',ref=ref,prop='loyalty',value=5);self.done()
 def kill_or_bounce(self):
  c,p,k=self.csvid,self.owner,self.mode_key
  if c==638:idx=0 if k in ('destroy_red','lost_target') else 1;target='red' if idx==0 else 'mountain';zone='graveyard' if idx==0 else 'hand';menus=[idx]
  elif c==5210:idx=1 if k=='kill' else 2 if k=='artifact' else 0;target='artifact' if idx==2 else 'victim';zone='hand' if idx==0 else 'graveyard';menus=[idx]
  elif c==12155:target='flyer' if k=='flying' else 'artifact';zone='graveyard';menus=[]
  elif c==17377:idx=int(k=='enchantment');target='enchantment' if idx else 'flyer';zone='graveyard';menus=[idx]
  elif c==14390:idx=0 if k=='monocolor' else 2 if k=='loot' else 1;target='enchantment' if k=='enchantment' else 'artifact' if idx==1 else 'mono';zone='graveyard';menus=[idx]
  else:raise AssertionError(c)
  if c==14390 and k=='loot':
   if not self.start(menus):return
   self.finish_effect();self.loot(2);self.done();return
  if not self.start(menus,[('target',target)]):return
  if k=='lost_target':self.answer(target)
  else:self.finish_effect();self.move(target,zone)
  self.done()
 def feast(self):
  k=self.mode_key;idx=0 if k in ('zombie','token_combat') else 1
  if not self.start([idx],[('target','victim')] if idx else []):return
  if k=='lost_target':self.answer('victim');self.done();return
  self.finish_effect()
  if idx:self.die('victim')
  else:tokens=self.token('Zombie',1,2,2,2)
  self.done()
  if k=='token_combat':self.ready(self.owner);self.start_attack(tokens,self.owner);self.emit('begin_blockers');self.damage_end();self.life[self.foe]-=2;self.done()
 def reign(self):
  k=self.mode_key;idx=int(k=='blue');land,creature=('island','blue') if idx else ('plains','white')
  if not self.start([idx],[('target',land),('target',creature)]):return
  if k.startswith('lost_'):
   missing=land if k=='lost_land' else creature;self.answer(missing);self.die(creature if missing==land else land)
  else:self.finish_effect();self.die(land);self.die(creature)
  self.done()
 def little_charms(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.mode_key;walkidx=2 if c==2710 else 0;discardidx=0 if c==2710 else 2
  if k in ('walk','no_land','expiry'):self.ready(p)
  idx=discardidx if k.startswith('discard') else 1 if k in ('pump','shrink_lethal') else walkidx;seat=p if k=='discard_self' else q;target='victim' if k=='shrink_lethal' else 'ally'
  if not self.start([idx],[('player',seat)] if idx==discardidx else [('target',target)]):return
  self.finish_effect()
  if idx==discardidx:self.discard(seat,1)
  elif idx==1:
   if k=='shrink_lethal':self.die(target)
   else:self.buffs[target]=(2,-1)
  self.done()
  if k=='pump':self.advance();self.done()
  if k in ('walk','no_land','expiry'):
   if k=='expiry':self.ready(p)
   self.start_attack(['ally'],p);self.emit('begin_blockers');blocked=k!='walk';self.emit('block',ref='blocker',other='ally',value=int(blocked));self.damage_end()
   if blocked:self.die('ally');self.damage['blocker']=1
   else:self.life[q]-=1
   self.done()
 def hearth(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k in ('attackers','foe_attackers'):
   actor=q if k=='foe_attackers' else p;attacker='blocker' if actor==q else 'ally';self.ready(actor);self.start_attack([attacker],actor);idx=1;targets=[]
  else:
   if k in ('unblockable','expiry'):self.ready(p)
   idx=0 if k=='artifact_creature' else 2;targets=[('target','artifact_creature' if idx==0 else 'ally')]
  if not self.start([idx],targets):return
  self.finish_effect()
  if idx==0:self.die('artifact_creature')
  elif idx==1:self.buffs[attacker]=(1,0)
  self.done()
  if idx==1:
   self.emit('begin_blockers');self.damage_end();self.life[1-actor]-=self.stats(attacker)[0];self.done();self.advance();self.done()
  elif idx==2:
   if k=='expiry':self.ready(p)
   self.start_attack(['ally'],p);self.emit('begin_blockers');self.emit('block',ref='blocker',other='ally',value=int(k=='expiry'));self.damage_end()
   if k=='expiry':self.die('ally');self.damage['blocker']=1
   else:self.life[q]-=1
   self.done()
 def thunderbolt(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k=='planeswalker':self.pw('walker')
  idx=0 if k in ('player','self','planeswalker') else 1;target='walker' if k=='planeswalker' else 'flyer'
  if not self.start([idx],[('player',p if k=='self' else q)] if idx==0 and k!='planeswalker' else [('target',target)]):return
  if k=='lost_target':self.answer(target)
  else:
   self.finish_effect()
   if idx==0 and k!='planeswalker':self.life[p if k=='self' else q]-=3
   elif k=='planeswalker':self.emit('assert_counter',ref='walker',prop='loyalty',value=2)
   elif k=='flyer_survives':self.damage['flyer']=4
   else:self.die('flyer')
  self.done()
 def treva(self):
  p,q,k=self.owner,self.foe,self.mode_key;idx=2 if k=='loot' else 1 if k=='attacker' else 0;target='attacker' if idx==1 else 'enchantment'
  if idx==1:self.ready(q);self.start_attack(['attacker'],q)
  if not self.start([idx],[('target',target)] if idx!=2 else []):return
  if k=='lost_target':self.answer(target)
  else:
   self.finish_effect()
   if idx==2:self.loot(1)
   else:self.move(target,'exile' if idx==1 else 'graveyard')
  self.done()
  if idx==1:self.emit('begin_blockers');self.damage_end();self.done()
 def piety(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k=='aura':self.spell('aura','ally');self.move('aura','battlefield');self.tapped['aura']=0;self.permanent_buffs['ally']=(1,2);self.done()
  if k in ('vigilance','expiry'):self.ready(p)
  idx=0 if k=='aura' else 1 if k=='soldier' else 2
  if not self.start([idx],[('target','aura' if idx==0 else 'ally')] if idx!=2 else []):return
  self.finish_effect()
  if idx==0:self.die('aura');self.permanent_buffs.pop('ally',None)
  elif idx==1:self.buffs['ally']=(2,2)
  self.done()
  if idx==1:self.advance();self.done()
  elif idx==2:
   if k=='expiry':self.ready(p)
   self.emit('begin_attackers')
   for r in ('ally','other'):self.emit('attack',ref=r,value=1);self.tapped[r]=int(k=='expiry')
   self.emit('finish_attackers');self.resolve_plain();self.finish();self.emit('begin_blockers');self.damage_end();self.life[q]-=5;self.done()
 def esper(self):
  p,q,k=self.owner,self.foe,self.mode_key;idx=0 if k=='enchantment' else 2 if k.startswith('discard') else 1;seat=p if k=='discard_self' else q
  if not self.start([idx],[('target','enchantment')] if idx==0 else [('player',seat)] if idx==2 else []):return
  self.finish_effect()
  if idx==0:self.die('enchantment')
  elif idx==1:self.draw(p,2)
  else:self.discard(seat,2)
  self.done()
 def grixis(self):
  p,k=self.owner,self.mode_key;idx=1 if k in ('shrink','shrink_lethal') else 2 if k in ('team','expiry') else 0;target='victim' if idx==1 else 'artifact'
  if not self.start([idx],[('target',target)] if idx!=2 else []):return
  if k=='lost_target':self.answer(target)
  else:
   self.finish_effect()
   if idx==0:self.move(target,'hand')
   elif idx==1:
    if k=='shrink_lethal':self.die(target)
    else:self.buffs[target]=(-4,-4)
   else:
    for r in ('ally','ally2'):self.buffs[r]=(2,0)
  self.done()
  if idx in (1,2) and k!='shrink_lethal':self.advance();self.done()
 def sweeper(self):
  c,p,k=self.csvid,self.owner,self.mode_key
  if c==13003:
   self.pw('walker');self.ready(self.foe);self.pw('foe_walker');self.ready(p);idx=('artifacts','creatures','enchantments','planeswalkers').index(k);kind=('Artifact','Creature','Enchantment','Planeswalker')[idx];exile=True
  elif c==14532:idx=int(k=='non_dragons');kind='Creature';exile=False
  else:idx=int(k=='artifacts_enchantments');kind='Artifact|Enchantment' if idx else 'Creature';exile=False
  if not self.start([idx]):return
  self.finish_effect()
  for r,o in list(self.objects.items()):
   if not self.alive(r):continue
   rec=self.oracle[o['name']];types=rec['type_line'];selected=any(t in types for t in kind.split('|'))
   if c==14532:selected=selected and (('Dragon' in types)==(idx==0))
   if selected and (exile or 'Indestructible' not in rec.get('keywords',[])):self.move(r,'exile' if exile else 'graveyard')
  self.done()
 def stance(self):
  p,k=self.owner,self.mode_key;idx=0 if k in ('indestructible','expiry') else 1;target='ally' if idx==0 else 'victim'
  if k=='grown_four':self.spell('growth','victim');self.buffs['victim']=(3,3);self.done()
  if not self.start([idx],[('target',target)]):return
  if k=='lost_target':self.answer(target);self.done();return
  self.finish_effect()
  if idx:self.die(target)
  self.done()
  if idx==0:
   self.spell('kill','ally');self.done()
   if k=='expiry':self.advance();self.spell('kill2','ally');self.die('ally');self.done()
 def kolaghan(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k=='damage_planeswalker':self.pw('walker')
  pair=[int(x) for x in k[-2:]] if k.startswith('pair') else [2,3];targets=[]
  for idx in pair:
   if idx==0:targets.append(('grave','corpse'))
   elif idx==1:targets.append(('player',q))
   elif idx==2:targets.append(('target','artifact'))
   elif idx==3:targets.append(('target','walker' if k=='damage_planeswalker' else 'victim')) if k in ('damage_planeswalker','damage_creature') else targets.append(('player',q))
  if not self.start(pair,targets):return
  if k=='lost_artifact':self.answer('artifact')
  else:self.finish_effect()
  for idx in pair:
   if idx==0:self.move('corpse','hand')
   elif idx==1:self.discard(q,1)
   elif idx==2 and self.alive('artifact'):self.die('artifact')
   elif idx==3:
    if k=='damage_creature':self.die('victim')
    elif k=='damage_planeswalker':self.emit('assert_counter',ref='walker',prop='loyalty',value=3)
    else:self.life[q]-=2
  self.done()
 def paired_removal(self):
  c,k=self.csvid,self.mode_key;idx=0 if k=='artifact' else 1 if k in ('land','enchantment') else 2;other='land' if c==15057 else 'enchantment';targets=['artifact',other] if idx==2 else ['artifact' if idx==0 else other]
  if not self.start([idx],[('target',r) for r in targets]):return
  if k.startswith('lost_'):self.answer('artifact' if k=='lost_artifact' else other)
  else:self.finish_effect()
  for r in targets:
   if self.alive(r):self.move(r,'graveyard' if c==15057 else 'exile')
  self.done()
 def confluence(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.mode_key
  if c==15515:choices=[0,0,0] if k=='creatures3' else [1,1,1] if k=='opponent3' else [2,2,2] if k=='artifacts3' else [1,2,2] if k=='lost_artifact' else [0,1,2];stem='artifact';target_mode=2
  else:choices=[0,0,0] if k=='knights3' else [1,1,1] if k=='exile3' else [2,2,2] if k=='life3' else [0,1,1] if k=='lost_enchantment' else [0,1,2];stem='enchantment';target_mode=1
  targets=[('target',stem+str(i)) for i in range(choices.count(target_mode))]
  if not self.start(choices,targets):return
  if k.startswith('lost_'):self.answer(stem+'0')
  else:self.finish_effect()
  for _,r in targets:
   if self.alive(r):self.move(r,'graveyard' if c==15515 else 'exile')
  if c==15515:
   count=choices.count(0);self.life[q]-=choices.count(1)*2
   for r in ('own_wall','foe_wall','weak'):
    if count>=self.stats(r)[1]:self.die(r)
    elif count:self.damage[r]=count
  else:
   qty=choices.count(0)
   if qty:tokens=self.token('Knight',qty,2,2,32)
   self.life[p]+=choices.count(2)*5
  self.done()
  if c==15535 and k=='vigilance':
   self.ready(p);self.emit('begin_attackers');self.emit('attack',ref=tokens[0],value=1);self.tapped[tokens[0]]=0;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.damage_end();self.life[q]-=2;self.done()
 def big_pump(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.mode_key
  if k in ('trample','vigilance'):self.ready(p)
  idx=int(k in ('team','vigilance','two','lost_first','expiry'));targets=[('target','ally')]
  if c==16735 and idx:targets.append(('target','ally2'))
  if not self.start([idx],[] if c==16364 and idx else targets):return
  if k=='lost_first':self.answer('ally')
  else:self.finish_effect()
  refs=['ally','ally2'] if idx else ['ally'];bonus=(2,2) if c==16364 and idx else (5,5) if c==16364 else (2,0) if idx else (4,0)
  for r in refs:
   if self.alive(r):self.buffs[r]=bonus
  self.done()
  if k=='expiry':self.advance();self.done()
  if k=='vigilance':
   self.emit('begin_attackers')
   for r in refs:self.emit('attack',ref=r,value=1);self.tapped[r]=0
   self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.damage_end();self.life[q]-=sum(self.stats(r)[0] for r in refs);self.done()
  elif k=='trample':
   self.start_attack(['ally'],p);self.emit('begin_blockers');self.emit('block',ref='blocker',other='ally',value=1);self.damage_end();self.die('blocker');self.damage['ally']=1;self.life[q]-=self.stats('ally')[0]-2;self.done()
  elif k in ('target','one','two','team'):self.advance();self.done()
 def doomfall(self):
  p,q,k=self.owner,self.foe,self.mode_key;idx=int(k in ('hand','hand_lands'))
  if not self.start([idx]):return
  if idx==0 and k!='creature_none':self.emit('choose_target',ref='victim',player=q)
  if idx==1:self.emit('choose_zone' if k=='hand_lands' else 'choose_zone_card',player=p,value=-1 if k=='hand_lands' else self.rows['Naturalize']['csvid'])
  self.finish_effect()
  if idx==0 and k!='creature_none':self.move('victim','exile')
  elif idx==1 and k!='hand_lands':self.move('discard','exile')
  self.done()
 def run(self):
  self.begin()
  if self.mode=='short':self.short();return
  c=self.csvid
  unavailable={(638,'wrong_color'):0,(2282,'ineligible'):1,(2717,'power_boundary'):2,(3052,'ground_only'):1,(5210,'black_only'):1,(5324,'not_attacking'):1,(6224,'not_soldier'):1,(14390,'ineligible'):0,(14648,'kill_three'):1}
  if (c,self.mode_key) in unavailable:
   self.fund(self.owner,self.cost('source'));self.emit('choose_dialog',player=self.owner,value=unavailable[(c,self.mode_key)]);self.emit('cast',ref='source',value=0);self.done();return
  if c in (12155,17377) and self.mode_key=='ground_only':
   self.fund(self.owner,self.cost('source'));self.emit('can_cast',ref='source',value=0);self.emit('cast',ref='source',value=0);self.done();return
  method=self.kill_or_bounce if c in (638,5210,12155,14390,17377) else self.feast if c==2282 else self.reign if c==2581 else self.little_charms if c in (2710,8821) else self.hearth if c==2717 else self.thunderbolt if c==3052 else self.treva if c==5324 else self.piety if c==6224 else self.esper if c==9959 else self.grixis if c==9981 else self.sweeper if c in (13003,14532,18895) else self.stance if c==14648 else self.kolaghan if c==14949 else self.paired_removal if c in (15057,19325) else self.confluence if c in (15515,15535) else self.big_pump if c in (16364,16735) else self.doomfall if c==17122 else None
  assert method
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()
