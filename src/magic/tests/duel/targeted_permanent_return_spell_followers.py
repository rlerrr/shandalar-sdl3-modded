"""Disjoint follower composition; calibrated eight-card implementation intact."""
from copy import deepcopy
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO
from targeted_permanent_return_spells_recipes import _PilotBoard

EYE,UNDO,COMMAND,MUTATION,BURST,EDDY,PEEL,HEEL,GEYSER,VOID,WHIRL,WATERS,UNSUB=1295,2802,2846,5333,5470,5791,7920,9930,11511,12404,14428,15669,16227
MODES={EYE:('land','artifact','own','foreign_owner','lost_target','countered','short','replay'),
 UNDO:('two','own_pair','lost_first','lost_second','countered','short','replay'),
 COMMAND:('one','two','one_of_two','lost_first','own_turn','wrong_phase','no_attack','countered','short','replay'),
 MUTATION:('enemy','own','foreign_owner','token_zero','lost_target','countered','short','replay'),
 BURST:('grave_zero','grave_three','one_of_three','two_of_three','zero','fixed_on_cast','lost_first','countered','short','replay'),
 EDDY:('two_types','own_land','same_object','lost_first','lost_second','countered','short','replay'),
 PEEL:('pair','foreign_owner','lost_own','lost_enemy','countered','short','replay'),
 HEEL:('enemy','own','foreign_owner','lost_target','countered','short','replay'),
 GEYSER:('two','one','zero','own','lost_first','countered','short','replay'),
 VOID:('two','one','zero','own','lost_first','countered','short','replay'),
 WHIRL:('two','one','zero','own','lost_first','countered','short','replay'),
 WATERS:('two','one','zero','draw_foe','lost_first','empty_enemy','countered','short','replay'),
 UNSUB:('creature','own_creature','foreign_owner','spell','own_spell','instant_spell','lost_creature','countered','short','replay')}
GAPS={c:['Whole printed Oracle, exact fees and source-specific input annotations are pinned. Native choices are not Oracle rules; target-loss uses paid responses and real resolution. Arbitrary multiplayer and unrestricted priority remain unobserved.'] for c in MODES}
GAPS[EYE]+=['The actual ARCANE wrapper and Arcane subtype are retained. This card has no printed Splice ability; no splice input is invented.']
GAPS[COMMAND]+=['A real opposing attacker declaration and finish_attackers establish the exact declare-attackers window. Wrong phase advances through real begin_blockers; no direct phase rewrite. Actual nonattacker witnesses remain untouched. A required-step negative retains the real cast attempt without unoffered target plans.']
GAPS[MUTATION]+=['Saprolings derive from the actual Aether Mutation Oracle and native token creation, never generic token-name rules or spawn. A real paid Dragon Fodder token is a zero-MV target. Arbitrary ETB/leaves-play ordering witnesses remain unobserved; correct return-then-create Oracle is retained.']
GAPS[BURST]+=['Named cards in both legitimate initial graveyards determine maximum at casting; real paid Tormods Crypt followed by actual response activation changes a graveyard after targets were selected. No seeded count/history variable or changed target count substitutes for the Oracle. Optional generic target selection uses actual Cancel, not a fabricated Done button.']
GAPS[EDDY]+=['A genuine normal Dryad Arbor is both a creature and land, so it may be the two differently typed target occurrences. The final physical permanent returns once; no duplicate phantom hand card is expected.']
GAPS[GEYSER]+=['Source handler retains native spelling card_quicksilve_geyser. Done is allowed by its explicit target definition.']
GAPS[VOID]+=['The manual first/second selector has explicit Done allowance; zero/one choices use that real option.']
GAPS[WHIRL]+=['Generic optional targeting uses Cancel under default allow_cancel1; Done is not assumed to be displayed.']
GAPS[WATERS]+=['Native order is optional0/1/2 opponent creatures, then mandatory player target. Empty-opponent admission retains printed legal zero-creature cast, but stops immediately after an input-clean actual attempt rather than prequeueing unoffered targets. Native repeated-target permissiveness is not normalized into a same-occurrence Oracle allowance. Terminal draw-loss observation remains held.']
GAPS[UNSUB]+=['Actual cast_response supplies the real pending spell; native counterspell targeting automatically selects that top stack spell, so no unoffered target picker or internal effect reference is queued. Actual return is distinct from countering and mana remains spent. Creature choice while a spell is pending, arbitrary non-top stack targets and uncounterable-spell transport require a separately qualified offered path and are held.']

class Board(_PilotBoard):
 def cost(self,r):
  return list(ZERO) if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}' else super().cost(r)
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.x=0
  default={EYE:'land',UNDO:'two',COMMAND:'one',MUTATION:'enemy',BURST:'grave_three',EDDY:'two_types',PEEL:'pair',HEEL:'enemy',GEYSER:'two',VOID:'two',WHIRL:'two',WATERS:'two',UNSUB:'spell' if mode=='replay' else 'creature'}
  self.mode_key=default[c] if mode in ('countered','short','replay') else mode
  self.build()
  for p in (0,1):
   for i in range(10):self.add(f'deck{p}_{i}','Forest',p,'library')
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if self.mode_key.startswith('lost_'):self.add('answer','Boomerang',owner,'hand')
  if self.mode_key=='foreign_owner':self.add('theft','Confiscate',owner,'hand')
  self.setup=[(r,p,z,i,(1 if self.tapped.get(r) else 8) if z==1 else f) for r,p,z,i,f in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def build(self):
  c,k,p,q=self.csvid,self.mode_key,self.owner,self.foe
  if c==EYE:self.add('first','Forest' if k=='land' else 'Spellbook' if k=='artifact' else 'Grizzly Bears',p if k=='own' else q,'battlefield')
  elif c in (UNDO,COMMAND):
   self.add('first','Grizzly Bears',p if k=='own_pair' else q,'battlefield');self.add('second','Wild Mongrel',p if k=='own_pair' else q,'battlefield')
  elif c==MUTATION:
   if k=='token_zero':self.add('factory','Dragon Fodder',p,'hand')
   else:self.add('first','Grizzly Bears',p if k=='own' else q,'battlefield')
  elif c==BURST:
   self.add('first','Grizzly Bears',q,'battlefield');self.add('second','Wild Mongrel',q,'battlefield');self.add('third','Sage of Lat-Nam',p,'battlefield')
   if k not in ('grave_zero','zero'):
    self.add('own_named',self.name,p,'graveyard');self.add('foe_named',self.name,q,'graveyard')
   if k=='fixed_on_cast':self.add('crypt',"Tormod's Crypt",p,'hand')
  elif c==EDDY:
   self.add('first','Dryad Arbor' if k=='same_object' else 'Grizzly Bears',q,'battlefield')
   if k!='same_object':self.add('second','Forest',p if k=='own_land' else q,'battlefield')
  elif c==PEEL:self.add('first','Grizzly Bears',q if k=='foreign_owner' else p,'battlefield');self.add('second','Wild Mongrel',q,'battlefield')
  elif c==HEEL:self.add('first','Grizzly Bears',p if k=='own' else q,'battlefield')
  elif c in (GEYSER,VOID,WHIRL):
   self.add('first','Spellbook' if c==GEYSER else 'Grizzly Bears',p if k=='own' else q,'battlefield');self.add('second','Wild Mongrel',q,'battlefield');self.add('unselected','Sage of Lat-Nam',p,'battlefield')
  elif c==WATERS:
   if k!='empty_enemy':self.add('first','Grizzly Bears',q,'battlefield');self.add('second','Wild Mongrel',q,'battlefield')
   self.add('own_scope','Sage of Lat-Nam',p,'battlefield')
  elif c==UNSUB:
   self.add('first','Grizzly Bears',p if k=='own_creature' else q,'battlefield')
   if k in ('spell','own_spell','instant_spell'):self.add('parent','Giant Growth' if k=='instant_spell' else 'Spellbook',p if k=='own_spell' else q,'hand')
 def short_denial(self):
  fee=self.payment();fee[next(i for i in range(1,6) if fee[i])]-=1;self.fund(self.owner,fee);self.emit('cast',ref='source',value=0);self.done()
 def single(self,draw=False):
  k=self.mode_key
  if k=='foreign_owner':self.borrow('first')
  controller=self.objects['first']['player']
  if not self.pending(['first']):return
  if k=='lost_target':self.answer_return('first')
  else:self.settle_source();self.bounce('first');self.draw(controller,1) if draw else None
  self.done()
 def pair(self,land=False):
  second='first' if self.mode_key=='same_object' else 'second'
  if not self.pending(['first',second]):return
  lost='first' if self.mode_key=='lost_first' else second if self.mode_key=='lost_second' else None
  if lost:self.answer_return(lost)
  else:self.settle_source()
  for r in dict.fromkeys(('first',second)):
   if r!=lost:self.bounce(r)
  self.done()
 def optional(self):
  k=self.mode_key;refs=[] if k=='zero' else ['first'] if k=='one' else ['first','second']
  stop=len(refs)<2
  if not self.pending_optional(refs,stop=stop):return
  lost='first' if k=='lost_first' else None
  if lost:self.answer_return(lost)
  else:self.settle_source()
  for r in refs:
   if r!=lost:self.bounce(r)
  self.done()
 def pending_optional(self,refs,*,stop=False,player_target=None):
  self.fund(self.owner,self.payment());self.targets(refs)
  if stop:self.emit('choose_done_target' if self.csvid in (COMMAND,GEYSER,VOID,WATERS) else 'choose_cancel_target',player=self.owner)
  if player_target is not None:self.emit('choose_player',player=self.owner,value=player_target)
  self.emit('cast',ref='source',value=1);self.wallet[self.owner]=list(ZERO);self.move('source','stack');self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner);self.state()
  if self.mode=='countered':self.counter();return False
  return True
 def make_saprolings(self,count):
  for i in range(count):
   r='saproling'+str(i);self.objects[r]=dict(name='Saproling',player=self.owner,zone='battlefield');self.owners[r]=self.owner;self.token_meta[r]=dict(power=1,toughness=1,color=8);self.tapped[r]=0;self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows['Saproling']['csvid'],index=i)
  self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=self.rows['Saproling']['csvid'],value=count)
  if count:
   for prop,val in [('token',1),('color',8),('subtype_Saproling',1)]:self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Saproling']['csvid'],prop=prop,value=val)
 def mutation(self):
  k=self.mode_key;r=self.make_goblins()[0] if k=='token_zero' else 'first'
  if k=='foreign_owner':self.borrow(r)
  value=0 if r in self.token_meta else int(self.oracle[self.objects[r]['name']]['cmc'])
  if not self.pending([r]):return
  if k=='lost_target':self.answer_return(r)
  else:self.settle_source();self.bounce(r);self.make_saprolings(value)
  self.done()
 def burst(self):
  k=self.mode_key
  if k=='fixed_on_cast':self.begin_cast('crypt');self.resolve_plain();self.move('crypt','battlefield');self.tapped['crypt']=0;self.done()
  maximum=1 if k in ('grave_zero','zero') else 3
  count=0 if k=='zero' else 1 if k in ('grave_zero','one_of_three') else 2 if k=='two_of_three' else 3;refs=['first','second','third'][:count]
  if not self.pending_optional(refs,stop=count<maximum):return
  lost='first' if k=='lost_first' else None
  if k=='fixed_on_cast':
   self.emit('choose_player',player=self.owner,value=self.owner);self.emit('activate_response',ref='crypt',value=1);self.move('crypt','graveyard');self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh')
   for r,o in self.objects.items():
    if o['zone']=='graveyard' and o['player']==self.owner:self.move(r,'exile')
   self.move('source','graveyard')
  elif lost:self.answer_return(lost)
  else:self.settle_source()
  for r in refs:
   if r!=lost:self.bounce(r)
  self.done()
 def prepare_attack(self):
  k=self.mode_key
  self.ready(self.foe);self.emit('begin_attackers');attackers=[] if k=='no_attack' else ['first','second'] if k in ('two','one_of_two','lost_first') else ['first']
  for r in attackers:self.emit('attack',ref=r,value=1);self.tapped[r]=1;self.emit('require_card',ref=r,prop='attacking',value=1)
  self.emit('finish_attackers');self.resolve_plain();self.finish()
  if k=='wrong_phase':self.emit('begin_blockers')
  return attackers
 def command(self):
  k=self.mode_key
  if k=='own_turn':
   self.fund(self.owner,self.payment());self.emit('cast',ref='source',value=0);self.done();return
  attackers=self.prepare_attack()
  if self.mode=='short':self.short_denial();return
  if k in ('wrong_phase','no_attack'):
   self.fund(self.owner,self.payment());self.emit('cast',ref='source',value=0);self.done();return
  refs=['first','second'] if k in ('two','lost_first') else ['first']
  if not self.pending_optional(refs,stop=len(refs)<len(attackers)):return
  lost='first' if k=='lost_first' else None
  if lost:self.answer_return(lost)
  else:self.settle_source()
  for r in refs:
   if r!=lost:self.bounce(r)
  self.done()
 def waters(self):
  k=self.mode_key
  if k=='empty_enemy':
   self.fund(self.owner,self.payment());self.emit('cast',ref='source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');return
  refs=[] if k=='zero' else ['first'] if k=='one' else ['first','second'];recipient=self.foe if k=='draw_foe' else self.owner
  if not self.pending_optional(refs,stop=len(refs)<2,player_target=recipient):return
  lost='first' if k=='lost_first' else None
  if lost:self.answer_return(lost)
  else:self.settle_source()
  for r in refs:
   if r!=lost:self.bounce(r)
  self.draw(recipient,2);self.done()
 def unsub(self):
  k=self.mode_key
  if k in ('spell','own_spell','instant_spell'):
   seat=self.objects['parent']['player'];self.ready(seat);self.begin_cast('parent','first' if k=='instant_spell' else None);self.move('parent','stack');self.emit('require_card',ref='parent',prop='in_hand',value=0);self.state()
   self.fund(self.owner,self.payment());self.emit('cast_response',ref='source',value=1);self.wallet[self.owner]=list(ZERO);self.move('source','stack');self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=2);self.mana('assert_mana',self.owner);self.state();self.emit('resolve_response');self.emit('refresh');self.move('source','graveyard');self.move('parent','hand');self.emit('bind_hand',ref='parent',player=self.owners['parent'],value=self.rows[self.objects['parent']['name']]['csvid'],index=-1);self.emit('require_card',ref='parent',prop='in_hand',value=1);self.done();return
  if k=='foreign_owner':self.borrow('first')
  if not self.pending(['first']):return
  if k=='lost_creature':self.answer_return('first')
  else:self.settle_source();self.bounce('first')
  self.done()
 def run(self):
  self.begin()
  if self.mode=='short' and self.csvid!=COMMAND:self.short_denial();return
  method={EYE:self.single,UNDO:self.pair,COMMAND:self.command,MUTATION:self.mutation,BURST:self.burst,EDDY:self.pair,PEEL:self.trade,HEEL:lambda:self.single(True),GEYSER:self.optional,VOID:self.optional,WHIRL:self.optional,WATERS:self.waters,UNSUB:self.unsub}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()
