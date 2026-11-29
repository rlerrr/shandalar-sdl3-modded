"""Six disjoint Entwine followers; reuse immutable calibrated pilot actions."""
from copy import deepcopy
import entwine_modal_effects_recipes as m
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO

JOURNEY,REAP,SIGHT,ROT,SOLAR,CASCADE=6692,6942,6952,6955,6786,6810
MODES={JOURNEY:('search','additional','both','additional_expiry','offturn_land','empty_search','extra_short','countered','short','replay'),
 REAP:('destroy','own_land','tutor','both','empty_search','lost_land','extra_short','countered','short','replay'),
 SIGHT:('opponent','own','both','short_library','one_card','empty','extra_short','countered','short','replay'),
 ROT:('deadly','drain','both','drain_grown','own_drain','indestructible','expiry','extra_short','countered','short','replay'),
 SOLAR:('small','large','both','power_changed','lands_short','countered','short','replay'),
 CASCADE:('shuffle','draw','both','extra_short','countered','short','replay')}
HUMAN_ONLY={(c,k):'human-only' for c,keys in ((JOURNEY,('search','both','replay')),(REAP,('tutor','both','replay'))) for k in keys}
GAPS={c:['Whole printed Oracle and typed base/Entwine costs remain independent of native implementation. Source-specific mode/zone inputs are prospective until actual capture; arbitrary multiplayer and unrestricted priority sequences are unobserved.'] for c in MODES}
for c in (JOURNEY,REAP):GAPS[c]+=['Human affirmative optional hidden searches use actual named offered inputs. Actor1 positive optional search outcomes are held; its other mode, empty eligible search, paid/countered and denial controls remain. Hidden-search visibility is not inferred from movement.']
GAPS[JOURNEY]+=['Additional land plays use actual play_land and live history, including offturn denial and next-turn normal limit. No play-history or permission setter is used.']
GAPS[REAP]+=['Entwine has a sole land target. When that target is bounced before resolution, Oracle counters the entire spell and no tutor/shuffle is due. An unexpected native optional search can be declined by the documented optional-zone selector without forcing a success; shuffle0 remains the independent mandatory no-effect receipt.']
GAPS[SIGHT]+=['Human top-card reordering is a real named selection followed by Done; native AI ordering remains free, with identical-card worlds making every legal ordering observationally equivalent. One-card display acknowledgement and empty-library no-offer are separately modeled. No fixed native AI priority order is an Oracle expectation.']
GAPS[ROT]+=['Damage/death observations follow an actual paid Shock to the creature plus a separately declared paid Shock to the opponent as a real carrier before cleanup. Its2 player damage is explicitly included in every outcome; no silent damage flush or synthetic event is used.']
GAPS[CASCADE]+=['Identical Forest libraries make shuffle permutations immaterial while owner hand/grave/library multisets and one real shuffle each remain exact. Draw7 is after the combined shuffle; the spell on stack is not included in its own shuffle.']

class Board(m._PilotBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.extra=m.typed_entwine(oracle[name]);self.mode_key='both' if mode in ('countered','short','extra_short','replay') else mode
  self.build()
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if c==REAP and mode=='lost_land':self.add('answer','Boomerang',owner,'hand')
  self.setup=[(r,p,z,i,(1 if p==owner and mode=='short' else 8) if z==1 else flags) for r,p,z,i,flags in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped[r]=int(mode=='short' and o['player']==owner)
 def build(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.mode_key
  if c==JOURNEY:
   for i in range(5):self.add('land'+str(i),'Forest',p,'hand')
   if k in ('search','both'):
    self.add('find0','Plains',p,'library');self.add('find1','Island',p,'library')
  elif c==REAP:
   self.add('land','Forest',p if k=='own_land' else q,'battlefield')
   if k!='empty_search':self.add('found','Izzet Guildgate',p,'library')
  elif c==ROT:
   self.add('victim','Dazzling Ramparts',q,'battlefield');self.add('ally','Wild Mongrel',p,'battlefield');self.add('shield','Darksteel Myr',q,'battlefield');self.add('hit','Shock',p,'hand');self.add('carrier','Shock',p,'hand');self.add('kill','Murder',p,'hand')
   if k=='drain_grown':self.add('growth','Giant Growth',p,'hand')
  elif c==SOLAR:
   for seat in (p,q):
    self.add('small'+str(seat),'Wild Mongrel' if seat==p else 'Sage of Lat-Nam',seat,'battlefield');self.add('large'+str(seat),'Loxodon Smiter' if seat==p else 'Boggart Brute',seat,'battlefield')
   self.add('shield','Darksteel Myr',p,'battlefield')
   for i in range(1 if k=='lands_short' else 2):self.add('land'+str(i),'Forest',p,'battlefield')
   if k=='power_changed':self.add('growth','Giant Growth',p,'hand')
  elif c==CASCADE:
   for seat,hand,grave in ((p,2,1),(q,3,2)):
    for i in range(hand):self.add(f'hand{seat}_{i}','Forest',seat,'hand')
    for i in range(grave):self.add(f'grave{seat}_{i}','Forest',seat,'graveyard')
  elif c!=SIGHT:raise AssertionError(c)
  for seat in (0,1):
   if c==SIGHT:
    n=0 if k=='empty' else 1 if k=='one_card' else 3 if k=='short_library' else 5
    names=(['Forest']*n) if p==1 else list(('Forest','Island','Mountain','Swamp','Plains')[:n])
   elif c==JOURNEY and k=='empty_search' and seat==p:names=['Izzet Guildgate']*3
   elif c==REAP and k=='empty_search' and seat==p:names=['Sage of Lat-Nam']*3
   else:names=['Forest']*16
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def play(self,r,allowed):
  self.emit('refresh');self.emit('play_land',ref=r,value=int(allowed))
  if allowed:self.move(r,'battlefield');self.tapped[r]=0
  self.done()
 def select_decline(self,name):self.emit('choose_optional_zone',player=self.owner,value=self.rows[name]['csvid'])
 def journey(self):
  p,k=self.owner,self.mode_key;idx=0 if k in ('search','empty_search') else 1 if k in ('additional','additional_expiry','offturn_land') else 2
  if not self.begin_spell(idx):return
  if idx in (0,2):
   if k=='empty_search':self.select_decline('Izzet Guildgate')
   else:
    for r in ('find0','find1'):self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  self.settle_source()
  if idx in (0,2):
   if k!='empty_search':
    for r in ('find0','find1'):self.move(r,'hand')
   self.emit('assert_forced_zone_choices',value=0);self.emit('assert_shuffle_count',player=p,value=1)
  self.done()
  if idx in (1,2):
   if k=='offturn_land':self.advance();self.play('land0',False);return
   for i in range(4):self.play('land'+str(i),i<3)
   if k=='additional_expiry':self.advance();self.advance();self.play('land3',True);self.play('land4',False)
 def reap(self):
  p,k=self.owner,self.mode_key;idx=0 if k in ('destroy','own_land') else 1 if k in ('tutor','empty_search') else 2
  if not self.begin_spell(idx,[('target','land')] if idx!=1 else []):return
  if k=='lost_land':
   self.fund(p,self.cost('answer'));self.emit('choose_target',ref='land',player=p);self.select_decline('Izzet Guildgate');self.emit('cast_response',ref='answer',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard');self.move('land','hand');self.emit('assert_forced_zone_choices',value=0);self.emit('assert_shuffle_count',player=p,value=0);self.done();return
  if idx in (1,2):
   if k=='empty_search':self.select_decline('Sage of Lat-Nam')
   else:self.emit('choose_zone_card',player=p,value=self.rows['Izzet Guildgate']['csvid'])
  self.settle_source()
  if idx in (0,2):self.die('land')
  if idx in (1,2):
   if k!='empty_search':self.rebind('found',p);self.tapped['found']=1
   self.emit('assert_forced_zone_choices',value=0);self.emit('assert_shuffle_count',player=p,value=1)
  self.done()
 def sight(self):
  p,q,k=self.owner,self.foe,self.mode_key;idx=0 if k=='opponent' else 1 if k=='own' else 2;seats=([q] if idx==0 else [p] if idx==1 else [q,p]);chosen={}
  if not self.begin_spell(idx):return
  for seat in seats:
   top=self.library[seat][:5]
   if len(top)==1:self.emit('choose_zone',player=p,value=-1)
   elif len(top)>1 and p==0:
    r=top[-1];self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid']);self.emit('choose_zone',player=p,value=-1);chosen[seat]=r
  self.settle_source()
  for seat,r in chosen.items():self.library[seat].remove(r);self.library[seat].insert(0,r)
  self.done()
 def solar(self):
  p,k=self.owner,self.mode_key;idx=0 if k in ('small','power_changed') else 1 if k=='large' else 2
  if k=='lands_short':
   self.fund(p,self.cost('source'));self.emit('choose_dialog',player=p,value=2)
   if p==0:self.emit('choose_target',ref='land0',player=p)
   self.emit('cast',ref='source',value=0);self.done();return
  if k=='power_changed':self.spell('growth','small'+str(p));self.buffs['small'+str(p)]=(3,3);self.done()
  if not self.begin_spell(idx,sacrifice=['land0','land1'] if idx==2 else []):return
  self.settle_source()
  for r,o in list(self.objects.items()):
   if self.alive(r) and self.creature(r) and r!='shield':
    power=self.stats(r)[0]
    if idx==2 or idx==0 and power<=2 or idx==1 and power>=3:self.die(r)
  self.done()
 def rot(self):
  p,q,k=self.owner,self.foe,self.mode_key;idx=0 if k=='deadly' else 1 if k in ('drain','drain_grown','own_drain') else 2
  if k=='drain_grown':self.spell('growth','victim');self.buffs['victim']=(3,3);self.done()
  if not self.begin_spell(idx):return
  self.settle_source();self.done()
  if k=='expiry':self.advance()
  target='ally' if k=='own_drain' else 'shield' if k=='indestructible' else 'victim';toughness=self.stats(target)[1];drain=idx in (1,2) and k!='expiry';deadly=idx in (0,2) and k!='expiry'
  if idx==1:self.spell('kill',target)
  else:self.spell('hit',target)
  # A separately paid real damage action completes the actual damage window.
  self.fund(p,self.cost('carrier'));self.emit('choose_player',player=p,value=q);self.emit('cast',ref='carrier',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.resolve_plain();self.move('carrier','graveyard');self.life[q]-=2
  dies=target!='shield' and (idx==1 or deadly)
  if dies:
   controller=self.objects[target]['player'];self.die(target)
   if drain:self.life[controller]-=toughness
  else:self.damage[target]=2
  self.done()
 def cascade(self):
  p,k=self.owner,self.mode_key;idx=0 if k=='shuffle' else 1 if k=='draw' else 2
  if not self.begin_spell(idx):return
  self.settle_source()
  if idx in (0,2):
   for seat in (0,1):
    for r,o in list(self.objects.items()):
     if o['player']==seat and o['zone'] in ('hand','graveyard') and r!='source':self.move(r,'library');self.library[seat].append(r)
    self.emit('assert_shuffle_count',player=seat,value=1)
  else:
   for seat in (0,1):self.emit('assert_shuffle_count',player=seat,value=0)
  if idx in (1,2):
   for seat in (0,1):self.draw(seat,7)
  self.done()
 def run(self):
  self.begin()
  if self.mode=='short':self.short();return
  if self.mode=='extra_short':self.reject_mode();return
  method={JOURNEY:self.journey,REAP:self.reap,SIGHT:self.sight,ROT:self.rot,SOLAR:self.solar,CASCADE:self.cascade}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()
