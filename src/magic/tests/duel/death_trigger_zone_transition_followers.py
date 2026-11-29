"""Bounded whole-Oracle follower models; existing eight pilot paths are immutable."""
from copy import deepcopy
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO
from death_trigger_zone_transitions_recipes import Board,FAMILY,PREFIX,SEED,operations

GROUPS={
 'aura':(751,2280,5436,5935,8570,10771,12499,13014),
 'return':(3816,7595,9363,18539),'search':(3869,4167,5747),
 'spirit':(7250,7661),'marked':(2088,6777,9829),
 'equipment':(7328,9108,14072),'land':(7478,8545,14493),
 'counter':(12206,15527,17239),'recurring_aura':(807,11152),
 'control':(7275,11449),'cast':(7584,8037)}
IDS={c for cs in GROUPS.values() for c in cs}
MODES={
751:('return','pay','short_payment','foreign_host','removed','replay'),
2280:('own','foreign_host','removed','unbound','replay'),
5436:('own','foreign_host','removed','unbound','replay'),
5935:('death','buff','removed','unbound','replay'),
8570:('death','flying','removed','unbound','replay'),
10771:('death','defender','land_mana','removed','replay'),
12499:('own','foreign_host','removed','unbound','replay'),
13014:('power_one','power_four','negative_power','foreign_denied','removed','replay'),
3816:('other_present','alone','foreign','source_removed','replay'),
7595:('legend_creature','legend_artifact','nonlegend','self_death','replay'),
9363:('own','foreign','expired','exile','replay'),
18539:('aura','equipment','foreign','nonmatching','source_removed','flying_first_strike','first_strike','replay'),
3869:('search','decline','wrong_name','foreign','token_death','replay'),
4167:('search','decline','foreign_host','removed','replay'),
5747:('search','foreign','nongreen','decline','token_death','replay'),
7250:('one','two','decline','nonspirit','replay'),
7661:('cast_search','decline_search','death_return','returned_not_cast','replay'),
2088:('marked','flying','unmarked','source_leaves','replay'),
6777:('marked','unmarked','source_removed','replay'),
9829:('wither','foreign_counter','own_counter','decline','replay'),
7328:('samurai','nonsamurai','source_grave','source_exile','replay'),
9108:('put_creature','decline','empty_hand','source_removed','replay'),
14072:('upkeep','foreign_upkeep','vigilance','death_transfer','source_removed','replay'),
7478:('mana','death','exile','token_combat','replay'),
8545:('mana','search','decline','wrong_subtype','replay'),
14493:('entry_land','land_death','foreign_land','source_removed','replay'),
12206:('own_human','foreign','linked_return','short_seven','source_exile','replay'),
15527:('equal','below','above','foreign_death','experience_persists','replay'),
17239:('own_counter','foreign_counter','unmarked','self_target_denied','source_death','replay'),
807:('upkeep','opposing_upkeep','reroute','repeat','no_creature','replay'),
11152:('upkeep','foreign_host','opposing_upkeep','source_removed','replay'),
7275:('own_target','foreign_target','flying','replay'),
11449:('return_artifact','foreign_scope','own_death','first_strike_deathtouch','replay'),
7584:('cast_instant','decline','own_death','bushido','replay'),
8037:('initial','haunt_death','haunt_bounced','replay')}
assert set(MODES)==IDS and len(IDS)==35
MODELS={c:'whole_pinned_'+g+'_death_zone_lifecycle' for g,cs in GROUPS.items() for c in cs}
GAPS={c:['Two-player whole-card effects with real native costs, physical movements and selected printed riders. Exhaustive multiplayer and arbitrary priority sequences are unobserved.'] for c in IDS}
GAPS[7584]+=['Empty or unpayable instant graveyard scenes remain a source-risk lookahead: native pc==0 loop cannot be dismissed as a stub or forced with an unoffered Accept. The funded real instant and safe human optional decline are exercised.']
GAPS[12206]+=['The own-creature native AI path is regeneration-strategy gated; no raw AI0 is interpreted as a rules ban and no unoffered strategic choice is forced. Own1 mode is exercised by human0; opposing7 mode and linked return are mirrored.']
GAPS[10771]+=['The observer has no direct Wall subtype alias; actual white2/6 creature, defender attack denial and retained Forest mana are exercised.']
GAPS[807]+=['No direct Aura subtype alias; real reattachment versus no-creature non-Aura upkeep damage proves the functional change of form.']
GAPS[15527]+=['No direct experience-counter alias; actual repeated deaths, CMC equality/below/above return and persistence after a real Source reanimation provide functional receipts.']

def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model=MODELS[c])
def variants(shape):
 c=shape['csvid'];return [f'{m}_{p}' for m in MODES[c] for p in (0,1) if not(p==1 and (c==12206 and m=='own_human' or c in (9829,7584) and m=='decline'))]+(['death_decline_1','replay_decline_1'] if c==7661 else [])

class FollowerBoard(Board):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False
  self.minus={};self.animated={};self.attached=None;self.current_turn=owner;self.discarded=[]
  p,q,m=owner,self.foe,mode
  for ref,n in (('kill','Murder'),('kill2','Murder'),('remove','Naturalize'),('bounce','Boomerang'),('exile','Swords to Plowshares')):self.add(ref,n,p,'hand')
  group=next(g for g,ids in GROUPS.items() if c in ids);self.group=group
  getattr(self,'setup_'+group)()
  self.setup=[(r,s,z,i,8 if z==1 else flags) for r,s,z,i,flags in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped[r]=0
 def cost(self,r):
  if r=='source' and self.csvid==7661:
   assert self.oracle[self.name]['mana_cost']=='{8}{B}{B}{G}{G}'
   return [8,2,0,2,0,0]
  return super().cost(r)
 def creature(self,r):return r in self.animated or super().creature(r)
 def stats(self,r):
  a,b=self.animated[r] if r in self.animated else super().stats(r)
  return a-self.minus.get(r,0),b-self.minus.get(r,0)
 def state(self):
  super().state()
  if self.csvid==10771 and 'host' in self.animated and self.alive('host'):
   self.emit('assert_matching_permanents',player=self.objects['host']['player'],index=self.rows[self.objects['host']['name']]['csvid'],prop='color',value=32)
  for r,n in self.minus.items():
   if self.alive(r):self.emit('assert_counter',ref=r,prop='minus1',value=n)
 def source(self,target=None,choices=None,after=None):
  if 'Land' in self.oracle[self.name]['type_line']:self.emit('play_land',ref='source',value=1)
  else:
   self.begin_cast('source',target)
   if choices:choices()
   self.resolve_plain()
  self.move('source','battlefield');self.tapped['source']=0
  if after:after()
  self.state();self.finish()

 def setup_counter(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  if c==12206:
   if m!='short_seven':self.add('host','Sage of Lat-Nam',p,'battlefield')
   self.add('victim','Wirewood Elf',q,'battlefield');self.add('victim2','Furnace Whelp',q,'battlefield');self.add('untap','Twiddle',p,'hand');self.add('purge','Scour from Existence',p,'hand')
  elif c==15527:
   self.add('victim','Sage of Lat-Nam' if m in ('above','foreign_death') else 'Kami of False Hope',q if m=='foreign_death' else p,'battlefield')
   if m in ('below','foreign_death'):self.add('target','Dryad Arbor' if m=='below' else 'Kami of False Hope',p,'graveyard')
   if m=='experience_persists':self.add('reanimate','Reanimate',p,'hand')
   if p==1 and m=='below':self.add('purify','Purify the Grave',p,'hand')
  else:
   self.add('victim','Sage of Lat-Nam',p if m=='own_counter' else q,'battlefield');self.deck(p,['Forest']*4)
 def counter(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode;self.source()
  if c==12206:
   if m=='short_seven':self.fund(p,[6,0,0,0,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state();self.finish();return
   self.emit('present_ai_dialogs',value=1)
   def use(target,own=False):
    self.fund(p,[1 if own else 7,0,0,0,0,0]);self.emit('choose_dialog',player=p,value=0 if own else 1);self.emit('choose_target',ref=target,player=p);self.emit('activate',ref='source',value=1);self.wallet[p]=list(ZERO);self.tapped['source']=1;self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.resolve_plain();self.move(target,'exile');self.state();self.finish()
   target='host' if m=='own_human' else 'victim';use(target,m=='own_human')
   if m in ('linked_return','replay'):
    self.begin_cast('untap','source');self.emit('choose_dialog',player=p,value=1);self.resolve_plain();self.move('untap','graveyard');self.tapped['source']=0;self.state();self.finish();use('victim2')
   if m=='source_exile':self.spell('purge','source');self.move('source','exile');self.state();self.finish();return
   self.remove_source();self.rebind(target,self.owners[target])
   if m in ('linked_return','replay'):self.rebind('victim2',q)
   self.state();self.finish();return
  if c==15527:
   self.destroy('victim');self.state();self.finish()
   target='target' if m in ('below','foreign_death') else 'victim'
   if m=='experience_persists':
    self.destroy('source',spell='kill2');self.state();self.finish();self.fund(p,self.cost('reanimate'));self.emit('choose_zone_card',player=p,value=c);self.emit('cast',ref='reanimate',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.resolve_plain();self.move('reanimate','graveyard');self.life[p]-=4;self.rebind('source',p);self.state();self.finish()
   if p==1 and m=='below':
    # Remove the real MV1 death donor; the sole remaining creature is MV0.
    self.fund(p,self.cost('purify'));self.emit('choose_zone_card',player=p,value=self.rows[self.objects['victim']['name']]['csvid']);self.emit('cast',ref='purify',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.resolve_plain();self.move('purify','graveyard');self.move('victim','exile');self.state();self.finish()
   if p==1 and m in ('below','above','foreign_death'):self.emit('choose_optional_zone',player=p,value=self.rows[self.objects[target]['name']]['csvid'])
   self.emit('choose_zone_card',player=p,value=self.rows[self.objects[target]['name']]['csvid']);self.endstep()
   if m in ('above','foreign_death'):self.move(target,'hand')
   else:self.rebind(target,p)
   self.state();self.finish();return
  if m=='self_target_denied':
   self.fund(p,[1,1,0,0,1,0]);self.emit('probe_activation_target',ref='source',other='source',index=-1,value=0);self.state();self.finish();return
  if m=='source_death':self.destroy('source');self.state();self.finish();self.endstep();self.move('source','hand');self.state();self.finish();return
  if m!='unmarked':
   self.fund(p,[1,1,0,0,1,0]);self.emit('choose_target',ref='victim',player=p);self.emit('activate',ref='source',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.resolve_plain();self.minus['victim']=1;self.state();self.finish()
  self.destroy('victim')
  if m!='unmarked':self.draw_one(p)
  self.state();self.finish()

 def setup_recurring_aura(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  self.add('host','Sage of Lat-Nam',q if m=='foreign_host' else p,'battlefield')
  if m not in ('no_creature',):self.add('next','Wirewood Elf',p if m=='foreign_host' else q,'battlefield')
  if c==807 and m=='no_creature':self.add('carrier','Shock',p,'hand')
 def recurring_aura(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode;seat=self.owners['host'];self.aura_source()
  if m=='source_removed':self.remove_source();self.state();self.finish();self.upkeep(seat);self.state();self.finish();return
  if m=='opposing_upkeep':self.upkeep(1-seat);self.state();self.finish();return
  if c==807:
   self.upkeep(seat);self.buffs['host']=(0,-1);self.state();self.finish()
   if m=='upkeep':return
   def choose():
    if m!='no_creature':self.emit('choose_target',ref='next',player=seat)
   if m=='repeat':
    self.upkeep(seat,before=choose);self.move('host','graveyard');self.move('source','graveyard');self.buffs.pop('host',None);self.attached=None
   else:self.destroy('host',choose)
   self.rebind('source',p)
   if m!='no_creature':self.attached='next'
   self.state();self.finish()
   if m=='no_creature':
    self.upkeep(seat);self.fund(p,self.cost('carrier'));self.emit('choose_player',player=p,value=q);self.emit('cast',ref='carrier',value=1);self.wallet[p]=list(ZERO);self.resolve_plain();self.move('carrier','graveyard');self.life[seat]-=1;self.life[q]-=2;self.state();self.finish()
   return
  self.upkeep(seat,before=lambda:self.emit('choose_target',ref='next',player=seat));self.move('host','graveyard');self.move('source','graveyard');self.rebind('source',p);self.attached='next';self.state();self.finish()
  if m=='replay':
   self.upkeep(1-seat);self.move('next','graveyard');self.move('source','graveyard');self.attached=None;self.state();self.finish()

 def setup_spirit(self):
  c,p,m=self.csvid,self.owner,self.mode
  self.add('spirit','Kami of False Hope',p,'graveyard')
  if c==7250:
   if m=='two':self.add('spirit2','Kami of False Hope',p,'graveyard')
   self.add('wrong','Sage of Lat-Nam',p,'graveyard')
  else:
   self.deck(p,['Kami of False Hope'])
   if m=='returned_not_cast':self.add('piper','Elvish Piper',p,'hand')
 def spirit(self):
  c,p,m=self.csvid,self.owner,self.mode
  if c==7661:
   if m=='returned_not_cast':
    self.begin_cast('piper');self.resolve_plain();self.move('piper','battlefield');self.tapped['piper']=0;self.state();self.finish();self.advance();self.advance();self.fund(p,[0,0,0,1,0,0]);self.emit('choose_zone_card',player=p,value=c);self.emit('activate',ref='piper',value=1);self.wallet[p]=list(ZERO);self.tapped['piper']=1;self.emit('choose_optional_zone',player=p,value=self.rows['Kami of False Hope']['csvid']);self.resolve_plain();self.move('source','battlefield');self.tapped['source']=0;self.emit('assert_shuffle_count',player=p,value=0);self.state();self.finish();return
   def entry_choices():
    self.emit('choose_optional_zone' if m=='decline_search' else 'choose_zone_card',player=p,value=self.rows['Kami of False Hope']['csvid'])
   def entry_effect():
    if m!='decline_search':self.rebind(self.library[p][0],p)
   self.source(choices=entry_choices,after=entry_effect);self.emit('assert_shuffle_count',player=p,value=1)
   if m not in ('death_return','replay','death_decline','replay_decline'):return
  else:self.source()
  accept=False if c==7661 and m in ('death_decline','replay_decline') else m!='decline' or p==1
  def death_choices():
   if accept:
    if p==0 or c==7661:self.emit('choose_trigger',ref='source',player=p)
    if m=='decline':self.emit('choose_optional_zone',player=p,value=self.rows['Kami of False Hope']['csvid'])
    else:
     self.emit('choose_zone_card',player=p,value=self.rows['Kami of False Hope']['csvid'])
     if c==7250 and m=='two':self.emit('choose_zone_card',player=p,value=self.rows['Kami of False Hope']['csvid'])
  self.destroy('source',death_choices)
  if accept:
   self.move('source','exile')
   if m!='decline':
    if c==7250:
     self.move('spirit','hand')
     if m=='two':self.move('spirit2','hand')
    else:self.rebind('spirit',p)
  self.state();self.finish()

 def setup_marked(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  self.add('host','Sage of Lat-Nam',p,'battlefield')
  self.add('victim','Furnace Whelp' if c==2088 else 'Dazzling Ramparts' if c==9829 else 'Sage of Lat-Nam',p if m=='own_counter' else q,'battlefield')
  if c==2088 and m=='flying':self.add('wall','Dazzling Ramparts',q,'battlefield')
  if c==9829:self.add('clasp','Contagion Clasp',p,'hand')
 def marked(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode;self.source()
  if c==6777:self.equip(fee=4)
  if m=='flying':self.combat('source','wall',0);self.life[q]-=4;self.state();self.finish();return
  if m=='source_removed':self.remove_source();self.state();self.finish()
  if c==9829:
   if m in ('foreign_counter','own_counter','decline'):
    self.begin_cast('clasp','victim');self.resolve_plain();self.move('clasp','battlefield');self.tapped['clasp']=0;self.minus['victim']=1;self.state();self.finish()
   else:
    self.combat('source','victim',1);self.minus['victim']=1;self.state();self.finish()
   self.destroy('victim',lambda:self.choice() if m not in ('own_counter','decline') else None)
   if m not in ('own_counter','decline'):self.minus.pop('victim',None);self.rebind('victim',p)
   self.state();self.finish();return
  if m in ('unmarked','source_removed'):
   self.destroy('victim');self.state();self.finish();return
  attacker='host' if c==6777 else 'source';self.combat(attacker,'victim',1);self.move('victim','graveyard');self.damage[attacker]=1 if c==6777 else 2
  if c==2088:
   self.state();self.finish();self.endstep();self.rebind('victim',p);self.state();self.finish()
   if m=='source_leaves':self.spell('bounce','source');self.move('source','hand');self.move('victim','graveyard');self.state();self.finish()
  else:
   self.buffs.pop('host',None);self.rebind('victim',p);raw=list(self.steps[-1]);assert raw[0]=='bind_permanent_copy';raw[7]=1;self.steps[-1]=tuple(raw);self.attached='victim';self.buffs['victim']=(2,2);self.state();self.finish()

 def setup_control(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  self.add('victim','Loxodon Smiter' if m=='first_strike_deathtouch' else 'Sage of Lat-Nam',p if m in ('own_target','own_death') else q,'battlefield')
  self.add('wall','Dazzling Ramparts',q,'battlefield')
  if c==11449 and m!='first_strike_deathtouch':self.add('artifact','Vulshok Morningstar',q if m=='foreign_scope' else p,'graveyard')
 def control(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode;self.source()
  if m=='flying':self.combat('source','wall',0);self.life[q]-=5;self.state();self.finish();return
  if m=='first_strike_deathtouch':
   self.combat('source','victim',1);self.move('victim','graveyard');self.state();self.finish();return
  if c==7275:
   self.begin_cast('kill','source');self.emit('choose_target',ref='victim',player=p);self.resolve_plain();self.move('kill','graveyard');self.move('source','graveyard');self.rebind('victim',p);self.state();self.finish();return
  def choose():
   if m not in ('own_death','foreign_scope'):self.choice();self.emit('choose_zone_card',player=p,value=self.rows['Vulshok Morningstar']['csvid'])
  self.destroy('victim',choose)
  if m not in ('own_death','foreign_scope'):self.move('artifact','hand')
  self.state();self.finish()

 def setup_cast(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  self.add('victim','Dazzling Ramparts' if c==7584 and m=='bushido' else 'Sage of Lat-Nam',p if m=='own_death' else q,'battlefield')
  if c==7584:self.add('instant','Giant Growth',p,'graveyard')
  else:
   self.add('haunted','Sage of Lat-Nam',q,'battlefield');self.add('discard1','Forest',q,'hand');self.add('discard2','Forest',q,'hand')
 def cast(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  if c==8037:
   self.emit('discard_policy',value=1);self.fund(p,self.cost('source'));self.emit('choose_player',player=p,value=q);self.emit('cast',ref='source',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('choose_target',ref='haunted',player=p);self.resolve_plain();self.move('source','exile');self.move('discard1','graveyard');self.state();self.finish()
   if m=='haunt_bounced':self.spell('bounce','haunted');self.move('haunted','hand');self.state();self.finish();return
   if m in ('haunt_death','replay'):
    self.begin_cast('kill','haunted');self.emit('choose_player',player=p,value=q);self.resolve_plain();self.move('kill','graveyard');self.move('haunted','graveyard');self.move('discard2','graveyard');self.state();self.finish()
   return
  self.source()
  if m=='bushido':
   self.advance();self.advance();self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('block',ref='victim',other='source',value=1);self.emit('advance_combat');self.resolve_plain();self.buffs['source']=(1,1);self.state();self.finish();self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.damage['victim']=3;self.state();self.finish();self.endstep();self.state();self.finish();return
  def choose():
   if m not in ('own_death','decline'):
    self.fund(p,[0,0,0,1,0,0]);self.choice();self.emit('choose_zone_card',player=p,value=self.rows['Giant Growth']['csvid']);self.emit('choose_target',ref='source',player=p)
  self.destroy('victim',choose)
  if m not in ('own_death','decline'):self.wallet[p]=list(ZERO);self.move('instant','exile');self.buffs['source']=(3,3)
  self.state();self.finish()
 def aura_source(self,bonus=(0,0)):
  self.begin_cast('source','host');self.resolve_plain();self.move('source','battlefield');self.tapped['source']=0;self.attached='host';self.buffs['host']=bonus
  if self.csvid==10771:self.animated['host']=(2,6)
  self.state();self.finish()
 def equip(self,host='host',fee=2):
  self.fund(self.owner,[fee,0,0,0,0,0]);self.emit('choose_target',ref=host,player=self.owner);self.emit('activate',ref='source',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner);self.resolve_plain();self.attached=host
  bonus={6777:(2,2),7328:(3,1),9108:(2,2),14072:(2,0)}[self.csvid];self.buffs[host]=bonus;self.state();self.finish()
 def destroy(self,target='host',before=None,spell='kill'):
  self.begin_cast(spell,target)
  if before:before()
  self.resolve_plain();self.move(spell,'graveyard');self.move(target,'graveyard');self.damage.pop(target,None)
  if self.attached==target:
   self.buffs.pop(target,None);self.animated.pop(target,None);self.attached=None
   if 'Aura' in self.oracle[self.name]['type_line'] and self.alive('source'):self.move('source','graveyard')
 def remove_source(self):
  self.spell('remove','source');self.move('source','graveyard')
  if self.attached:self.buffs.pop(self.attached,None);self.animated.pop(self.attached,None);self.attached=None
 def advance(self):
  self.emit('advance_turn');self.current_turn=1-self.current_turn;self.damage.clear();self.buffs={r:v for r,v in self.buffs.items() if r==self.attached};return self.current_turn
 def upkeep(self,seat,before=None):
  for p in (0,1):self.fund(p,ZERO)
  while self.current_turn!=seat:self.advance()
  # A fresh ordinary turn is required even when already on the desired seat.
  if self.current_turn==seat:self.advance();self.advance()
  self.emit('untap_step',player=seat)
  for r,o in self.objects.items():
   if self.alive(r) and o['player']==seat and r in self.tapped:self.tapped[r]=0
  if before:before()
  self.emit('upkeep_step',player=seat);self.resolve_plain()
 def combat(self,attacker='source',blocker=None,legal=1):
  self.advance();self.advance();self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1)
  vigilant=self.csvid==14072 and attacker=='host';self.tapped[attacker]=int(not vigilant)
  self.emit('finish_attackers');self.resolve_plain();self.finish();self.emit('begin_blockers')
  if blocker:self.emit('block',ref=blocker,other=attacker,value=legal)
  self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat')
 def choice(self,ref='source'):
  if self.owner==0:self.emit('choose_trigger_source',ref=ref,player=self.owner)
 def draw_one(self,seat):
  assert self.library[seat];self.move(self.library[seat][0],'hand')
 def deck(self,seat,names):
  for i,n in enumerate(names):self.add('deck'+str(seat)+'_'+str(i),n,seat,'library')
 def run(self):
  self.initialise()
  method=getattr(self,self.group)
  if self.mode in ('replay','replay_decline'):
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);self.steps[cut:]=[('capture','','','',0,0,0,0,0)]+tail+[('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]
  else:method()

 def setup_aura(self):
  p,q,m=self.owner,self.foe,self.mode
  self.add('host','Forest' if self.csvid==10771 else 'Sage of Lat-Nam',q if m in ('foreign_host','foreign_denied') else p,'battlefield');self.add('other','Wirewood Elf',q,'battlefield')
  if self.csvid==13014 and m in ('power_four','negative_power'):self.add('alter','Giant Growth' if m=='power_four' else 'Weakness',p,'hand')
  if self.csvid==10771:self.objects['kill']['name']='Stone Rain';self.setup=[(r,s,z,self.rows['Stone Rain']['csvid'] if r=='kill' else i,f) for r,s,z,i,f in self.setup]
  if self.csvid==8570:self.add('blocker','Dazzling Ramparts',q,'battlefield')
 def aura(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  if m=='foreign_denied':
   self.fund(p,self.cost('source'));self.emit('require_can_cast',ref='source',value=0);self.state();self.finish();return
  bonus={5436:(2,2),5935:(3,3),8570:(2,2)}.get(c,(0,0));self.aura_source(bonus)
  if m=='buff':return
  if m=='flying':self.combat('host','blocker',0);self.life[q]-=self.stats('host')[0];self.state();self.finish();return
  if m=='defender':
   self.advance();self.advance();self.emit('begin_attackers');self.emit('attack',ref='host',value=0);self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.state();self.finish();return
  if m=='land_mana':
   self.emit('activate',ref='host',value=1);self.tapped['host']=1;self.wallet[p][3]=1;self.emit('assert_stack',value=0);self.state();self.finish();return
  if m=='removed':self.remove_source();self.state();self.finish()
  if c==13014 and m in ('power_four','negative_power'):
   if m=='power_four':self.spell('alter','host');self.buffs['host']=(3,3)
   else:self.begin_cast('alter','host');self.resolve_plain();self.move('alter','battlefield');self.tapped['alter']=0;self.buffs['host']=(-2,-1)
   self.state();self.finish()
  target='other' if m=='unbound' else 'host';power=self.stats('host')[0] if self.creature('host') else 0
  if c==751 and target=='host' and m!='removed':
   def choose():
    self.fund(p,[0,0,2 if m=='short_payment' else 3 if m=='pay' else 0,0,0,0])
   self.destroy(target,choose)
  else:self.destroy(target)
  if target=='host' and m!='removed':
   if c in (751,5436,10771):self.move('host','hand')
   elif c in (2280,12499):self.rebind('host',p)
   elif c in (5935,8570,13014):
    qty=1 if c!=13014 else max(0,power)
    if qty:self.make_tokens('Elephant' if c==5935 else 'Griffin' if c==8570 else 'Soldier',qty,3 if c==5935 else 2 if c==8570 else 1,3 if c==5935 else 2 if c==8570 else 1,8 if c==5935 else 32)
   if c==751 and m=='pay':self.move('source','hand');self.wallet[p]=list(ZERO)
  if c==8570 and m=='death':
   token=next(iter(self.token_meta));self.combat(token,'other',0);self.life[q]-=2
  if c==13014 and m=='negative_power':self.move('alter','graveyard')
  self.state();self.finish()

 def setup_return(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  name='Kami of False Hope' if c==7595 and m=='nonlegend' else 'Kari Zev, Skyship Raider' if c==7595 and m in ('legend_creature','replay') else 'Helvault' if c==7595 and m=='legend_artifact' else 'Sage of Lat-Nam'
  if c==18539:name='Holy Strength' if m=='aura' else 'Vulshok Morningstar' if m in ('equipment','source_removed','replay') else 'Sage of Lat-Nam'
  self.add('host',name,q if m in ('foreign','foreign_target') else p,'battlefield')
  if m!='alone':self.add('other','Dazzling Ramparts',q,'battlefield')
  if c==18539 and name=='Holy Strength':
   # Pay/attach the Aura rather than seeding an unattached Aura battlefield row.
   self.setup=[(r,s,0 if r=='host' else z,i,f) for r,s,z,i,f in self.setup];self.objects['host']['zone']='hand';self.add('aura_host','Sage of Lat-Nam',p,'battlefield')
  if c==7595 and m=='legend_artifact':self.objects['kill']['name']='Naturalize';self.setup=[(r,s,z,self.rows['Naturalize']['csvid'] if r=='kill' else i,f) for r,s,z,i,f in self.setup]
  if c==18539:
   self.add('flight_wall','Furnace Whelp' if m=='first_strike' else 'Loxodon Smiter',q,'battlefield')
   if m in ('aura','equipment','replay'):self.add('return_name_anchor',name,p,'hand')
 def return_family(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  if c==9363:
   if p==1 and m in ('own','foreign','replay'):
    # The native AI offers this hand spell only in a real destruction window.
    self.begin_cast('kill','host');self.fund(p,self.cost('source'));self.emit('choose_regeneration',ref='source',player=p);self.emit('choose_target',ref='host',player=p);self.resolve_plain();self.wallet[p]=list(ZERO);self.move('source','graveyard');self.move('kill','graveyard');self.move('host','graveyard');self.rebind('host',self.owners['host']);self.mana('assert_mana',p);self.state();self.finish();return
   self.begin_cast('source','host');self.resolve_plain();self.move('source','graveyard');self.state();self.finish()
   if m=='expired':self.advance();self.emit('untap_step',player=self.current_turn);self.resolve_plain()
   if m=='exile':
    self.spell('exile','host');self.life[self.owners['host']]+=self.stats('host')[0];self.move('host','exile');self.state();self.finish();return
   self.destroy('host')
   if m!='expired':self.rebind('host',self.owners['host'])
   self.state();self.finish();return
  self.source()
  if c==18539:
   if m=='first_strike':self.combat('source','flight_wall',1);self.move('flight_wall','graveyard');self.damage['source']=0;self.state();self.finish();return
   if m=='flying_first_strike':
    self.combat('source','flight_wall',0);self.life[q]-=3;self.state();self.finish();return
   if self.objects['host']['name']=='Holy Strength':
    self.begin_cast('host','aura_host');self.resolve_plain();self.move('host','battlefield');self.tapped['host']=0;self.buffs['aura_host']=(1,2);self.state();self.finish()
   if m=='source_removed':self.destroy('source');self.state();self.finish()
   eligible=m not in ('foreign','nonmatching','source_removed')
   spell='remove' if 'Creature' not in self.oracle[self.objects['host']['name']]['type_line'] else 'kill'
   self.destroy('host',spell=spell)
   if self.objects['host']['name']=='Holy Strength':self.buffs.pop('aura_host',None)
   self.state();self.finish()
   if eligible:
    # The native delayed optional ability is a real independent legacy.
    if p==0:self.emit('choose_trigger',ref='return_name_anchor',player=p)
   self.endstep()
   if eligible:self.move('host','hand')
   self.state();self.finish();return
  target='source' if c==7595 and m=='self_death' else 'host';self.destroy(target)
  if c==7595:
   if m not in ('nonlegend','self_death'):self.move('host','hand')
   self.state();self.finish();return
  self.state();self.finish()
  if m=='source_removed':self.remove_source();self.state();self.finish()
  self.endstep()
  if m!='alone':self.rebind('host',self.owners['host'])
  self.state();self.finish()

 def setup_search(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  self.add('host','Sage of Lat-Nam' if c!=5747 or m=='nongreen' else 'Wirewood Elf',q if m in ('foreign','foreign_host') else p,'battlefield')
  seat=self.objects['host']['player'];self.search_seat=seat if c in (4167,5747) else p
  name='Kami of False Hope' if c==4167 else self.objects['host']['name']
  self.deck(self.search_seat,['Forest'] if m=='wrong_name' else [name,name]);self.search_name=name
  if m=='token_death':self.add('factory','Fists of Ironwood',p,'hand')
 def search(self):
  c,p,m=self.csvid,self.owner,self.mode;seat=self.search_seat
  if c==4167:self.aura_source()
  else:self.source()
  if m=='removed':self.remove_source();self.state();self.finish()
  if m=='token_death':
   self.begin_cast('factory','host');self.resolve_plain();self.move('factory','battlefield');self.tapped['factory']=0;tokens=self.make_tokens('Saproling',2,1,1,8);self.state();self.finish()
   def token_choice():
    if c==5747:self.emit('choose_optional_zone',player=seat,value=self.rows[self.search_name]['csvid'])
   self.destroy(tokens[0],token_choice);self.move(tokens[0],'ceased')
   if c==5747:self.emit('assert_forced_zone_choices',value=0);self.emit('assert_shuffle_count',player=seat,value=0)
   self.state();self.finish();return
  eligible=m not in ('removed','nongreen') and not(c==3869 and m=='foreign')
  def choices():
   if eligible:
    if c==3869:self.choice()
    if m in ('decline','wrong_name'):self.emit('choose_optional_zone',player=seat,value=self.rows['Forest' if m=='wrong_name' else self.search_name]['csvid'])
    else:self.emit('choose_zone_card',player=seat,value=self.rows[self.search_name]['csvid'])
    if c==3869:self.emit('choose_optional_zone',player=seat,value=self.rows['Forest' if m=='wrong_name' else self.search_name]['csvid'])
  self.destroy('host',choices);self.state_before_search=False
  if eligible:
   self.emit('assert_forced_zone_choices',value=0);self.emit('assert_shuffle_count',player=seat,value=1)
   if m not in ('decline','wrong_name'):
    r=self.library[seat][0]
    if c==3869:self.move(r,'hand')
    else:self.rebind(r,seat)
  self.state();self.finish()

 def setup_equipment(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  self.add('host','Devoted Retainer' if c==7328 and m!='nonsamurai' else 'Sage of Lat-Nam',p,'battlefield')
  if c==7328 and m=='source_exile':self.objects['exile']['name']='Scour from Existence';self.setup=[(r,s,z,self.rows['Scour from Existence']['csvid'] if r=='exile' else i,f) for r,s,z,i,f in self.setup]
  if c==9108 and m!='empty_hand':self.add('gift','Furnace Whelp',p,'hand')
  if c==14072:
   self.deck(p,['Forest']*3);self.deck(q,['Forest']*3)
   if m=='foreign_upkeep':self.add('theft','Control Magic',q,'hand')
 def equipment(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode;self.source();self.equip()
  if m=='source_removed':self.remove_source();self.state();self.finish()
  if c==14072:
   if m=='vigilance':self.combat('host');self.life[q]-=3;self.state();self.finish();return
   if m in ('upkeep','foreign_upkeep','replay'):
    seat=p
    if m=='foreign_upkeep':self.begin_cast('theft','host');self.resolve_plain();self.move('theft','battlefield');self.rebind('host',q);self.buffs['host']=(2,0);seat=q;self.state();self.finish()
    self.upkeep(seat);self.draw_one(seat);self.state();self.finish();return
   self.destroy('host')
   if m=='death_transfer':self.rebind('source',q)
   self.state();self.finish();return
  if c==7328 and m in ('source_grave','source_exile'):
   if m=='source_grave':self.remove_source();self.move('host','exile')
   else:self.spell('exile','source');self.move('source','exile');self.buffs.pop('host',None);self.attached=None
   self.state();self.finish();return
  def choose():
   if c==9108 and m not in ('source_removed','empty_hand'):
    if p==0:self.emit('choose_trigger',ref='source',player=p)
    if m=='decline':self.emit('choose_optional_zone',player=p,value=self.rows['Furnace Whelp']['csvid'])
    else:self.emit('choose_zone_card',player=p,value=self.rows['Furnace Whelp']['csvid'])
  self.destroy('host',choose)
  if c==7328 and m!='nonsamurai':self.rebind('host',p)
  if c==9108 and m not in ('decline','empty_hand','source_removed'):
   self.rebind('gift',p);self.attached='gift';self.buffs['gift']=(2,2)
  self.state();self.finish()

 def setup_land(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  self.add('land','Forest',q if m=='foreign_land' else p,'graveyard' if c==14493 and m in ('entry_land','replay') else 'battlefield')
  self.add('raze','Stone Rain',p,'hand')
  if c==8545:self.deck(p,['Forest'] if m=='wrong_subtype' else ['Plains'])
  if c==7478 and m=='exile':self.objects['exile']['name']='Scour from Existence';self.setup=[(r,s,z,self.rows['Scour from Existence']['csvid'] if r=='exile' else i,f) for r,s,z,i,f in self.setup]
  if m=='token_combat':self.add('blocker','Dazzling Ramparts',q,'battlefield')
 def land(self):
  c,p,q,m=self.csvid,self.owner,self.foe,self.mode
  if c==14493:
   if self.objects['land']['zone']=='graveyard':
    self.source(choices=lambda:self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid']),after=lambda:self.rebind('land',p));return
   self.source();self.state();self.finish()
   if m=='source_removed':self.destroy('source');self.state();self.finish()
   self.destroy('land',spell='raze')
   if m not in ('foreign_land','source_removed'):self.make_tokens('Elemental',1,5,3,8)
   self.state();self.finish();return
  self.source()
  if m=='mana':
   self.emit('activate',ref='source',value=1);self.tapped['source']=1;self.wallet[p][5 if c==8545 else 0]=1;self.emit('assert_stack',value=0);self.state();self.finish();return
  if m=='exile':
   # A real permanent exile is needed for a land; Swords cannot target it.
   self.begin_cast('exile','source');self.resolve_plain();self.move('exile','graveyard');self.move('source','exile');self.state();self.finish();return
  def choose():
   if c==8545:
    if m in ('decline','wrong_subtype'):self.emit('choose_optional_zone',player=p,value=self.rows['Forest' if m=='wrong_subtype' else 'Plains']['csvid'])
    else:self.emit('choose_zone_card',player=p,value=self.rows['Plains']['csvid'])
  self.destroy('source',choose,spell='raze')
  if c==7478:
   refs=self.make_tokens('Spirit',1,1,1,0)
   if m=='token_combat':self.combat(refs[0],'blocker',1);self.damage['blocker']=1
  else:
   self.emit('assert_forced_zone_choices',value=0);self.emit('assert_shuffle_count',player=p,value=1)
   if m not in ('decline','wrong_subtype'):
    ref=self.library[p][0];self.rebind(ref,p);self.tapped[ref]=1
  self.state();self.finish()


setattr(FollowerBoard,'return',FollowerBoard.return_family)

def expand(name,c,d,shape,selected,rows,oracle):
 from recipes import step
 from upkeep_mandatory_payments_recipes import ZONES
 from death_trigger_zone_transitions_recipes import validate_witnesses
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=FollowerBoard(c,name,mode,int(p),rows,oracle);b.run();actions=[]
  for raw in b.steps:
   if raw[0]=='upkeep_step':actions.append(step('upkeep_step',player=raw[4]))
   elif raw[0]=='play_land':actions.append(step('play_land',ref=raw[1],value=raw[5]))
   else:actions.extend(operations([raw]))
  out.append(dict(name=f'{PREFIX}_{c}_{mode}_{p}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped']} if flags==8 else {})) for r,p,z,i,flags in b.setup],steps=actions,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out
