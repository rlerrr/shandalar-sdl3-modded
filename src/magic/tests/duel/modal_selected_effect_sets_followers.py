"""Six disjoint selected-set followers; calibrated pilot classes stay intact."""
from copy import deepcopy
import modal_selected_effect_sets_recipes as m
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO
FIRE,RAIN,CLAN,ATARKA,HOSTILITY,SAVAGE=9180,12445,12907,14852,16042,16177
MODES={FIRE:('pair01','pair02','pair03','pair12','pair13','pair23','lost_land','shield','countered','short','replay'),RAIN:('artifact','enchantment','land','pair01','pair02','pair12','all','overlap','lost_artifact','none','countered','short','replay'),CLAN:('flying','ground','player','all','planeswalker','xzero','lost_flying','countered','short','replay'),ATARKA:('pair01','pair02','pair03','pair12','pair13','pair23','gain_blocked','expiry','reach','reach_expiry','land_empty','land_vs_play','countered','short','replay'),HOSTILITY:('pump','strike','both','different','enemy_target','lost_pump','expiry','countered','short','replay'),SAVAGE:('trample','creature','team','all','lost_creature','trample_combat','trample_expiry','countered','short','replay')}
HUMAN_ONLY={(ATARKA,k) for k in ('pair02','pair12','pair23','land_vs_play')}|{(SAVAGE,k) for k in ('trample_combat','trample_expiry')}
GAPS={c:['Full printed clauses and typed costs are independently pinned. This append reuses calibrated real payment/choice/target/response receipts; source-specific new binding inputs await actual Native calibration. Arbitrary multiplayer and unrestricted priority are unobserved.'] for c in MODES}
GAPS[FIRE]+=['Human0 discard-all still has actual per-card selectors; identical Forest hands make every legal AI discard outcome equivalent. Damage settlement follows normal actual resolve. All-targets-illegal land plus targetless sweep must yield no effect.']
GAPS[RAIN]+=['Native encodes selected modes by optional target picks, not a DIALOG menu. Existing Cancel is used for unselected offered categories; no category is fabricated when unavailable. Same artifact-land selected for both applicable modes is a legal Oracle choice, not two different permanents.']
GAPS[CLAN]+=['Native offers optional Flying, non-Flying, then player/planeswalker targets after generic X payment. Modes are selected by those real picks. Positive planeswalker starts from a real paid Jace cast; printed X damage is asserted through loyalty. No synthetic loyalty/history is set.']
GAPS[ATARKA]+=['Positive optional hand-land outcomes are human0 inputs; unoffered or uncontrolled affirmative AI choices remain held. Both actors exercise empty-hand optional land and mandatory non-land modes. Reach is proven with actual Flying combat and expiration; life-gain prevention with a real separately paid Blessed Alliance.']
GAPS[HOSTILITY]+=['First Strike is proved through real single-blocker combat. It is not inferred from a property alias. Legal own/opposing targets and separate same-source modes are exercised; unrestricted multi-blocker allocation is unobserved.']
GAPS[SAVAGE]+=['Single-blocker Trample spill/expiration uses calibrated human0 damage assignment only; actor1 unrestricted Trample allocation is unobserved. Opponent sweep recipient is assigned by the source; do not queue a nonexistent creature target for that player. Oracle scope and target loss remain independent of source bookkeeping.']

class Board(m._PilotBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.unordered=set()
  default={FIRE:'pair01',RAIN:'all',CLAN:'all',ATARKA:'pair01',HOSTILITY:'both',SAVAGE:'all'}
  self.mode_key=default[c] if mode in ('short','countered','replay') else mode
  self.x=0 if mode=='xzero' else 2
  self.build()
  for seat in (0,1):
   for i in range(12):self.add(f'deck{seat}_{i}','Forest',seat,'library')
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if mode.startswith('lost_'):self.add('answer','Boomerang',owner,'hand')
  self.setup=[(r,p,z,i,8 if z==1 else flags) for r,p,z,i,flags in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped[r]=0
 def build(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.mode_key
  if c==FIRE:
   for r,n,seat in (('ally','Sage of Lat-Nam',p),('small','Wild Mongrel',q),('large','Dazzling Ramparts',q),('shield','Darksteel Myr',p),('land','Izzet Guildgate',q),('basic','Forest',q)):self.add(r,n,seat,'battlefield')
   for seat,num in ((p,1),(q,2)):
    for i in range(num):self.add(f'hand{seat}_{i}','Forest',seat,'hand')
  elif c==RAIN:
   self.add('artifact','Great Furnace' if k=='overlap' else 'Spellbook',q,'battlefield');self.add('enchantment','Fervor',q,'battlefield');self.add('land','Forest',q,'battlefield');self.add('untouched','Sage of Lat-Nam',q,'battlefield')
  elif c==CLAN:
   self.add('flyer','Air Elemental',q,'battlefield');self.add('ground','Dazzling Ramparts',q,'battlefield')
   if k=='planeswalker':self.add('walker','Jace Beleren',q,'hand')
  elif c==ATARKA:
   self.add('ally','Dazzling Ramparts',p,'battlefield');self.add('flyer','Air Elemental',q,'battlefield')
   if '2' in k or k=='land_vs_play':self.add('land','Izzet Guildgate',p,'hand')
   if k=='land_vs_play':self.add('play','Forest',p,'hand')
   if k in ('gain_blocked','expiry'):self.add('gain','Blessed Alliance',q,'hand')
  elif c==HOSTILITY:
   self.add('ally','Sage of Lat-Nam',p,'battlefield');self.add('ally2','Wild Mongrel',p,'battlefield');self.add('blocker','Elvish Mystic',q,'battlefield')
  elif c==SAVAGE:
   self.add('ally','Wild Mongrel',p,'battlefield');self.add('own_small','Sage of Lat-Nam',p,'battlefield');self.add('victim','Dazzling Ramparts',q,'battlefield');self.add('small','Elvish Mystic',q,'battlefield');self.add('shield','Darksteel Myr',q,'battlefield')
 def cost(self,r):
  if r=='source' and self.csvid==CLAN:return [0,0,0,1,1,0]
  return super().cost(r)
 def payment(self,count=1):
  fee=self.cost('source')
  if self.csvid==CLAN:fee[0]+=self.x
  if self.csvid==HOSTILITY:fee[0]+=3*(count-1)
  if self.csvid==SAVAGE:fee[0]+=count-1
  return fee
 def pending(self,modes,targets=()):
  p,c=self.owner,self.csvid;self.fund(p,self.payment(len(modes)))
  if c==CLAN:self.emit('choose_x',player=p,value=self.x)
  elif c in (FIRE,ATARKA):
   for mode in modes:self.emit('choose_dialog',player=p,value=mode)
  elif c in (HOSTILITY,SAVAGE):
   for i,mode in enumerate(modes):
    self.emit('choose_dialog',player=p,value=mode)
    if i<len(modes)-1:self.emit('choose_dialog',player=p,value=0)
  for kind,r in targets:
   if kind=='cancel':self.emit('choose_cancel_target',player=p)
   else:self.target(kind,r)
  self.emit('cast',ref='source',value=1);self.wallet[p]=list(ZERO);self.move('source','stack');self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.state()
  if self.mode=='countered':self.counter();return False
  return True
 def fire(self):
  p,q,k=self.owner,self.foe,self.mode_key;modes=[1,2] if k=='lost_land' else [0,1] if k=='shield' else [int(k[-2]),int(k[-1])];targets=[]
  if 0 in modes:targets.append(('player',q))
  if 2 in modes:targets.append(('target','land'))
  if not self.pending(modes,targets):return
  if k=='lost_land':self.answer('land');self.done();return
  if 3 in modes:
   # Only seat0's actual discard picker is scripted; arbitrary AI card order
   # is invariant because each seat's hand consists of identical Forests.
   for _ in range(1 if p==0 else 2):self.emit('choose_zone_card',player=0,value=self.rows['Forest']['csvid'])
  self.settle_source()
  if 0 in modes:self.life[q]-=4
  if 1 in modes:
   for r in ('ally','small'):self.die(r)
   self.damage['large']=self.damage['shield']=2
  if 2 in modes:self.die('land')
  if 3 in modes:
   for seat in (p,q):
    hand=[r for r,o in self.objects.items() if o['player']==seat and o['zone']=='hand']
    for r in hand:self.move(r,'graveyard')
    self.draw(seat,len(hand))
  self.done()
 def rain(self):
  k=self.mode_key;modes=[0,1,2] if k in ('all','lost_artifact') else [0,2] if k=='overlap' else [] if k=='none' else [int(k[-2]),int(k[-1])] if k.startswith('pair') else [{'artifact':0,'enchantment':1,'land':2}[k]];land='artifact' if k=='overlap' else 'land';refs=['artifact','enchantment',land];targets=[('target',r) if i in modes else ('cancel',None) for i,r in enumerate(refs)]
  if k=='none':
   self.fund(self.owner,self.payment())
   for kind,r in targets:self.emit('choose_cancel_target',player=self.owner)
   self.emit('cast',ref='source',value=0);self.done();return
  if not self.pending(modes,targets):return
  if k=='lost_artifact':self.answer('artifact')
  else:self.settle_source()
  for i,r in enumerate(refs):
   if i in modes and self.alive(r):self.die(r)
  self.done()
 def clan(self):
  p,q,k=self.owner,self.foe,self.mode_key
  if k=='planeswalker':self.ready(q);self.begin_cast('walker');self.resolve_plain();self.move('walker','battlefield');self.tapped['walker']=0;self.emit('assert_counter',ref='walker',prop='loyalty',value=3);self.done();self.ready(p)
  modes=[0,1,2] if k in ('all','xzero','lost_flying') else [{'flying':0,'ground':1,'player':2,'planeswalker':2}[k]];targets=[]
  for i,r in enumerate(('flyer','ground','walker' if k=='planeswalker' else q)):
   targets.append(('cancel',None) if i not in modes else ('target',r) if i<2 or k=='planeswalker' else ('player',r))
  if not self.pending(modes,targets):return
  if k=='lost_flying':self.answer('flyer')
  else:self.settle_source()
  if 0 in modes and k!='lost_flying':self.damage['flyer']=self.x
  if 1 in modes:self.damage['ground']=self.x
  if 2 in modes:
   if k=='planeswalker':self.emit('assert_counter',ref='walker',prop='loyalty',value=3-self.x)
   else:self.life[q]-=self.x
  self.done()
 def atarka(self):
  p,q,k=self.owner,self.foe,self.mode_key;modes=[0,1] if k in ('gain_blocked','expiry') else [1,3] if k in ('reach','reach_expiry') else [1,2] if k in ('land_empty','land_vs_play') else [int(k[-2]),int(k[-1])]
  if k=='reach':self.ready(q);self.start_attack(['flyer'],q)
  if not self.pending(modes):return
  if 2 in modes and k!='land_empty':self.emit('choose_zone_card',player=p,value=self.rows['Izzet Guildgate']['csvid'])
  self.settle_source()
  if 1 in modes:self.life[q]-=3
  if 2 in modes and k!='land_empty':self.rebind('land',p);self.tapped['land']=1
  if 3 in modes:self.buffs['ally']=(1,1)
  self.done()
  if k=='land_vs_play':self.emit('play_land',ref='play',value=1);self.move('play','battlefield');self.tapped['play']=0;self.done()
  if k in ('gain_blocked','expiry'):
   if k=='expiry':self.advance()
   self.fund(q,self.cost('gain'));self.emit('choose_dialog',player=q,value=0);self.emit('choose_player',player=q,value=q);self.emit('cast',ref='gain',value=1);self.wallet[q]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',q);self.resolve_plain();self.move('gain','graveyard')
   if k=='expiry':self.life[q]+=4
   self.done()
  if k in ('reach','reach_expiry'):
   if k=='reach_expiry':self.ready(q);self.start_attack(['flyer'],q)
   self.emit('begin_blockers');self.emit('block',ref='ally',other='flyer',value=int(k=='reach'));self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat_step',value=0)
   if k=='reach':self.damage['ally']=4;self.damage['flyer']=1
   else:self.life[p]-=4
   self.done()
 def hostility(self):
  p,q,k=self.owner,self.foe,self.mode_key;modes=[0] if k=='pump' else [1] if k=='strike' else [0,1];strike='ally2' if k in ('different','lost_pump') else 'blocker' if k=='enemy_target' else 'ally';pump='blocker' if k=='enemy_target' else 'ally';targets=[]
  if 0 in modes:targets.append(('target',pump))
  if 1 in modes:targets.append(('target',strike))
  if not self.pending(modes,targets):return
  if k=='lost_pump':self.answer('ally')
  else:self.settle_source()
  if 0 in modes and k!='lost_pump':self.buffs[pump]=(3,0)
  self.done()
  if k=='enemy_target':return
  if k=='expiry':self.ready(p)
  attacker=strike if 1 in modes else pump;first=1 in modes and k!='expiry';self.start_attack([attacker],p);self.emit('begin_blockers');self.emit('block',ref='blocker',other=attacker,value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat_step',value=0);self.die('blocker');self.damage[attacker]=0 if first else 1;self.done()
 def savage(self):
  p,q,k=self.owner,self.foe,self.mode_key;modes=[0,1,2] if k in ('all','lost_creature') else [0] if k.startswith('trample') else [1] if k=='creature' else [2];targets=[]
  if 0 in modes:targets.append(('player',p))
  if 1 in modes:targets.append(('target','victim'))
  if not self.pending(modes,targets):return
  if k=='lost_creature':self.answer('victim')
  else:self.settle_source()
  if 1 in modes and k!='lost_creature':self.damage['victim']=2
  if 2 in modes:
   self.die('small');self.damage['shield']=1
   if k!='lost_creature':self.damage['victim']=self.damage.get('victim',0)+1
  self.done()
  if k in ('trample_combat','trample_expiry'):
   if k=='trample_expiry':self.ready(p)
   self.start_attack(['ally'],p);self.emit('begin_blockers');self.emit('block',ref='small',other='ally',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat_step',value=0);self.die('small');self.damage['ally']=1
   if k=='trample_combat':self.life[q]-=1
   self.done()
 def run(self):
  self.begin()
  if self.mode=='short':
   fee=self.payment();fee[next(i for i,x in enumerate(fee) if x)]-=1
   if self.csvid==CLAN:fee=[0,0,0,1,0,0]
   self.fund(self.owner,fee);self.emit('cast',ref='source',value=0);self.done();return
  method={FIRE:self.fire,RAIN:self.rain,CLAN:self.clan,ATARKA:self.atarka,HOSTILITY:self.hostility,SAVAGE:self.savage}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()
