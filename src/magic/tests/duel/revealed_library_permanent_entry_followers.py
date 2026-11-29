"""Disjoint reveal-entry followers; no changes to calibrated pilot operations."""
from copy import deepcopy
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO
import revealed_library_permanent_entry_recipes as core
MASS,SHAPE,UNWRITTEN,DIVERGENT=11147,11359,14374,16601
MODES={MASS:('two','one','zero','real_tokens','short_library','countered','short','replay'),
 SHAPE:('own','enemy','creature_artifact','indestructible','foreign_controller','no_artifact','lost_target','countered','short','replay'),
 UNWRITTEN:('one','power_three','power_four','grown','lost_ferocious','entry_four','decline','ferocious_decline','no_creature','short_library','empty','countered','short','replay'),
 DIVERGENT:('cross','same','lost_first','foreign_owner','offturn','countered','short','replay')}
HUMAN_ONLY=set()
GAPS={c:['Complete pinned Oracle is retained. Both actors use actual paid casts and source-backed offers, not autonomous AI optional outcomes. Two-player scope only; multiplayer, arbitrary entry restrictions and unrestricted priority are unobserved. No speculative platform crash is certified.'] for c in MODES}
GAPS[MASS]+=['Actual paid Dragon Fodder produces native Goblins, whose exile/cessation counts toward the replacement amount. Native qty0 still calls the common helper; its ignored informational ACKs are supplied only on that source-backed nonempty-library path, while correct zero exile/reveal/entry and unchanged library are asserted. Empty-rest shuffle-call cardinality is not prescribed.']
GAPS[SHAPE]+=['Actual paid Confiscate separates target owner from controller library; a real indestructible artifact is sacrificed. Lost-target response is actual paid Boomerang. No synthetic sacrifice chooser or replacement creature cast is used.']
GAPS[UNWRITTEN]+=['Optional choices and declines are actual scripted zone offers for either seat. Power3/4, a paid real power change, pre-resolution loss of the qualifier and a first-entering power4 creature distinguish the Ferocious timing. Top-eight suffix is independent of one/two accepted entries. No unaccepted offer is modeled as accepted; hidden visual information is not claimed.']
GAPS[DIVERGENT]+=['One real opponent means printed6R independently discounts to5R. Two distinct actual creature targets and paid ownership/late-target responses are used. Same-controller replacement uses two genuine identical library copies, so intervening shuffle does not prescribe a random second identity; native copy bindings observe identical permanents, not private card identity. Second-target-lost and all-targets-lost branches are held: exiled[2]={-1} initializes the second slot0, making extra ignored reveal-display cardinality unqualified. The lost-first branch retains a real valid second target; no extra speculative ACK is padded.']

class Board(core._PilotBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True];self.copy_indices={}
  self.key={MASS:'two',SHAPE:'own',UNWRITTEN:'one',DIVERGENT:'cross'}[c] if mode in ('countered','short','replay') else mode;self.x=0
  self.build()
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  self.setup=[(r,p,z,i,(1 if self.tapped.get(r) else 8) if z==1 else flags) for r,p,z,i,flags in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def build(self):
  p,q,k,c=self.owner,self.foe,self.key,self.csvid
  if c==MASS:
   if k not in ('zero','real_tokens'):self.add('first','Wild Mongrel',p,'battlefield')
   if k not in ('zero','one','real_tokens'):self.add('second','Sage of Lat-Nam',p,'battlefield')
   if k=='real_tokens':self.add('factory','Dragon Fodder',p,'hand')
   self.add('foreign','Furnace Whelp',q,'battlefield');self.deck(p,['Forest','Grizzly Bears'] if k=='short_library' else ['Forest','Grizzly Bears','Shock','Hill Giant','Island']);self.deck(q,['Mountain','Plains'])
  elif c==SHAPE:
   seat=q if k in ('enemy','foreign_controller') else p
   self.add('victim','Darksteel Myr' if k=='creature_artifact' else 'Darksteel Relic' if k=='indestructible' else 'Spellbook',seat,'battlefield')
   if k=='foreign_controller':self.add('theft','Confiscate',p,'hand');seat=p
   if k=='lost_target':self.add('answer','Boomerang',p,'hand')
   self.deck(seat,['Forest','Shock'] if k=='no_artifact' else ['Forest','Grizzly Bears','Bonesplitter','Island']);self.deck(1-seat,['Mountain','Plains'])
  elif c==UNWRITTEN:
   self.deck(p,[] if k=='empty' else ['Grizzly Bears','Forest'] if k=='short_library' else ['Forest','Shock','Island','Spellbook','Mountain','Plains','Fervor','Giant Growth','Darksteel Relic','Divination'] if k=='no_creature' else ['Forest','Loxodon Smiter','Shock','Grizzly Bears','Island','Spellbook','Mountain','Plains','Darksteel Relic','Fervor'] if k=='entry_four' else ['Forest','Grizzly Bears','Shock','Hill Giant','Island','Spellbook','Mountain','Plains','Darksteel Relic','Fervor'])
   self.deck(q,['Mountain','Plains'])
   if k in ('power_three','grown'):self.add('holder','Centaur Courser',p,'battlefield')
   if k in ('power_four','lost_ferocious','ferocious_decline'):self.add('holder','Loxodon Smiter',p,'battlefield')
   if k=='grown':self.add('growth','Giant Growth',p,'hand')
   if k=='lost_ferocious':self.add('answer','Boomerang',p,'hand')
  elif c==DIVERGENT:
   self.add('first','Wild Mongrel',q if k=='foreign_owner' else p,'battlefield');self.add('second','Sage of Lat-Nam',p if k=='same' else q,'battlefield')
   self.deck(p,['Grizzly Bears','Grizzly Bears'] if k=='same' else ['Forest','Grizzly Bears','Island']);self.deck(q,['Mountain','Centaur Courser','Plains'])
   if k=='foreign_owner':self.add('theft','Confiscate',p,'hand')
   if k=='lost_first':self.add('answer','Boomerang',p,'hand')
 def cost(self,r):
  fee=super().cost(r)
  if r=='source' and self.csvid==DIVERGENT:fee[0]-=1
  return fee
 def enter(self,r,controller=None,*,tapped=0):
  if self.csvid!=DIVERGENT or self.key!='same':return super().enter(r,controller,tapped=tapped)
  p=self.owners[r] if controller is None else controller;self.move(r,'battlefield',p);self.tapped[r]=tapped;self.damage.pop(r,None);name=self.objects[r]['name'];ix=self.copy_indices.get((p,name),0);self.copy_indices[p,name]=ix+1
  self.emit('assert_zone_multiplicity',player=p,zone=1,index=self.rows[name]['csvid'],value=2);self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[name]['csvid'],index=ix);self.observe(r,'in_play',1);self.observe(r,'tapped',tapped)
 def goblins(self):
  self.actual_cast('factory')
  for i in range(2):
   r=f'goblin{i}';self.objects[r]=dict(name='Goblin',player=self.owner,zone='battlefield');self.owners[r]=self.owner;self.token_meta[r]=dict(power=1,toughness=1,color=16);self.tapped[r]=0
   self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=self.rows['Goblin']['csvid'],value=2);self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows['Goblin']['csvid'],index=i)
   for prop,value in (('power',1),('toughness',1)):self.observe(r,prop,value)
   for prop,value in (('token',1),('color',16),('subtype_Goblin',1)):self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Goblin']['csvid'],prop=prop,value=value)
  self.done()
 def mass(self):
  if self.key=='real_tokens':self.goblins()
  if not self.pending():return
  refs=[r for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==self.owner and self.creature(r)];prefix,hits=self.common_reveal(self.owner,'Creature',count=len(refs))
  if not refs and self.library[self.owner]:self.pair_ack()
  self.settle()
  for r in refs:self.move(r,'ceased' if r in self.token_meta else 'exile')
  if refs:self.account_common(self.owner,prefix,hits)
  else:self.ordered[self.owner]=False;self.shuffles[self.owner]+=1
  self.done()
 def shape(self):
  if self.key=='foreign_controller':self.borrow('victim')
  p=self.objects['victim']['player']
  if not self.pending(['victim']):return
  if self.key=='lost_target':self.answer('victim')
  else:
   prefix,hits=self.common_reveal(p,'Artifact');self.settle();self.die('victim')
   if self.key=='foreign_controller':self.die('theft')
   self.account_common(p,prefix,hits)
  self.done()
 def unwritten(self):
  if self.key=='grown':self.actual_cast('growth','holder');self.buffs['holder']=(3,3);self.done()
  if not self.pending():return
  p=self.owner;prefix=self.library[p][:8];ferocious=self.key in ('power_four','grown','ferocious_decline');quantity=2 if ferocious else 1;chosen=[]
  if prefix:
   self.ack(self.foe)
   if self.key in ('decline','ferocious_decline','no_creature'):self.ack(p)
   else:
    candidates=[r for r in prefix if 'Creature' in self.oracle[self.objects[r]['name']]['type_line']]
    chosen=candidates[:quantity]
    for r in chosen:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
    if len(chosen)<quantity and len(self.library[p])>len(chosen):self.ack(p)
  if self.key=='lost_ferocious':
   self.answer('holder')
   # Boomerang requests its target before full response drain reaches the
   # source's later reveal ACK and optional creature selector.
   first_zone=next(i for i,x in enumerate(self.steps) if x[0]=='choose_zone')
   target=next(i for i,x in enumerate(self.steps) if x[0]=='choose_target' and x[1]=='holder')
   self.steps.insert(first_zone,self.steps.pop(target))
  else:self.settle()
  for r in chosen:self.enter(r)
  for r in prefix:
   if r not in chosen:self.move(r,'graveyard')
  self.done()
 def divergent(self):
  if self.key=='foreign_owner':self.borrow('first')
  if self.key=='offturn':self.emit('turn',player=self.foe);self.current=self.foe
  if not self.pending(['first','second']):return
  valid=['second'] if self.key=='lost_first' else ['first','second'];work=[list(v) for v in self.library];plans=[]
  for target in valid:
   p=self.objects[target]['player'];prefix=[];hits=[]
   for r in work[p]:
    prefix.append(r)
    if 'Creature' in self.oracle[self.objects[r]['name']]['type_line']:hits=[r];break
   self.pair_ack(bool(prefix));plans.append((p,prefix,hits));rest=[r for r in prefix if r not in hits];work[p]=[r for r in work[p] if r not in hits]
   if rest and any(self.objects[t]['player']==p for t in valid[valid.index(target)+1:]):raise ValueError('Unqualified same-controller shuffle identity')
  if self.key=='lost_first':self.answer('first')
  else:self.settle()
  for r in valid:self.move(r,'exile')
  if self.key=='foreign_owner':self.die('theft')
  for p,prefix,hits in plans:self.account_common(p,prefix,hits)
  self.done()
 def run(self):
  self.begin();method={MASS:self.mass,SHAPE:self.shape,UNWRITTEN:self.unwritten,DIVERGENT:self.divergent}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()
