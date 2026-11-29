"""Paid temporary-control controls; full matrices wait for actual calibration."""
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations
from recipes import cost_from_oracle

FAMILY='temporary_control_spell_riders';PREFIX='TemporaryControlSpellRidersRecipe';SEED=9025
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
ACT,DISH,SLAVE,WORD,KARI,HAMMER,WILL=11557,613,10347,8732,16738,17991,14455
CONTROLS={ACT:'phyrexian_mixed_0',DISH:'attacking_0',SLAVE:'blue_hybrid_0',WORD:'split_second_0',KARI:'free_two_0',HAMMER:'die_0',WILL:'forced_flying_block_0'}
MODES={c:{0:(v[:-2],),1:('die',) if c==HAMMER else ()} for c,v in CONTROLS.items()}
GAPS={c:[
 'Diagnostic positive control only; whole pinned Oracle is independent of native callback outcomes. Broader target/payment/response/cleanup/replay matrix waits root calibration.',
 'Actual paid legal-main Sorcery or real Instant combat window, with both default fixture mana pools cleared. No synthetic legacy/counter/history/target event, arbitrary AI preference, raw generic can_target or unused-input Known.',
 'Physical owner remains separate from current controller. Unique-CSVID rebind after each actual transfer/return; graveyard and hand always belong to owner. Real cleanup observes temporary control expiration; printed untap/Haste are not assumed from transfer alone.',
 'Human optional/free/early-Done choice counts and unoffered native AI strategies remain explicit holds. Current control scripts only source-backed real choices; actual strict capture qualifies their order.'
 ] for c in MODES}
GAPS[ACT]+=['Human choose_number1 pays2life for one red symbol, plus actual3 generic/red1. Both generic3 and life2 remain exact; no gratuitous full-mana menu or cost normalization. Other legal Phyrexian vectors await calibration.']
GAPS[DISH]+=['Actual opposing mature attacker in before-blockers window. Untap and remove from combat then EOT control return; Disharmony has no printed Haste. No fabricated attacker flag or generic offturn admission probe.']
GAPS[SLAVE]+=['Actual3C/U1/B1 is one legal3(U/R)B vector. Native arb-hybrid helper only displays a menu when multiple payment vectors are payable; this exact blue-only pool queues no menu. Cleanup wrapper reaches real next end-step sacrifice, accounted separately from return.']
GAPS[WORD]+=['Real pending split-second spell prohibits an actual paid Dark Ritual response. Correct Oracle control remains unchanged before resolution, even though active callback currently transfers during cast; no prospective Known is certified. Later real untap/Haste/cleanup remain independent expectations. Mana-ability exception/nonmana-activation probes wait full matrix.']
GAPS[KARI]+=['Actual human resolution-time hand selector chooses MV2 Grizzly Bears for free; exact source fee1RR and zero remaining pool prove no mana-cost payment. No AI optional acceptance mandated. Current creature-or-Vehicle predicate has five arguments.']
GAPS[HAMMER]+=['Native roll_d6t consumes one seeded network_rand sample. Direct raw_do_dialog notices automatically return in headless mode (dialog.c), so no ACK decision is queued. Both-seat controls independently compute xorshift result, then observe real P/T, Haste combat and cleanup; no die setter or selected outcome.']
GAPS[WILL]+=['Actual recipient player0 then exactly3 distinct nonattacking creatures; no guessed Done. One Flying attacker means only the transferred Suntail Hawk can block; native MUST_BLOCK event chooser selects that actual attacker. Real damage/death and subsequent return are accounted; smaller up-to selections and arbitrary recipient AI policy remain held.']

def die_result(seed=SEED):
 x=seed;x^=(x<<13)&0xffffffff;x^=x>>17;x^=(x<<5)&0xffffffff
 return (x&0x7fffffff)%6+1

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
  self.add('first','Suntail Hawk' if c==WILL else 'Hill Giant' if c in (DISH,KARI) else 'Grizzly Bears',q,'battlefield');self.tapped['first']=int(c!=DISH)
  if c==WILL:
   self.add('second','Grizzly Bears',q,'battlefield');self.add('third','Hill Giant',q,'battlefield');self.tapped.update(second=1,third=1);self.add('attacker','Air Elemental',q,'battlefield')
  if c==KARI:self.add('free','Grizzly Bears',p,'hand')
  if c==WORD:self.add('probe','Dark Ritual',q,'hand')
  for seat,names in ((p,['Plains','Island','Forest','Mountain']),(q,['Mountain','Forest','Island','Plains'])):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  if r=='source' and self.csvid==ACT:return [3,0,0,0,1,0]
  if r=='source' and self.csvid==SLAVE:return [3,1,1,0,0,0]
  return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def bind(self,r,p):
  self.objects[r]['player']=p;self.emit('bind_permanent',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
 def control(self,refs):
  for r in refs:self.bind(r,self.owner);self.tapped[r]=0
 def opening(self):
  self.current=self.foe if self.csvid in (DISH,WILL) else self.owner
  self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
  if self.csvid in (DISH,WILL):
   r='first' if self.csvid==DISH else 'attacker';self.emit('begin_attackers');self.emit('attack',ref=r,value=1);self.tapped[r]=1;self.emit('finish_attackers');self.resolve_plain();self.observe(r,'attacking',1)
 def pending(self):
  p,c=self.owner,self.csvid;self.fund(p,self.cost('source'))
  if c==ACT:self.emit('choose_number',player=p,value=1)
  if c==WILL:self.emit('choose_player',player=p,value=p)
  for r in ('first','second','third') if c==WILL else ('first',):self.emit('choose_target',ref=r,player=p)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO)
  if c==ACT:self.life[p]-=2
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c==WORD:
   # Ordinary physical receipts expose early transfer without binding to an
   # expected controller slot before the actual resolution.
   for seat in (0,1):self.emit('assert_zone_multiplicity',player=seat,zone=1,index=self.rows[self.objects['first']['name']]['csvid'],value=int(seat==self.foe))
   self.emit('announce_spell',ref='source');pool=[0,1,0,0,0,0];self.fund(self.foe,pool);self.emit('cast_response',ref='probe',value=0);self.emit('require_card',ref='probe',prop='in_hand',value=1);self.mana('assert_mana',self.foe,pool);self.fund(self.foe,ZERO);self.emit('assert_stack',value=1)
 def settled(self):
  c,p=self.csvid,self.owner
  if c==KARI:self.emit('choose_zone_card',player=p,value=self.rows['Grizzly Bears']['csvid'])
  self.resolve_plain();self.move('source','graveyard');self.control(('first','second','third') if c==WILL else ('first',))
  if c==HAMMER:self.buffs['first']=(die_result(),0)
  if c==KARI:self.enter('free',p);self.observe('free','sick',1)
  if c==DISH:self.observe('first','attacking',0)
  self.done()
 def ordinary_combat(self):
  r='first';self.emit('begin_attackers');self.emit('attack',ref=r,value=1);self.tapped[r]=1;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.life[self.foe]-=self.stats(r)[0];self.done()
 def required_block(self):
  self.emit('begin_blockers');self.emit('choose_target',ref='attacker',player=self.owner);self.emit('advance_combat');self.emit('assert_unused_choices',value=0);self.observe('attacker','blocked',1);self.observe('first','blocking_count',1)
  self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.move('first','graveyard');self.damage['attacker']=1;self.done()
 def ending(self):
  self.emit('cleanup');self.resolve_plain();self.buffs.clear();self.damage.clear()
  if self.csvid==SLAVE:self.move('first','graveyard')
  else:
   for r in ('first','second','third') if self.csvid==WILL else ('first',):
    if self.alive(r):self.bind(r,self.foe)
  self.done()
 def run(self):
  self.opening();self.done();self.pending();self.settled()
  if self.csvid==WILL:self.required_block()
  elif self.csvid!=DISH:self.ordinary_combat()
  self.ending()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='paid_temporary_control_owner_previous_controller_riders')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole temporary control spell required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for p in (0,1) for m in MODES[s['csvid']][p]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit temporary-control declaration required')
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

# Captured controls retain their exact constructor, operations and FULL notes.
from copy import deepcopy
_EarlyBoard=Board
EARLY={c:{p:tuple(v) for p,v in seats.items()} for c,seats in MODES.items()}
EXTRA={
 ACT:{0:('mana_only','all_life','own_denied','noncreature_denied','hexproof','protected_red','short_generic','target_bounced','countered','owner_bounce','offturn','replay'),1:('mixed','mana_only','all_life','short_generic','target_bounced','countered','owner_bounce','replay')},
 DISH:{0:('own_attacker','main_denied','late_denied','empty_combat','target_bounced','countered','owner_bounce','replay'),1:('attacking','own_attacker','main_denied','late_denied','empty_combat','target_bounced','countered','owner_bounce','replay')},
 SLAVE:{p:('red_hybrid','own_target','hexproof','protected_red','short_generic','short_black','target_bounced','countered','owner_bounce','replay')+(() if p==0 else ('blue_hybrid',)) for p in (0,1)},
 WORD:{p:('resolved','own_target','noncreature','mana_allowed','offturn','owner_bounce','replay')+(('activation_block',) if p==0 else ()) for p in (0,1)},
 KARI:{0:('decline','free_zero','no_eligible','empty_hand','vehicle','own_target','noncreature_denied','hexproof','protected_red','short_generic','short_red','target_bounced','countered','owner_bounce','replay'),1:('empty_hand','own_target','hexproof','protected_red','short_generic','short_red','target_bounced','countered','owner_bounce','replay')},
 HAMMER:{p:('own_target','hexproof','protected_red','short_generic','short_red','target_bounced','countered','owner_bounce','replay') for p in (0,1)},
 WILL:{p:('recipient_enemy','own_creatures','zero_creatures','target_bounced','countered','short_generic','short_blue','replay')+(() if p==0 else ('forced_flying_block',)) for p in (0,1)}}
for c in MODES:
 for p in (0,1):MODES[c][p]+=EXTRA[c][p]
MATRIX_GAPS={c:[
 'Whole modern Oracle and actual printed fee/effects remain independent of source outcomes. Captured early8 BODY/FULL notes are historical; this row is a distinct full-pilot contract with real paid actions.',
 'Physical owner and current controller are separate, with real transfer/owner-zone rebind and actual cleanup. Snapshot replay uses the identical legal paid action tail from an actual capture/restore, including native RNG state.',
 'Only source-backed offered choices are queued. Optional AI free-spell willingness and heterogeneous recipient/subset preferences remain held; actual admission/strict protocol evidence is required before any Known.',
 'No generic offturn Sorcery negative, fake damage/legacy/counter/history, arbitrary die result or generic preliminary targeting probe. Direct raw die notice auto-returns headless and has no ACK choice.'
 ] for c in MODES}
MATRIX_GAPS[WORD]+=['Resolved/control-duration and mana-ability-exception scenes independently exercise still-unexecuted portions of the initial fatal control. They omit that distinct pending-state observer, without changing its existing expectation or review. Only the activation-block probe asks the separate printed nonmana-activation prohibition; a fatal denial guard limits any observed illegal-admission claim. Countering via ordinary response and ordinary target-removal response are prohibited by split second and are not fabricated.']
MATRIX_GAPS[KARI]+=['Human explicit free-MV0/MV2, optional decline, MV3-only and empty hand use the actual native hand selector or its absent legal-offer path. Actor1 positive scenes have no eligible hand spell, avoiding optional AI strategy. A real paid native Crew1 action using the actual free Bear animates the transferred Sky Skiff before Haste combat; no seeded animation.']
MATRIX_GAPS[WILL]+=['Exactly3 nonattacking targets avoid an unmeasured early Done. Zero-creature board leaves only the real attacking Air Elemental, which is ineligible, so up-to-zero requires no target intent. A sole eligible Flying blocker forces a real unique mandatory block; wrong-recipient shroud with another legal player and arbitrary up-to-subset choices stay held.']

class PilotBoard(_EarlyBoard):
 def __init__(self,*a,**kw):
  self.animated=set();super().__init__(*a,**kw)
 def replace(self,r,name,seat=None):
  o=self.objects[r];o['name']=name
  if seat is not None:o['player']=seat;self.owners[r]=seat
  self.setup=[(ref,o['player'] if ref==r else p,z,self.rows[name]['csvid'] if ref==r else i,f) for ref,p,z,i,f in self.setup]
 def remove(self,r):
  self.setup=[s for s in self.setup if s[0]!=r];self.objects.pop(r,None);self.tapped.pop(r,None);self.owners.pop(r,None)
 def build(self):
  super().build();c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==KARI:
   if m=='free_zero':self.replace('free','Spellbook')
   elif m=='no_eligible':self.replace('free','Centaur Courser')
   elif m not in ('decline','vehicle'):self.remove('free')
   if m=='vehicle':self.replace('first','Sky Skiff')
  if m in ('own_target','own_attacker','own_creatures','own_denied'):
   for r in ('first','second','third') if c==WILL else ('first',):self.replace(r,self.objects[r]['name'],p)
  if m=='recipient_enemy':
   for r in ('first','second','third','attacker'):self.replace(r,self.objects[r]['name'],p)
  if m=='noncreature' or m=='noncreature_denied':self.replace('first','Spellbook')
  if m=='hexproof':self.replace('first','Gladecover Scout')
  if m=='protected_red':self.replace('first','Voice of Law')
  if c==WILL and m=='zero_creatures':
   for r in ('first','second','third'):self.remove(r)
  if m in ('target_bounced','owner_bounce'):self.add('answer','Boomerang',p,'hand')
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if c==WORD:
   self.remove('probe')
   if m=='mana_allowed':self.add('probe','Sol Ring',q,'battlefield')
   if m=='activation_block':self.add('probe','Jayemdae Tome',q,'battlefield')
  self.targets=[] if c==WILL and m=='zero_creatures' else ['first','second','third'] if c==WILL else ['first']
  self.recipient=q if m=='recipient_enemy' else p
 def creature(self,r):return r in self.animated or super().creature(r)
 def cost(self,r):
  if r=='source' and self.csvid==ACT:return [3,0,0,0,2,0] if self.mode=='mana_only' else [3,0,0,0,0,0] if self.mode=='all_life' else [3,0,0,0,1,0]
  if r=='source' and self.csvid==SLAVE and self.mode=='red_hybrid':return [3,1,0,0,1,0]
  if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}':return list(ZERO)
  return super().cost(r)
 def opening(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  self.current=p if m in ('main_denied','own_attacker','recipient_enemy') else q if c in (DISH,WILL) or m=='offturn' else p
  self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
  if c in (DISH,WILL) and m!='main_denied':
   r='first' if c==DISH else 'attacker';self.emit('begin_attackers')
   if m!='empty_combat':self.emit('attack',ref=r,value=1);self.tapped[r]=1
   self.emit('finish_attackers');self.resolve_plain()
   if m!='empty_combat':self.observe(r,'attacking',1)
   if m=='late_denied':self.emit('begin_blockers')
 def denied(self):
  return self.mode.startswith('short_') or self.mode in ('main_denied','late_denied','empty_combat','noncreature_denied','own_denied','hexproof','protected_red')
 def pending(self):
  p,c,m=self.owner,self.csvid,self.mode;pool=self.cost('source')
  if m=='short_generic':pool[0]=0 # all other usable colors are exactly printed; no ready lands
  if m=='short_red':pool[4]=0
  if m=='short_black':pool[1]=0
  if m=='short_blue':pool[2]=0
  self.fund(p,pool)
  if self.denied():
   self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done();return False
  if c==ACT:self.emit('choose_number',player=p,value=0 if m=='mana_only' else 2 if m=='all_life' else 1)
  if c==WILL:self.emit('choose_player',player=p,value=self.recipient)
  for r in self.targets:self.emit('choose_target',ref=r,player=p)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=list(ZERO)
  if c==ACT:self.life[p]-=0 if m=='mana_only' else 4 if m=='all_life' else 2
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c==WORD and m in ('mana_allowed','activation_block'):
   self.emit('announce_spell',ref='source')
   if m=='activation_block':
    pool=[4,0,0,0,0,0];self.fund(self.foe,pool);self.emit('activate_response',ref='probe',value=0);self.emit('require_card',ref='probe',prop='tapped',value=0);self.mana('assert_mana',self.foe,pool);self.fund(self.foe,ZERO)
   else:
    self.emit('activate_response',ref='probe',value=1);self.observe('probe','tapped',1);self.tapped['probe']=1;self.mana('assert_mana',self.foe,[2,0,0,0,0,0]);self.fund(self.foe,ZERO)
   self.emit('assert_stack',value=1)
  return True
 def interrupted(self):
  p,m=self.owner,self.mode
  if m=='countered':
   q=self.foe;self.fund(q,self.cost('counter'));self.emit('cast_response',ref='counter',value=1);self.wallet[q]=list(ZERO);self.emit('require_card',ref='counter',prop='in_hand',value=0);self.mana('assert_mana',q);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('counter','graveyard');self.move('source','graveyard');self.done();return True
  if m=='target_bounced':
   self.fund(p,self.cost('answer'));self.emit('choose_target',ref='first',player=p);self.emit('cast_response',ref='answer',value=1);self.wallet[p]=list(ZERO);self.emit('require_card',ref='answer',prop='in_hand',value=0);self.mana('assert_mana',p);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('first','hand');self.move('source','graveyard');self.emit('bind_hand',ref='first',player=self.owners['first'],value=self.rows[self.objects['first']['name']]['csvid']);self.emit('require_card',ref='first',prop='in_hand',value=1)
   if self.csvid==WILL:
    for r in ('second','third'):self.bind(r,self.recipient);self.tapped[r]=0
    self.emit('begin_blockers');self.emit('advance_combat');self.observe('attacker','blocked',0);self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.life[1-self.current]-=4;self.done();self.ending()
   else:self.done()
   return True
  return False
 def settled(self):
  c,p,m=self.csvid,self.owner,self.mode
  if c==KARI and m in ('decline','free_zero','vehicle'):self.emit('choose_optional_zone' if m=='decline' else 'choose_zone_card',player=p,value=self.rows[self.objects['free']['name']]['csvid'])
  self.resolve_plain();self.move('source','graveyard')
  for r in self.targets:self.bind(r,self.recipient);self.tapped[r]=0
  if c==HAMMER:self.buffs['first']=(die_result(),0)
  if c==KARI and m in ('free_zero','vehicle'):
   self.enter('free',p)
   if self.creature('free'):self.observe('free','sick',1)
  if c==DISH:self.observe('first','attacking',0)
  self.done()
 def vehicle(self):
  self.emit('choose_target',ref='free',player=self.owner);self.emit('activate',ref='first',value=1);self.observe('free','tapped',1);self.tapped['free']=1;self.emit('assert_stack',value=1);self.resolve_plain();self.animated.add('first');self.done()
 def required_block(self):
  if self.mode=='zero_creatures':
   self.emit('begin_blockers');self.emit('advance_combat');self.observe('attacker','blocked',0);self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.life[1-self.current]-=4;self.done();return
  self.emit('begin_blockers');self.emit('choose_target',ref='attacker',player=self.recipient);self.emit('advance_combat');self.emit('assert_unused_choices',value=0);self.observe('attacker','blocked',1);self.observe('first','blocking_count',1);self.emit('combat_damage');self.resolve_plain();self.emit('end_combat');self.move('first','graveyard');self.damage['attacker']=1;self.done()
 def ending(self):
  self.emit('cleanup');self.resolve_plain();self.buffs.clear();self.damage.clear();self.animated.clear()
  if self.csvid==SLAVE:
   if self.alive('first'):self.move('first','graveyard')
  else:
   for r in self.targets:
    if self.alive(r):self.bind(r,self.owners[r])
  self.done()
 def owner_bounce(self):
  self.fund(self.owner,self.cost('answer'));self.emit('choose_target',ref='first',player=self.owner);self.emit('cast',ref='answer',value=1);self.wallet[self.owner]=list(ZERO);self.emit('require_card',ref='answer',prop='in_hand',value=0);self.mana('assert_mana',self.owner);self.resolve_plain();self.move('answer','graveyard');self.move('first','hand');self.buffs.pop('first',None);self.emit('bind_hand',ref='first',player=self.owners['first'],value=self.rows[self.objects['first']['name']]['csvid']);self.emit('require_card',ref='first',prop='in_hand',value=1);self.done();self.ending()
 def scene(self):
  if not self.pending():return
  if self.interrupted():return
  self.settled()
  if self.mode=='owner_bounce':self.owner_bounce();return
  if self.csvid==WILL:self.required_block()
  elif self.csvid==KARI and self.mode=='vehicle':self.vehicle();self.ordinary_combat()
  elif self.csvid!=DISH and self.mode not in ('noncreature','offturn'):self.ordinary_combat()
  self.ending()
 def run(self):
  self.opening();self.done()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()

def Board(c,name,mode,owner,*args,**kwargs):return (_EarlyBoard if mode in EARLY[c][owner] else PilotBoard)(c,name,mode,owner,*args,**kwargs)

_control_expand=expand
_base_operations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op='activate_response',ref=s[1],value=s[5])
  else:yield from _base_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 out=_control_expand(name,c,d,s,selected,rows,oracle)
 for case in out:
  mode,p=case['_recipe']['variant'].rsplit('_',1)
  if mode not in EARLY[c][int(p)]:case['_recipe']['untested_components']=MATRIX_GAPS[c]
 return out

# Five actually captured input paths only. Keep all FULL annotations immutable;
# superseding source/offer evidence is in the private revision proof.
_before_input_pending=PilotBoard.pending
def _corrected_pending(self):
 start=len(self.steps);result=_before_input_pending(self)
 if self.csvid==WILL and self.mode=='zero_creatures':
  cast=next(i for i in range(start,len(self.steps)) if self.steps[i][0]=='cast')
  self.steps.insert(cast,('choose_cancel_target','','','',self.owner,0,0,0,0))
 return result
PilotBoard.pending=_corrected_pending
_before_input_settled=PilotBoard.settled
def _corrected_settled(self):
 if self.csvid==KARI and self.mode in ('no_eligible','owner_bounce'):
  ref='free' if self.mode=='no_eligible' else 'answer'
  self.emit('choose_optional_zone',player=self.owner,value=self.rows[self.objects[ref]['name']]['csvid'])
 return _before_input_settled(self)
PilotBoard.settled=_corrected_settled

