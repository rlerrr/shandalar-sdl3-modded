"""Whole-Oracle paid battlefield-to-owner-hand transitions; private calibration."""
from functools import lru_cache
import json
from pathlib import Path
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
from upkeep_followup_movement_and_control_recipes import Scene as Board,ZONE,shaped_steps as base_steps

FAMILY='activated_bounce_transitions'
LABEL='ActivatedBounceTransitionsRecipe'
SEED=9006
SPIRIT,SEAL,SHARD,BOUNCER,LAB,ROUTES=1499,4758,6643,4655,6239,1175
ZERO=(0,)*6
MODES={SPIRIT:('return','tapped','foreign_source','recast'),
 SEAL:('own','enemy','foreign_owner','no_creature'),
 SHARD:('blue','generic','enemy','paid_tax','declined_tax','tapped','short_fee'),
 BOUNCER:('own','enemy','foreign_owner','no_card','short_fee','tapped','sick'),
 LAB:('printed_fee','funded','mana','tapped','nonwizard'),
 ROUTES:('own_land','foreign_owner','draw','short_fee','no_land')}
FILES={SPIRIT:'ice_age.c',SEAL:'nemesis.c',SHARD:'mirrodin.c',BOUNCER:'mercadian_masques.c',LAB:'onslaught.c',ROUTES:'mercadian_masques.c'}
GAPS={
 LAB:['Printed {1}{U} bounce is tested independently from the native overfunded mode-discovery path. The normal mana ability is separate; no activation-mode success is inferred from raw can_activate.'],
 SHARD:['Both tax choices are real human dialogs; AI defender strategy is not forced. No between-resolution priority window is claimed.'],
 ROUTES:['The real hand selector chooses a single unique land in the draw-mode control.'],
 SPIRIT:['The native information dialog on resolution is acknowledged without changing its printed zero-cost return.'],
 SEAL:['Target-loss response and countered-activation effects are held for later calibrated expansion.'],
 BOUNCER:['Target-loss response and countered-activation effects are held for later calibrated expansion.'],
}
PROFILE=Path(__file__).with_name('data')/f'{FAMILY}_wave9_profiles.json'
@lru_cache(maxsize=1)
def pins():return json.loads(PROFILE.read_bytes())
def mode_seats(cid):
 for mode in MODES[cid]:
  # Tax acceptance is a human choice, not an AI strategy assertion.
  for actor in ((0,) if cid==SHARD and mode in ('paid_tax','declined_tax') else (0,1)):
   yield mode,actor
def shape(record,cid):
 pin=pins()['sources'].get(record.get('name'))
 if cid not in MODES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal':raise ValueError('whole pinned normal bounce source required')
 return dict(csvid=cid,cost=[0]*6 if record['type_line']=='Land' else cost_from_oracle(record))
def variants(s):return [f'{m}_{p}' for m,p in mode_seats(s['csvid'])]
def spec(d,record):
 pin=pins()['sources'].get(record.get('name'))
 if not pin:raise ValueError('missing bounce source')
 s=shape(record,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or d.get('oracle_text')!=record['oracle_text'] or not exact(d.get('params'),s):raise ValueError('whole versioned bounce declaration required')
 if type(v)is not list or not v or len(v)!=len(set(v)) or any(type(x)is not str for x in v) or set(v)-set(variants(s)):raise ValueError('distinct explicit bounce variants required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for name,pin in pins()[group].items():
   if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']):raise ValueError('changed bounce identity: '+name)

class Scene(Board):
 def require(self,ref,prop,value):self.emit('require_card',ref,prop=prop,value=value)
 def relocate(self,ref,seat,zone):
  name,old,oldzone=self.cards[ref];self.zones[old][oldzone].remove(ref);self.zones[seat][zone].append(ref);self.cards[ref]=name,seat,zone
 def borrowed(self,ref):
  """Actual paid Confiscate changes control; original-owner ledger is explicit."""
  name,owner,zone=self.cards[ref];new=1-owner
  if new!=self.actor:self.next_main(new)
  self.add('steal','Confiscate',new,'hand');self.cast_permanent('steal',target=ref)
  self.relocate(ref,new,'battlefield');alias='borrowed'
  self.emit('bind_permanent',alias,player=new,value=self.id(ref),index=-1)
  self.require(alias,'in_play',1);return alias,owner,new
 def play_source(self):
  if self.cid==LAB:
   self.emit('play_land','source',value=1);self.move('source','battlefield');self.prop('source','in_play',1)
  else:self.cast_permanent()
 def activate(self,ref,budget=ZERO,*,mode=None,target=None,discard=False,remaining=ZERO):
  player=self.actor
  self.mana(player,budget,write=True);self.emit('refresh')
  self.emit('require_can_activate',ref,value=1)
  if mode:self.emit('choose_activation_mode',ref,player=player,prop=mode,value=1)
  if discard:self.emit('discard_policy',value=1)
  if target:self.emit('choose_target',target,player=player)
  self.emit('activate',ref,value=1)
  if mode:self.emit('require_activation_mode',value=1)
  self.emit('assert_unused_choices',value=0)
  if discard:self.emit('discard_policy',value=0)
  self.emit('assert_stack',value=1);self.mana(player,remaining)
 def bounce(self,ref,owner):self.relocate(ref,owner,'hand')
 def denied(self,budget=ZERO):
  self.mana(self.actor,budget,write=True);self.emit('refresh');self.emit('can_activate','source',value=0)
  self.mana(self.actor,budget);self.mana(self.actor,write=True)
 def tap_source(self):
  self.add('tapper','Icy Manipulator',self.actor,'hand');self.cast_permanent('tapper')
  self.activate('tapper',(1,0,0,0,0,0),target='source');self.prop('tapper','tapped',1)
  self.resolve();self.prop('source','tapped',1)
 def play(self):
  self.emit('turn',player=self.actor)
  for p in (0,1):self.mana(p,write=True)
  mode=self.mode
  if self.cid==BOUNCER and mode!='no_card':self.add('discard','Mountain',self.actor,'hand')
  if self.cid==ROUTES and mode=='draw':self.add('discard','Forest',self.actor,'hand')
  self.play_source()
  if self.cid==SPIRIT:self.spirit()
  elif self.cid==ROUTES:self.routes()
  elif self.cid==LAB:self.lab()
  else:self.targeted()
  self.receipts()
 def spirit(self):
  ref,owner='source',self.actor
  if self.mode=='foreign_source':
   ref,owner,controller=self.borrowed('source');self.actor,self.foe=controller,owner
   # Confiscate will be placed into its owner's graveyard when its target leaves.
  if self.mode=='tapped':self.tap_source()
  self.activate(ref)
  self.require(ref,'in_play',1)
  self.emit('choose_dialog',player=self.actor,value=0)
  self.resolve();self.bounce('source',owner)
  if self.mode=='foreign_source':self.move('steal','graveyard')
  if self.mode=='recast':
   self.emit('bind_hand','again',player=owner,value=SPIRIT,index=-1)
   # Actual same object is now back in hand, selected by identity, paid and recast.
   cost=cost_from_oracle(self.oracle[self.name]);self.mana(owner,cost,write=True);self.emit('refresh')
   self.emit('cast','again',value=1);self.mana(owner);self.resolve();self.move('source','battlefield')
   self.prop('again','power',2);self.prop('again','toughness',2)
 def targeted(self):
  cid,mode=self.cid,self.mode
  if cid==BOUNCER and mode!='sick':self.next_own_main()
  if mode=='tapped':self.tap_source()
  if cid==SEAL and mode=='no_creature':self.denied();return
  seat=self.foe if mode in ('enemy','foreign_owner') else self.actor
  self.add('target','Hill Giant',seat,'battlefield');target,owner='target',seat
  if mode=='foreign_owner':target,owner,_=self.borrowed('target')
  if mode in ('short_fee','no_card','sick') or mode=='tapped' and cid in (SHARD,BOUNCER):
   self.denied((2,0,0,0,0,0) if cid==SHARD and mode=='short_fee' else ZERO if mode=='short_fee' else (0,0,1,0,0,0));return
  budget=(3,0,0,0,0,0) if mode=='generic' else (0,0,1,0,0,0) if cid in (SHARD,BOUNCER) else ZERO
  self.activate('source',budget,target=target,discard=cid==BOUNCER)
  if cid==BOUNCER:self.move('discard','graveyard')
  if cid==SEAL:self.move('source','graveyard')
  else:self.prop('source','tapped',1)
  if cid in (SEAL,BOUNCER):
   cost_ref='source' if cid==SEAL else 'discard'
   self.emit('assert_zone_multiplicity',player=self.actor,zone='graveyard',index=self.id(cost_ref),value=1)
  self.require(target,'in_play',1)
  if cid==SHARD and mode in ('paid_tax','declined_tax'):
   self.mana(self.actor,(1,0,0,0,0,0),write=True);self.emit('refresh')
   self.emit('choose_dialog',player=self.actor,value=0 if mode=='paid_tax' else 1)
  self.resolve()
  if cid==SHARD and mode=='declined_tax':self.mana(self.actor,(1,0,0,0,0,0));self.mana(self.actor,write=True)
  if not(cid==SHARD and mode=='paid_tax'):
   self.bounce('target',owner)
   if mode=='foreign_owner':self.move('steal','graveyard')
 def lab(self):
  mode=self.mode
  if mode=='mana':
   self.emit('activate','source',value=1);self.emit('assert_stack',value=0);self.prop('source','tapped',1)
   self.mana(self.actor,(1,0,0,0,0,0));self.mana(self.actor,write=True);return
  if mode=='tapped':self.tap_source();self.denied((1,0,1,0,0,0));return
  self.add('target','Hill Giant' if mode=='nonwizard' else 'Prodigal Sorcerer',self.actor,'battlefield')
  if mode=='nonwizard':
   # A legal colorless mana ability remains available; no bounce selection exists.
   self.emit('activate','source',value=1);self.mana(self.actor,(1,0,0,0,0,0));self.mana(self.actor,write=True);return
  budget=(2,0,1,0,0,0) if mode=='funded' else (1,0,1,0,0,0)
  self.activate('source',budget,mode='Bounce a wizard you control',target='target',remaining=(1,0,0,0,0,0) if mode=='funded' else ZERO)
  self.require('target','in_play',1);self.resolve();self.bounce('target',self.actor)
  if mode=='funded':self.mana(self.actor,(1,0,0,0,0,0));self.mana(self.actor,write=True)
 def routes(self):
  mode=self.mode
  if mode=='draw':
   self.mana(self.actor,(1,0,0,0,0,0),write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
   self.emit('choose_activation_mode','source',player=self.actor,prop='Discard a land card and draw',value=1)
   self.emit('choose_zone_card',player=self.actor,zone='hand',value=self.id('discard'))
   self.emit('activate','source',value=1);self.emit('require_activation_mode',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
   self.move('discard','graveyard');self.mana(self.actor);self.resolve();self.move('own_top','hand');return
  if mode=='no_land':self.denied((1,0,0,0,0,0));return
  seat=self.foe if mode=='foreign_owner' else self.actor
  self.add('target','Mountain',seat,'battlefield',state=int(mode=='short_fee'));target,owner='target',seat
  if mode=='foreign_owner':target,owner,_=self.borrowed('target')
  if mode=='short_fee':self.denied();return
  self.activate('source',(1,0,0,0,0,0),mode='Return a land to your hand',target=target)
  self.require(target,'in_play',1);self.resolve();self.bounce('target',owner)
  if mode=='foreign_owner':self.move('steal','graveyard')

def shaped_steps(raw):
 for row,step in zip(raw,base_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op=='choose_activation_mode':step=dict(op=op,ref=ref,player=p,mode_label=prop,allow_auto_nonmana=bool(v),fallback_color=c)
  elif op in ('require_card','require_can_activate'):step['value']=v
  elif op=='discard_policy':step=dict(op=op,value=v)
  elif op=='choose_zone_card':step=dict(op=op,player=p,zone=tuple(ZONE)[z],value=v)
  yield step
def expand(name,csvid,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows)
 if s['csvid']!=csvid:raise ValueError('bounce CSVID changed')
 names={r['csvid']:n for n,r in rows.items() if r['kind'] in ('card','token')};out=[]
 for variant in selected:
  mode,p=variant.rsplit('_',1);scene=Scene(rows[name],int(p),mode,rows,oracle);scene.play();setup=[]
  for ref,p,z,cid,state in scene.setup:
   obj=dict(ref=ref,player=p,zone=tuple(ZONE)[z],name=names[cid])
   if state:obj['state']=[{1:'tapped',32:'token'}[state]]
   setup.append(obj)
  out.append(dict(name=f'{LABEL}_{csvid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(shaped_steps(scene.steps)),_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(csvid,[]))))
 return out


"""Additive full-Oracle compositions; calibrated six-card code stays byte intact."""
ORIGINAL=frozenset(MODES)
KARAKAS,TIME,CHARM,HOUND,PHELD,SHORE,WARD,HIBERNATION,PORTAL=694,817,1936,2099,2328,2707,3147,3381,3488
SHACKLES,BARRIN,MENTOR,LADY,DARTING,ALEXI,ORB=3556,3703,3961,4248,4446,4794,6118
CRUSHER,MASTERMIND,OBORO,HEIDAR,LINESSA,KNACK,REPLICA,HORN,HELIX,MODULE,GALE=7133,7146,7707,8382,8958,9738,11322,12522,13791,16340,17298
MODES.update({
 KARAKAS:('legend','enemy_legend','mana','tapped'),
 TIME:('permanent','land','enchanted_denied','attack','block'),
 CHARM:('return','short_fee','black_paid','black_declined','own_black','nonblack'),
 HOUND:('green','blue','foreign_owner','wrong_color','sick'),
 PHELD:('trample','flying','bounce_draw','bounce_declined','expiry'),
 SHORE:('two_islands','one_island','foe_islands','foreign_target','foreign_island'),
 WARD:('blue','white','foreign_host','return'),
 HIBERNATION:('self','own_sliver','enemy_sliver','non_sliver','removed'),
 PORTAL:('own','enemy','paid_tax','declined_tax','short_fee','tapped'),
 SHACKLES:('held_tapped','return_untap','foreign_host','short_fee'),
 BARRIN:('self_cost','other_cost','short_fee'),
 MENTOR:('own','self','foreign_owner','sick'),
 LADY:('own','enemy','foe_turn','after_attackers','sick'),
 DARTING:('return','short_fee','foreign_owner','recast','response'),
 ALEXI:('one','two','short_discard','short_fee'),
 ORB:('self_cost','other_cost','land','short_fee'),
 CRUSHER:('zero_colors','one_color','three_colors','bounce','destroy','counter_exhausted'),
 MASTERMIND:('creature','artifact','land','foreign_owner','short_fee','sick','response'),
 OBORO:('mana','return','tapped_return'),
 HEIDAR:('four_snow','three_snow','foe_snow','creature','sick'),
 LINESSA:('mv_two','mv_zero','grandeur','grandeur_empty','short_fee'),
 KNACK:('artifact','enchantment','sick','expiry','foreign_owner'),
 REPLICA:('own','enemy','foreign_owner','short_fee'),
 HORN:('return','cascade_accept','cascade_decline','cascade_threshold','short_fee'),
 HELIX:('artifact','enchantment','sick','expiry','foreign_owner'),
 MODULE:('creature_entry','foe_entry','bounce_recast','short_fee'),
 GALE:('self_tap','other_wizard','artifact','land_only','wizards_tapped'),
})
for _cid in set(MODES)-ORIGINAL-{KARAKAS,OBORO}:MODES[_cid]+=('countered',)
_native_cost=cost_from_oracle
def cost_from_oracle(record):return [0]*6 if 'Land' in record['type_line'] else _native_cost(record)
_pilot_mode_seats=mode_seats
def mode_seats(cid):
 if cid in ORIGINAL:yield from _pilot_mode_seats(cid);return
 for mode in MODES[cid]:
  # These rows explicitly select a real human choice among several legal objects.
  seats=(0,) if cid==PORTAL and mode in ('paid_tax','declined_tax') or cid in (BARRIN,ORB) and mode=='other_cost' or cid==PHELD and mode in ('bounce_draw','bounce_declined') else (0,1)
  for p in seats:yield mode,p
GAPS.update({
 TIME:['The actual end_combat_step dispatch observes the delayed sacrifice/damage; no intervening priority window within that trigger is claimed.'],
 HIBERNATION:['Native global provider-linked legacy is resolved by actual slot1 provenance; no fabricated activation proxy or grant.'],
 KNACK:['Cross-controller attached-legacy activation is a concrete driver boundary: attached_activated_legacy rejects effect.player != host.player. Foreign original ownership under the acting controller is tested through paid Confiscate. Target-loss response on an Activation parent is not exposed by cast_response.'],
 HELIX:['Cross-controller attached-legacy activation is a concrete driver boundary: attached_activated_legacy rejects effect.player != host.player. Foreign original ownership under the acting controller is tested through paid Confiscate. Target-loss response on an Activation parent is not exposed by cast_response.'],
 ALEXI:['Native target-count UI commits only after at least one selected target. Cancel at zero cancels the activation; no existing input declares an independent X=0. Printed legal X=0 remains untested, not normalized or baselined.'],
 LINESSA:['Grandeur resolution is one opaque callback. Its per-type choices follow actually offered native menus; exact final identities/ownership are asserted. The printed creature/artifact/enchantment/land choice order lacks an inter-menu observer. AI X target selection is not forced; the funded board has a single affordable opposing target.'],
 HORN:['Real Cascade nested casting resolves its free child during the original cast. No invented child-pending window. Random bottom exact contents and unchanged ordered suffix are asserted, without guessing a permutation.'],
 PHELD:['Optional opponent draw choices are exercised with a human opponent; AI preference is not asserted. Actual green Hippo identity is pinned independently with printed1/1/context color.'],
 CHARM:['Real opponent spell announcement triggers the printed optional fee; no synthetic trigger/history. The no-pay human path cancels the real mana request.'],
})
_PilotScene=Scene
class Scene(_PilotScene):
 def play(self):
  if self.cid in ORIGINAL:return super().play()
  self.emit('turn',player=self.actor)
  for p in (0,1):self.mana(p,write=True)
  if self.mode=='countered':self.countered();self.receipts();return
  if self.cid in (KNACK,HELIX):self.grant_spell()
  elif self.cid in (WARD,SHACKLES):self.aura()
  elif self.cid==CRUSHER:self.suncrusher()
  elif self.cid==HORN:self.horn()
  else:
   if self.cid in (KARAKAS,OBORO):self.emit('play_land','source',value=1);self.move('source','battlefield');self.prop('source','in_play',1)
   else:self.cast_permanent()
   if 'Creature' in self.oracle[self.name]['type_line']:self.stats('source')
   if self.cid in (DARTING,OBORO):self.self_return()
   elif self.cid==CHARM:self.charm()
   elif self.cid==PHELD:self.pheld()
   elif self.cid in (HOUND,MENTOR,LADY):self.joint_return()
   elif self.cid==SHORE:self.shore()
   elif self.cid in (BARRIN,ORB):self.sacrifice_cost()
   elif self.cid==ALEXI:self.alexi()
   elif self.cid==LINESSA:self.linessa()
   elif self.cid==HIBERNATION:self.sliver()
   elif self.cid==GALE:self.gale()
   elif self.cid==MODULE:self.module()
   elif self.cid==TIME and self.mode in ('attack','block'):self.time_combat()
   else:self.generic_target()
  self.receipts()
 def age(self):self.next_own_main()
 def pending_cost(self,ref,zone):
  self.emit('assert_zone_multiplicity',player=self.cards[ref][1],zone=zone,index=self.id(ref),value=1)
 def actual_counter(self,ref='source'):
  self.emit('announce_spell',ref);self.add('counter','Counterspell',self.foe,'hand')
  self.mana(self.foe,(0,0,2,0,0,0),write=True);self.emit('refresh')
  self.emit('cast_response','counter',value=1);self.emit('assert_unused_choices',value=0);self.mana(self.foe)
  self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
  self.move('counter','graveyard');self.move(ref,'graveyard')
 def countered(self):
  if self.cid in (KNACK,HELIX,WARD,SHACKLES):
   self.add('host','Hill Giant',self.actor,'battlefield');self.cast('source',target='host')
  else:self.cast('source')
  self.actual_counter()
  if self.cid in (KNACK,HELIX):self.emit('can_activate_granted_legacy','host',index=self.cid,value=0)
 def mode_use(self,label,budget=ZERO,*,target=None,player_target=None,choices=None,remaining=ZERO,ref='source'):
  self.mana(self.actor,budget,write=True);self.emit('refresh');self.emit('require_can_activate',ref,value=1)
  if label:self.emit('choose_activation_mode',ref,player=self.actor,prop=label,value=1)
  if choices:choices()
  if target:self.emit('choose_target',target,player=self.actor)
  if player_target is not None:self.emit('choose_player',player=self.actor,value=player_target)
  self.emit('activate',ref,value=1)
  if label:self.emit('require_activation_mode',value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor,remaining)
 def real_response(self,fee,*,targeted=False):
  self.add('removal','Unsummon',self.foe,'hand');self.cast('removal',target='source');self.emit('announce_spell','removal')
  self.mana(self.actor,fee,write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  if targeted:self.emit('choose_target','source',player=self.actor)
  self.emit('activate_response','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2);self.mana(self.actor)
  self.require('source','in_play',1);self.emit('resolve_response');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
  self.bounce('source',self.actor);self.move('removal','graveyard')
 def self_return(self):
  cid,mode=self.cid,self.mode
  fee=(1,0,0,0,0,0) if cid==OBORO else (0,0,1,0,0,0)
  if cid==OBORO and mode=='mana':
   self.mana(self.actor,write=True);self.emit('refresh')
   if self.actor==0:self.emit('choose_activation_mode','source',player=self.actor,prop='Get mana',value=0,color=2)
   self.emit('activate','source',value=1)
   if self.actor==0:self.emit('require_activation_mode',value=1)
   self.emit('assert_stack',value=0);self.prop('source','tapped',1);self.mana(self.actor,(0,0,1,0,0,0));self.mana(self.actor,write=True);return
  if mode=='short_fee':self.denied();return
  if mode=='response':self.real_response(fee);return
  ref,owner='source',self.actor
  if mode=='foreign_owner':ref,owner,controller=self.borrowed('source');self.actor,self.foe=controller,owner
  if mode=='tapped_return':self.tap_source()
  self.mode_use('Bounce Oboro' if cid==OBORO else None,fee,ref=ref)
  self.require(ref,'in_play',1);self.resolve();self.bounce('source',owner)
  if mode=='foreign_owner':self.move('steal','graveyard')
  if mode=='recast':
   self.emit('bind_hand','source',player=owner,value=cid,index=-1);self.cast_permanent();self.mode_use(None,fee);self.resolve();self.bounce('source',owner)
 def generic_target(self):
  cid,mode=self.cid,self.mode
  tap=cid in (KARAKAS,TIME,MASTERMIND,HEIDAR,PORTAL)
  if tap and 'Creature' in self.oracle[self.name]['type_line'] and mode!='sick':self.age()
  if cid==KARAKAS and mode=='mana':
   self.emit('activate','source',value=1);self.emit('assert_stack',value=0);self.mana(self.actor,(0,0,0,0,0,1));self.mana(self.actor,write=True);return
  if cid==HEIDAR:
   count=3 if mode=='three_snow' else 4
   for i in range(count):self.add('snow'+str(i),'Snow-Covered Island',self.foe if mode=='foe_snow' else self.actor,'battlefield',state=1)
  name='Isamaru, Hound of Konda' if cid==KARAKAS else 'Spellbook' if mode=='artifact' or mode=='permanent' and cid==TIME else 'Mountain' if mode=='land' and cid in (TIME,MASTERMIND) else 'Hill Giant'
  seat=self.foe if mode=='foreign_owner' or mode in ('enemy','enemy_legend','foreign_owner','permanent','land') and cid!=MASTERMIND else self.actor
  if cid==TIME:seat=self.foe
  self.add('target',name,seat,'battlefield',state=1 if name=='Mountain' else 0);target,owner='target',seat
  if mode=='foreign_owner':target,owner,_=self.borrowed('target')
  if cid==TIME and mode=='enchanted_denied':
   self.add('target_aura','Holy Strength',self.actor,'hand');self.cast_permanent('target_aura',target='target')
  fee={KARAKAS:ZERO,TIME:(2,0,2,0,0,0),MASTERMIND:(0,0,1,0,0,0),HEIDAR:(2,0,0,0,0,0),PORTAL:(1,0,0,0,0,0),REPLICA:(1,0,1,0,0,0)}[cid]
  if cid==TIME and mode=='enchanted_denied':
   self.mana(self.actor,fee,write=True);self.emit('refresh');self.emit('probe_activation_target','source',other='target',index=-1,value=0)
   self.mana(self.actor,fee);self.mana(self.actor,write=True);return
  bad=mode in ('short_fee','tapped','sick','enchanted_denied','three_snow','foe_snow')
  if mode=='tapped':self.tap_source()
  if bad:self.denied(ZERO if mode=='short_fee' else fee);return
  if mode=='response':self.real_response(fee,targeted=True);return
  self.mode_use('Bounce a legend' if cid==KARAKAS else None,fee,target=target)
  if cid==REPLICA:self.move('source','graveyard');self.pending_cost('source','graveyard')
  elif tap:self.prop('source','tapped',1)
  self.require(target,'in_play',1)
  if cid==PORTAL and mode in ('paid_tax','declined_tax'):
   self.mana(self.actor,(1,0,0,0,0,0),write=True);self.emit('refresh');self.emit('choose_dialog',player=self.actor,value=0 if mode=='paid_tax' else 1)
  self.resolve()
  if mode=='declined_tax':self.mana(self.actor,(1,0,0,0,0,0));self.mana(self.actor,write=True)
  if mode!='paid_tax':
   self.bounce('target',owner)
   if mode=='foreign_owner':self.move('steal','graveyard')
 def joint_return(self):
  cid,mode=self.cid,self.mode
  if mode!='sick':self.age()
  if mode=='foe_turn':self.next_main(self.foe)
  if mode=='after_attackers':
   for op in ('begin_attackers','finish_attackers','begin_blockers','advance_combat'):self.emit(op)
  if mode=='self':target,owner='source',self.actor
  else:
   name='Grizzly Bears' if cid==HOUND and mode!='blue' else 'Merfolk of the Pearl Trident' if cid==HOUND else 'Hill Giant'
   if mode=='wrong_color':name='Hill Giant'
   seat=self.foe if mode in ('enemy','foreign_owner') else self.actor
   self.add('target',name,seat,'battlefield');target,owner='target',seat
   if mode=='foreign_owner':target,owner,_=self.borrowed('target')
  fee=(1,0,0,0,0,0) if cid==HOUND else ZERO
  if mode in ('wrong_color','sick','foe_turn','after_attackers'):
   self.denied(fee)
   if mode=='after_attackers':self.emit('combat_damage');self.resolve();self.emit('end_combat')
   return
  self.mode_use(None,fee,target=target);self.prop('source','tapped',1);self.require(target,'in_play',1);self.resolve()
  self.bounce('source',self.actor)
  if target!='source':self.bounce('target',owner)
  if mode=='foreign_owner':self.move('steal','graveyard')
 def sacrifice_cost(self):
  cid,mode=self.cid,self.mode
  self.add('target','Mountain' if mode=='land' else 'Hill Giant',self.foe,'battlefield',state=int(mode=='land'))
  cost='source'
  if mode=='other_cost':self.add('cost','Spellbook',self.actor,'battlefield');cost='cost'
  fee=(2,0,0,0,0,0) if cid==BARRIN else (3,0,1,0,0,0)
  if mode=='short_fee':self.denied();return
  self.mana(self.actor,fee,write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  # Barrin chooses sacrifice first; the generic sacrifice helper targets first.
  if cid==BARRIN and self.actor==0:self.emit('choose_target',cost,player=self.actor)
  self.emit('choose_target','target',player=self.actor)
  if cid==ORB and self.actor==0:self.emit('choose_target',cost,player=self.actor)
  self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor)
  self.move(cost,'graveyard');self.pending_cost(cost,'graveyard');self.require('target','in_play',1);self.resolve();self.bounce('target',self.foe)
 def shore(self):
  mode=self.mode
  self.add('first','Island',self.foe if mode in ('foe_islands','foreign_island') else self.actor,'battlefield',state=1)
  if mode!='one_island':self.add('second','Snow-Covered Island' if mode=='foreign_island' else 'Island',self.foe if mode=='foe_islands' else self.actor,'battlefield',state=1)
  self.add('target','Hill Giant',self.foe,'battlefield');target,owner='target',self.foe
  first='first';first_owner=self.actor
  if mode=='foreign_island':first,first_owner,_=self.borrowed('first')
  if mode=='foreign_target':target,owner,_=self.borrowed('target')
  fee=(0,0,2,0,0,0)
  if mode in ('one_island','foe_islands'):self.denied(fee);return
  self.mana(self.actor,fee,write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1)
  for ref in (first,'second',target):self.emit('choose_target',ref,player=self.actor)
  self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor)
  self.bounce('first',first_owner);self.bounce('second',self.actor)
  if mode=='foreign_island':self.move('steal','graveyard')
  self.emit('assert_zone_multiplicity',player=self.actor,zone='hand',index=self.rows['Island']['csvid'],value=0 if mode=='foreign_island' else 2)
  if mode=='foreign_island':
   self.emit('assert_zone_multiplicity',player=self.foe,zone='hand',index=self.rows['Island']['csvid'],value=1)
   self.emit('assert_zone_multiplicity',player=self.actor,zone='hand',index=self.rows['Snow-Covered Island']['csvid'],value=1)
  self.require(target,'in_play',1);self.resolve();self.bounce('target',owner)
  if mode=='foreign_target':self.move('steal','graveyard')
 def aura(self):
  mode=self.mode;seat=self.foe if mode=='foreign_host' else self.actor
  self.add('host','Hill Giant',seat,'battlefield',state=int(self.cid==SHACKLES))
  self.add('probe','Unsummon',self.foe,'hand')
  self.cast('source',target='host')
  if self.cid==WARD:self.emit('choose_color',player=self.actor,value=5 if mode=='white' else 2)
  self.resolve();self.move('source','battlefield');self.require('source','in_play',1)
  if self.cid==WARD:
   self.emit('can_target_creature','probe',other='host',value=int(mode=='white'))
   if mode=='white':self.require('source','in_play',1)
  else:
   self.next_main(self.foe);self.next_main(self.actor);self.prop('host','tapped',1)
   if mode=='held_tapped':return
  if mode=='short_fee':self.denied();return
  self.mode_use(None,(0,0,0,0,0,1));self.require('source','in_play',1);self.resolve();self.bounce('source',self.actor)
  if self.cid==WARD:self.emit('can_target_creature','probe',other='host',value=1)
  if self.cid==SHACKLES:
   self.next_main(self.foe);self.next_main(self.actor);self.prop('host','tapped',0)
 def sliver(self):
  mode=self.mode
  if mode!='self':self.add('ally','Sliver Construct' if mode!='non_sliver' else 'Hill Giant',self.foe if mode in ('enemy_sliver','non_sliver') else self.actor,'battlefield')
  if mode=='removed':
   self.add('bounce','Unsummon',self.actor,'hand');self.cast_spell('bounce',target='source');self.bounce('source',self.actor)
   self.emit('can_activate_linked_legacy','source',player=self.actor,index=1,value=0);return
  user=self.foe if mode in ('enemy_sliver','non_sliver') else self.actor;target='source' if mode=='self' else 'ally'
  self.emit('can_activate_linked_legacy','source',player=user,index=1,value=int(mode!='non_sliver'))
  if mode=='non_sliver':return
  self.emit('choose_target',target,player=user);self.emit('activate_linked_legacy','source',player=user,index=1,value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.life[user]-=2;self.emit('assert_life',player=user,value=self.life[user])
  self.require(target,'in_play',1);self.resolve();self.bounce(target,user)
 def grant_spell(self):
  mode=self.mode
  self.add('host','Grizzly Bears',self.actor,'hand' if mode=='sick' else 'battlefield')
  if mode=='sick':self.cast_permanent('host')
  targetname='Pacifism' if mode=='enchantment' else 'Spellbook'
  self.add('target',targetname,self.foe,'battlefield') if targetname!='Pacifism' else None
  if targetname=='Pacifism':
   self.add('host_foe','Hill Giant',self.foe,'battlefield');self.add('target','Pacifism',self.foe,'hand');self.next_main(self.foe);self.cast_permanent('target',target='host_foe');self.next_main(self.actor)
  target,owner='target',self.foe
  if mode=='foreign_owner':target,owner,_=self.borrowed('target')
  self.cast_spell('source',target='host')
  self.emit('can_activate_granted_legacy','host',index=self.cid,value=int(mode!='sick'))
  if mode=='sick':return
  if mode=='expiry':
   self.emit('cleanup');self.resolve();self.emit('can_activate_granted_legacy','host',index=self.cid,value=0);return
  self.emit('choose_target',target,player=self.actor);self.emit('activate_granted_legacy','host',index=self.cid,value=1)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop('host','tapped',1);self.require(target,'in_play',1)
  self.resolve();self.bounce('target',owner)
  if mode=='foreign_owner':self.move('steal','graveyard')
 def alexi(self):
  mode=self.mode;self.age()
  self.add('discard1','Mountain',self.actor,'hand')
  if mode!='short_discard':self.add('discard2','Forest',self.actor,'hand')
  self.add('target','Hill Giant',self.foe,'battlefield')
  if mode=='two':self.add('second','Grizzly Bears',self.actor,'battlefield')
  count=2 if mode=='two' else 1;fee=(count,0,1,0,0,0)
  if mode in ('short_discard','short_fee'):self.denied(ZERO if mode=='short_fee' else fee);return
  self.mana(self.actor,fee,write=True);self.emit('refresh');self.emit('require_can_activate','source',value=1);self.emit('discard_policy',value=1)
  self.emit('choose_target','target',player=self.actor)
  if count==2:self.emit('choose_target','second',player=self.actor)
  self.emit('choose_cancel_target',player=self.actor);self.emit('activate','source',value=1);self.emit('discard_policy',value=0)
  self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.mana(self.actor);self.prop('source','tapped',1)
  for ref in ('discard1','discard2'):self.move(ref,'graveyard');self.pending_cost(ref,'graveyard')
  self.require('target','in_play',1);self.resolve();self.bounce('target',self.foe)
  if count==2:self.bounce('second',self.actor)
 def linessa(self):
  mode=self.mode
  if mode.startswith('grandeur'):
   self.add('duplicate',self.name,self.actor,'hand')
   if mode=='grandeur':
    for ref,name in [('land','Mountain'),('creature','Hill Giant'),('enchantment','Trade Routes'),('artifact','Spellbook')]:self.add(ref,name,self.foe,'battlefield',state=int(ref=='land'))
   self.mode_use("Grandeur's Hyperbounce",player_target=self.foe);self.move('duplicate','graveyard');self.pending_cost('duplicate','graveyard')
   if mode=='grandeur':
    for ref in ('land','creature','enchantment','artifact'):self.emit('choose_target',ref,player=self.foe)
   self.resolve()
   if mode=='grandeur':
    for ref in ('land','creature','enchantment','artifact'):self.bounce(ref,self.foe)
   return
  self.age();mv=0 if mode=='mv_zero' else 2
  self.add('target','Ornithopter' if mv==0 else 'Grizzly Bears',self.foe,'battlefield')
  fee=(mv,0,2,0,0,0)
  if mode=='short_fee':self.denied();return
  self.mode_use('Bounce a creature',fee,target='target' if self.actor==0 else None)
  self.require('target','in_play',1);self.resolve();self.bounce('target',self.foe)
 def gale(self):
  mode=self.mode
  self.add('target','Mountain' if mode=='land_only' else 'Spellbook' if mode=='artifact' else 'Hill Giant',self.foe,'battlefield',state=int(mode=='land_only'))
  cost='source'
  if mode in ('other_wizard','wizards_tapped'):
   self.add('wizard','Prodigal Sorcerer',self.actor,'battlefield',state=int(mode=='wizards_tapped'));cost='wizard'
  if mode=='wizards_tapped':self.tap_source()
  if mode=='land_only' or mode=='wizards_tapped':self.denied();return
  self.emit('require_can_activate','source',value=1);self.emit('choose_target',cost,player=self.actor);self.emit('choose_target','target',player=self.actor)
  self.emit('activate','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop(cost,'tapped',1)
  self.require('target','in_play',1);self.resolve();self.bounce('target',self.foe)
 def module(self):
  mode=self.mode;self.add('entrant','Grizzly Bears',self.foe if mode=='foe_entry' else self.actor,'hand')
  if mode=='foe_entry':self.next_main(self.foe)
  self.cast_permanent('entrant');self.stats('entrant');energy=int(mode!='foe_entry');self.emit('assert_energy',player=self.actor,value=energy);self.emit('assert_energy',player=self.foe,value=0)
  if mode=='foe_entry':return
  if mode=='short_fee':self.denied();return
  self.mode_use(None,(4,0,0,0,0,0),target='entrant');self.prop('source','tapped',1);self.require('entrant','in_play',1);self.resolve();self.bounce('entrant',self.actor)
  self.emit('assert_energy',player=self.actor,value=1)
  if mode=='bounce_recast':self.emit('bind_hand','entrant',player=self.actor,value=self.id('entrant'),index=-1);self.cast_permanent('entrant');self.emit('assert_energy',player=self.actor,value=2)
 def suncrusher(self):
  mode=self.mode;colors=0 if mode=='zero_colors' else 3 if mode=='three_colors' else 1
  pool=(9,0,0,0,0,0) if colors==0 else (0,3,3,3,0,0) if colors==3 else (0,0,0,9,0,0)
  self.mana(self.actor,pool,write=True);self.emit('refresh')
  if self.actor==0:
   for color,number in enumerate(pool):
    if color:
     for _ in range(number):self.emit('choose_mana',player=self.actor,color=color)
  self.emit('cast','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop('source','in_hand',0);self.mana(self.actor)
  self.resolve();self.move('source','battlefield');self.require('source','in_play',1)
  for prop,value in [('plus1_counters',colors),('power',3+colors),('toughness',3+colors)]:self.prop('source',prop,value)
  if mode in ('zero_colors','counter_exhausted') and colors==0:self.denied((4,0,0,0,0,0));return
  if mode in ('one_color','three_colors'):return
  if mode=='destroy':self.age();self.add('target','Hill Giant',self.foe,'battlefield');fee=(4,0,0,0,0,0);label='Destroy a creature';target='target'
  else:fee=(2,0,0,0,0,0);label='Bounce Suncrusher';target=None
  self.mode_use(label,fee,target=target);self.prop('source','plus1_counters',colors-1)
  if mode=='destroy':self.prop('source','tapped',1);self.require('target','in_play',1)
  self.resolve()
  if mode=='destroy':self.move('target','graveyard')
  else:self.bounce('source',self.actor)
  if mode=='counter_exhausted':
   self.emit('bind_hand','source',player=self.actor,value=CRUSHER,index=-1)
   self.cast_permanent();self.prop('source','plus1_counters',0);self.denied((4,0,0,0,0,0))
 def horn(self):
  mode=self.mode
  if mode.startswith('cascade_'):
   payload=[('scan_land','Forest')]
   if mode=='cascade_threshold':payload.append(('equal_mv','Shivan Dragon'))
   payload += [('child','Hill Giant'),('suffix','Plains')]
   self.select_library(payload)
  self.mana(self.actor,(4,0,1,0,1,0),write=True);self.emit('refresh')
  accepted=mode in ('cascade_accept','cascade_threshold')
  if mode.startswith('cascade_'):self.emit('choose_dialog',player=self.actor,value=0 if accepted else 1)
  self.emit('cast','source',value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1);self.prop('source','in_hand',0);self.mana(self.actor)
  if mode.startswith('cascade_'):
   if accepted:self.move('child','battlefield');self.emit('bind_permanent','free_child',player=self.actor,value=self.id('child'),index=-1);self.require('free_child','in_play',1);self.prop('free_child','power',3);self.prop('free_child','toughness',3)
   refs=self.zones[self.actor]['library'];suffix=refs.pop(refs.index('suffix'));refs.insert(0,suffix);self.unordered_bottom=True
  self.emit('announce_spell','source');self.resolve();self.move('source','battlefield')
  self.stats('source')
  if mode=='short_fee':self.denied();return
  if mode=='return':self.mode_use(None,(1,0,1,0,1,0));self.require('source','in_play',1);self.resolve();self.bounce('source',self.actor)
 def charm(self):
  mode=self.mode
  if mode in ('return','short_fee'):
   if mode=='short_fee':self.denied((0,0,0,1,0,0));return
   self.mode_use(None,(0,0,0,2,0,0));self.resolve();self.bounce('source',self.actor);return
  caster=self.actor if mode=='own_black' else self.foe
  name='Grizzly Bears' if mode=='nonblack' else 'Scathe Zombies'
  self.add('driver',name,caster,'hand')
  if caster==self.foe:self.next_main(self.foe)
  self.cast('driver');positive=mode=='black_paid'
  if mode in ('black_paid','black_declined'):
   self.mana(self.actor,(0,0,0,2,0,0) if positive else ZERO,write=True);self.emit('refresh')
   if not positive and self.actor==0:self.emit('choose_cancel_mana',player=self.actor)
  self.emit('announce_spell','driver');self.resolve();self.move('driver','battlefield');self.mana(self.actor)
  if positive:self.move('own_top','hand')
 def pheld(self):
  mode=self.mode
  if mode in ('bounce_draw','bounce_declined'):
   # Here the activating controller is human and the opponent is AI by default;
   # present_ai_dialogs requests the real optional draw menu for that opponent.
   self.emit('present_ai_dialogs',value=1)
   self.mode_use('Gains Bounce.',(0,0,1,0,0,0))
   self.emit('choose_dialog',player=self.foe,value=0 if mode=='bounce_draw' else 1)
   self.resolve();self.bounce('source',self.actor)
   if mode=='bounce_draw':self.move('foe_top','hand')
   self.emit('present_ai_dialogs',value=0);return
  self.age();self.add('blocker','Grizzly Bears',self.foe,'battlefield')
  flying=mode in ('flying','expiry');fee=(0,0,0,0,0,1) if flying else (0,0,0,1,0,0)
  self.mode_use('Gains Flying.' if flying else 'Gains Trample.',fee);self.resolve()
  if flying:self.life[self.foe]+=2
  else:
   self.cards['hippo']=('Hippo',self.foe,'battlefield');self.zones[self.foe]['battlefield'].append('hippo')
   for prop,v in [('token',1),('power',1),('toughness',1),('color',8)]:self.emit('assert_matching_permanents',player=self.foe,index=self.rows['Hippo']['csvid'],prop=prop,value=v)
  if mode=='expiry':self.emit('cleanup');self.resolve();self.emit('turn',player=self.actor)
  self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  allowed=not flying or mode=='expiry';self.emit('block','blocker',other='source',value=int(allowed));self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
  if allowed:self.move('blocker','graveyard');self.prop('source','damage',2)
  self.life[self.foe]-=0 if mode=='expiry' else 4 if flying else 2
 def time_combat(self):
  self.age();mode=self.mode
  if mode=='block':self.add('attacker','Phyrexian Walker',self.foe,'battlefield');self.next_main(self.foe)
  self.emit('begin_attackers')
  self.emit('attack','attacker' if mode=='block' else 'source',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  if mode=='block':
   self.emit('block','source',other='attacker',value=1)
  self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.require('source','in_play',1);self.emit('end_combat_step');self.resolve()
  self.move('source','graveyard');self.life[self.actor]-=5
 def receipts(self):
  start=len(self.steps);super().receipts()
  if getattr(self,'unordered_bottom',False):
   self.steps[start:]=[v for v in self.steps[start:] if not(v[0]=='assert_zone_card' and v[4]==self.actor and v[6]==ZONE['library'] and v[7]>=1)]

_pilot_shaped_steps=shaped_steps
def shaped_steps(raw):
 for row,step in zip(raw,_pilot_shaped_steps(raw)):
  op,ref,other,prop,p,v,z,i,c=row
  if op in ('can_activate_granted_legacy','activate_granted_legacy'):step=dict(op=op,ref=ref,index=i,value=v)
  elif op in ('can_activate_linked_legacy','activate_linked_legacy'):step=dict(op=op,ref=ref,player=p,index=i,value=v)
  elif op=='choose_mana':step=dict(op=op,player=p,color=c)
  elif op in ('assert_energy',):step=dict(op=op,player=p,value=v)
  elif op=='probe_activation_target':step=dict(op=op,ref=ref,other=other,index=i,value=v)
  elif op in ('cast_response','activate_response'):step=dict(op=op,ref=ref,value=v)
  elif op in ('choose_cancel_target','choose_cancel_mana'):step=dict(op=op,player=p)
  yield step
