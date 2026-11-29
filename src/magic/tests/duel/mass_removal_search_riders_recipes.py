"""Four real paid bulk-removal/search controls; whole Oracle is independent."""
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations

FAMILY='mass_removal_search_riders';PREFIX='MassRemovalSearchRidersRecipe';SEED=9031
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
ASHES,WAVE,FINALE,SETTLE=13619,14499,11629,17520
CONTROLS={ASHES:'basic_replacement_1',WAVE:'all_categories_1',FINALE:'three_creatures_0',SETTLE:'attacking_only_1'}
GAPS={c:[
 'One actual paid whole-rule control first; broader matrix waits root calibration. Complete pinned Oracle remains independent of implementation. Both default wallets are cleared and exact printed fees/owner zones/entry state/search shuffle are observed.',
 'Only actual Human0 search intent is scripted: affected controller0 for replacement lands, caster0 for opponent creature search. Autonomous AI optional search/card/number preferences remain held; no strategy or protocol Known.',
 'Source-specific native dialog and zone selectors are queued only on substantive real search paths. No fake history, destruction, exile, land replacement, counter or callback setters. Real missing-offer/unused-input outcomes require fixture review, never a Known.',
 'Post-shuffle order is unasserted; exact remaining library multiset and printed one-shuffle effect are retained. Counter/source/target-loss and alternate counts remain matrix obligations after calibration.',
 'Source-visible Wave boolean marker indexing, TUTOR_PLAY versus tapped entry, extra X flag and Life Finale omitted target validation/repeated tutor shuffle are prospective only. Preserve Oracle; no source-only failure signature or funding padding.'
 ] for c in CONTROLS}
GAPS[ASHES]+=['Caster1 on actual own main pays3R with no usable own battlefield mana. Human0 nonbasic Mishra Factory is destroyed; basic Island and creature survive. Human0 Search then actual Forest selection; untapped controller0 entry and one shuffle. Nonbasic-with-basic-types/indestructible destroyed-count remain later obligations.']
GAPS[WAVE]+=['Caster1 pays fixed5GG. Human0 has nonbasic Mishra Factory, indestructible Darksteel Relic, Glorious Anthem, basic Island and ordinary Bear: first three sacrificed once, basic/Bear survive; actual Human0 tutor menu/Forest selection, tapped entry and one final shuffle. Natural add order is not engineered around a native slot-index defect.']
GAPS[FINALE]+=['Human0 paid4BB casts on own main; both sides creatures destroyed, noncreature survives. Caster0 actually selects three distinct creatures from opponent1 library to owner1 graveyard; correct one final shuffle. Native basic_spell offers no target-player picker, so no unoffered player intent. Opponent1 is the only Oracle opponent in this duel; printed target legality remains intact and is a later admission obligation.']
GAPS[SETTLE]+=['Real Human0 begin_attackers/attack/finish_attackers prefix, one Bear attacking/tapped and own Cancrix not attacking. Defender1 real offturn2WW Instant targets player0; only attacker exiled to its owner, target0 selects actual Forest entering tapped and shuffles once. No synthetic attacking state or attack-history injection.']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())

def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),control_model='paid_bulk_removal_and_typed_search')

def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal removal/search record required')
 return parameters(o,c)

def variants(s):return [CONTROLS[s['csvid']]]

def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit removal/search control declaration required')
 return dict(s,family=FAMILY)

def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)

class Board(Ledger):
 def build(self):
  c=self.csvid
  if c in (ASHES,WAVE):
   self.add('nonbasic',"Mishra's Factory",0,'battlefield');self.add('basic','Island',0,'battlefield');self.add('survivor','Grizzly Bears',0,'battlefield')
   if c==WAVE:self.add('artifact','Darksteel Relic',0,'battlefield');self.add('enchantment','Glorious Anthem',0,'battlefield')
   self.add('found','Forest',0,'library');self.add('foreign_deck','Mountain',1,'library')
  elif c==FINALE:
   self.add('own_creature','Grizzly Bears',0,'battlefield');self.add('foe_creature','Hill Giant',1,'battlefield');self.add('noncreature','Darksteel Relic',0,'battlefield')
   for i,n in enumerate(('Grizzly Bears','Hill Giant','Armored Cancrix')):self.add('found'+str(i),n,1,'library')
   self.add('unselected','Island',1,'library');self.add('own_deck','Forest',0,'library')
  else:
   self.add('attacker','Grizzly Bears',0,'battlefield');self.add('nonattacker','Armored Cancrix',0,'battlefield');self.add('foreign','Hill Giant',1,'battlefield');self.add('found','Forest',0,'library');self.add('unselected','Mountain',0,'library');self.add('foreign_deck','Island',1,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def opening(self):
  self.emit('turn',player=0 if self.csvid==SETTLE else self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.csvid==SETTLE:
   self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.observe('attacker','attacking',1);self.observe('attacker','tapped',1);self.observe('nonattacker','attacking',0);self.emit('finish_attackers');self.emit('resolve');self.emit('refresh');self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0)
 def search_inputs(self):
  c=self.csvid
  if c in (ASHES,WAVE):self.emit('choose_dialog',player=0,value=0)
  refs=('found0','found1','found2') if c==FINALE else ('found',)
  for r in refs:self.emit('choose_zone_card',player=0,value=self.rows[self.objects[r]['name']]['csvid'])
 def account(self):
  c=self.csvid;self.move('source','graveyard')
  if c in (ASHES,WAVE):
   self.move('nonbasic','graveyard')
   if c==WAVE:self.move('artifact','graveyard');self.move('enchantment','graveyard')
   self.enter('found',tapped=int(c==WAVE));self.shuffles[0]+=1;self.ordered[0]=False
  elif c==FINALE:
   self.move('own_creature','graveyard');self.move('foe_creature','graveyard')
   for r in ('found0','found1','found2'):self.move(r,'graveyard')
   self.shuffles[1]+=1;self.ordered[1]=False
  else:
   self.move('attacker','exile');self.enter('found',tapped=1);self.shuffles[0]+=1;self.ordered[0]=False
 def run(self):
  self.opening();self.cast_paid('source',player_target=0 if self.csvid==SETTLE else None);self.search_inputs();self.settle();self.account();self.done()

def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Keep the four measured controls' class, expectations and FULL metadata intact.
from copy import deepcopy
_ControlBoard=Board
MODES={
 ASHES:{0:('two_lands','only_basics','indestructible','decline','fewer_basics','countered','short_color','short_generic','lost_land','replay'),1:('two_lands','only_basics','indestructible','decline','fewer_basics','countered','short_color','short_generic','lost_land','replay','borrowed_land')},
 WAVE:{p:('two_lands','only_basics','artifact_only','artifact_land','decline','fewer_basics','countered','short_color','short_generic','replay') for p in (0,1)},
 FINALE:{0:('search_none','one_creature','short_library','no_battlefield_creatures','indestructible','shroud_creature','replay','protected_opponent','short_color','short_generic','countered'),1:('protected_opponent','short_color','short_generic','countered')},
 SETTLE:{p:('two_attackers','vigilant','indestructible','fewer_basics','search_none','no_attackers','countered','short_color','short_generic','late_shroud','replay') for p in (0,1)},
}
MATRIX_GAPS={c:list(GAPS[c])+[
 'Expanded actual paid matrix; the calibrated control retains its original BODY/FULL exactly. Matrix land witnesses start tapped, independently excluding usable battlefield mana from exact fee/shortage vectors; this changes no removal eligibility.',
 'Intentional optional search choices are actual Human0 inputs. Search-none means cancel at a real hidden-zone picker after entering that search, preserving Oracle one shuffle; Ashes/Wave explicit dialog Decline is a distinct no-search/no-shuffle choice.',
 'Underfunded and protected-opponent scenes guard actual paid cast admission before queuing any dependent resolution choices; fatal failures certify only the real admission prefix. Sorcery negative timing is not asserted through the permissive direct-cast adapter.',
 'Real Counterspell/paid Boomerang or Gilded Light responses and capture/replay retain owner-zone and cost receipts. A moved hand or entered permanent is rebound to the actual unique physical object. No transient source-proxy identity, AI preference or unused-choice Known.',
 'Regeneration/sacrifice prevention/opponent search modifiers remain explicit qualified-window holds. Zero-attacker Settle does not force an unoffered optional search or assign a required shuffle to one of two permitted no-action outcomes.'
 ] for c in CONTROLS}

def variants(s):
 c=s['csvid'];return [CONTROLS[c]]+[k+'_'+str(p) for p in (0,1) for k in MODES[c][p]]

class MatrixBoard(_ControlBoard):
 def build(self):
  c,k=self.csvid,self.mode
  if c in (ASHES,WAVE):
   self.removed=[];self.search_refs=[];self.land_refs=[]
   if k not in ('only_basics','artifact_only'):
    self.add('nonbasic','Darksteel Citadel' if k=='artifact_land' else "Mishra's Factory",1 if k=='borrowed_land' else 0,'battlefield');self.land_refs.append('nonbasic');self.removed.append('nonbasic')
    if k in ('two_lands','fewer_basics','lost_land'):
     self.add('other_land','Tundra',0,'battlefield');self.land_refs.append('other_land');self.removed.append('other_land')
   self.add('basic','Island',0,'battlefield');self.land_refs.append('basic');self.add('survivor','Grizzly Bears',0,'battlefield')
   if k=='indestructible' and c==ASHES:
    self.add('protected_land','Darksteel Citadel',0,'battlefield');self.land_refs.append('protected_land')
   if c==WAVE and k not in ('only_basics','two_lands','fewer_basics','artifact_land'):
    self.add('artifact','Darksteel Relic',0,'battlefield');self.add('enchantment','Glorious Anthem',0,'battlefield');self.removed+=['artifact','enchantment']
   for r in self.land_refs:self.tapped[r]=1
   if k not in ('only_basics','artifact_only'):
    self.add('found','Forest',0,'library');self.search_refs=['found']
    if k=='two_lands':self.add('found_second','Mountain',0,'library');self.search_refs.append('found_second')
   self.add('foreign_deck','Plains',1,'library')
   if k=='lost_land':self.add('answer','Boomerang',0,'hand')
   if k=='borrowed_land':self.add('theft','Confiscate',0,'hand')
  elif c==FINALE:
   self.search_refs=[]
   if k!='no_battlefield_creatures':
    self.add('own_creature','Darksteel Myr' if k=='indestructible' else 'Deadly Insect' if k=='shroud_creature' else 'Grizzly Bears',0,'battlefield');self.add('foe_creature','Hill Giant',1,'battlefield')
   self.add('noncreature','Darksteel Relic',0,'battlefield')
   names=('Grizzly Bears',) if k=='one_creature' else ('Grizzly Bears','Hill Giant') if k=='short_library' else ('Grizzly Bears','Hill Giant','Armored Cancrix')
   for i,n in enumerate(names):self.add('found'+str(i),n,self.foe,'library');self.search_refs.append('found'+str(i))
   if k not in ('short_library',):self.add('unselected','Island',self.foe,'library')
   self.add('own_deck','Forest',self.owner,'library')
   if k=='protected_opponent':self.add('ward','Ivory Mask',self.foe,'battlefield')
  else:
   self.search_refs=[];self.attackers=[]
   if k!='no_attackers':
    self.add('attacker','Serra Angel' if k=='vigilant' else 'Darksteel Myr' if k=='indestructible' else 'Grizzly Bears',0,'battlefield');self.attackers.append('attacker')
    if k in ('two_attackers','fewer_basics'):self.add('second_attacker','Hill Giant',0,'battlefield');self.attackers.append('second_attacker')
   self.add('nonattacker','Armored Cancrix',0,'battlefield');self.tapped['nonattacker']=1;self.add('foreign','Hill Giant',1,'battlefield')
   self.add('found','Forest',0,'library');self.search_refs=['found']
   if k=='two_attackers':self.add('found_second','Mountain',0,'library');self.search_refs.append('found_second')
   elif k!='fewer_basics':self.add('unselected','Mountain',0,'library')
   self.add('foreign_deck','Island',1,'library')
   if k=='late_shroud':self.add('answer','Gilded Light',0,'hand')
  if k=='countered':self.add('counter','Counterspell',0,'hand')
 def opening(self):
  turn=0 if self.csvid==SETTLE or self.mode=='borrowed_land' else self.owner
  self.emit('turn',player=turn);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.mode=='borrowed_land':
   self.cast_paid('theft',targets=('nonbasic',));self.settle();self.move('theft','battlefield',0);self.tapped['theft']=0;self.objects['nonbasic']['player']=0;self.emit('bind_permanent',ref='nonbasic',player=0,value=self.rows["Mishra's Factory"]['csvid'],index=-1);self.observe('nonbasic','in_play',1);self.done();self.emit('turn',player=self.owner)
  if self.csvid==SETTLE:
   self.emit('begin_attackers')
   for r in self.attackers:self.emit('attack',ref=r,value=1);self.observe(r,'attacking',1);self.observe(r,'tapped',int(self.mode!='vigilant'))
   self.observe('nonattacker','attacking',0);self.emit('finish_attackers');self.emit('resolve');self.emit('refresh');self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0)
 def negative(self):
  p,k=self.owner,self.mode;pool=self.cost('source')
  if k=='short_generic':pool[0]-=1
  elif k=='short_color':
   col=next(i for i in range(1,6) if pool[i]);pool[0]+=pool[col];pool[col]=0
  self.fund(p,pool);self.wallet[p]=list(pool);self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done()
 def search_inputs(self):
  c,k=self.csvid,self.mode
  if c in (ASHES,WAVE):
   if k=='only_basics':return
   if k=='artifact_only':
    if c==WAVE and self.owner==0:self.emit('choose_dialog',player=0,value=1)
    return
   self.emit('choose_dialog',player=0,value=1 if k=='decline' else 0)
   if k=='decline':return
  if c==SETTLE and k=='no_attackers':return
  if k in ('search_none','late_shroud'):
   self.emit('choose_optional_zone',player=0,value=0);return
  for r in self.search_refs:self.emit('choose_zone_card',player=0,value=self.rows[self.objects[r]['name']]['csvid'])
  if c==FINALE and k=='one_creature':self.emit('choose_optional_zone',player=0,value=0)
 def account(self):
  c,k=self.csvid,self.mode;self.move('source','graveyard')
  if k in ('countered','late_shroud'):return
  if c in (ASHES,WAVE):
   for r in self.removed:
    if k=='lost_land' and r=='nonbasic':continue
    self.move(r,'graveyard')
   if k=='borrowed_land':self.move('theft','graveyard')
   searched=k not in ('decline','only_basics','artifact_only')
   if searched:
    for r in self.search_refs:self.enter(r,tapped=int(c==WAVE))
    self.shuffles[0]+=1;self.ordered[0]=False
  elif c==FINALE:
   if 'own_creature' in self.objects:
    if k!='indestructible':self.move('own_creature','graveyard')
    self.move('foe_creature','graveyard')
   if k!='search_none':
    for r in self.search_refs:self.move(r,'graveyard')
   self.shuffles[self.foe]+=1;self.ordered[self.foe]=False
  else:
   for r in self.attackers:self.move(r,'exile')
   if k=='no_attackers':self.shuffle_known[0]=False;return
   if k!='search_none':
    for r in self.search_refs:self.enter(r,tapped=1)
   self.shuffles[0]+=1;self.ordered[0]=False
 def scene(self):
  c,k=self.csvid,self.mode
  if k in ('short_color','short_generic','protected_opponent'):self.negative();return
  self.cast_paid('source',player_target=0 if c==SETTLE else None)
  if k=='countered':
   self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard')
  elif k in ('lost_land','late_shroud'):
   self.cast_paid('answer',response=True,targets=('nonbasic',) if k=='lost_land' else ())
   self.search_inputs();self.settle(response=True);self.move('answer','graveyard')
   if k=='lost_land':
    self.move('nonbasic','hand');self.emit('bind_hand',ref='nonbasic',player=self.owners['nonbasic'],value=self.rows[self.objects['nonbasic']['name']]['csvid']);self.emit('require_card',ref='nonbasic',prop='in_hand',value=1)
  else:self.search_inputs();self.settle()
  self.account();self.done()
 def run(self):
  self.opening()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()

def Board(c,name,mode,owner,rows,oracle):
 cls=_ControlBoard if mode+'_'+str(owner)==CONTROLS[c] else MatrixBoard
 return cls(c,name,mode,owner,rows,oracle)

_expand_controls=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_expand_controls(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant']!=CONTROLS[c]:row['_recipe']['untested_components']=MATRIX_GAPS[c]
 return out
