"""Whole additional cast payments, made through real native casting callbacks."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from end_step_resources_and_conditions_recipes import Board as ResourceBoard
from upkeep_mandatory_payments_recipes import ZONES,ZERO
from activated_graveyard_retrieval_recipes import setup_record,action as base_action
from recipes import cost_from_oracle
FAMILY='spell_additional_payment_effects';PREFIX='SpellAdditionalPaymentEffectsRecipe';SEED=9012
PROFILE=Path(__file__).with_name('data')/'spell_additional_payment_effects_wave9_profiles.json'
AXE,INSIGHT,LUNGE,SUMMONS,BOND,STAKE,RITUAL,RADIUS=8594,15178,11910,10904,8178,12322,9667,10905
SOURCES={AXE:'time_spiral.c',INSIGHT:'origins.c',LUNGE:'innistrad.c',SUMMONS:'rise_of_the_eldrazi.c',BOND:'dissension.c',STAKE:'avacyn_restored.c',RITUAL:'shadowmoor.c',RADIUS:'rise_of_the_eldrazi.c'}
MODES={AXE:('discard','mana','mana_with_card','nonland_discard','countered','fizzle','no_target','no_extra'),INSIGHT:('discard','nonbasic','nonland','foreign_only','short','countered','archive'),LUNGE:('exile','power4','power0','wrong_type','foreign_only','countered','fizzle'),SUMMONS:('one','two','zero_with_land','no_land','nonbasic','foreign_only','countered','combat'),BOND:('x2','x0','x1','countered','wrong_color','short','armor'),STAKE:('one','two','zero','foreign_only','fresh','tapped','countered','walker'),RITUAL:('blue','black','shroud','lethal','no_creature','foreign_only','countered'),RADIUS:('reveal','high_mv','zero_mv','wrong_type','foreign_only','countered','no_foe','indestructible')}
HUMAN_ONLY={(AXE,'mana_with_card'),(SUMMONS,'two'),(SUMMONS,'zero_with_land')}
TOKEN_NAMES={'Elemental'}
GAPS={str(AXE):['The discard alternative has only one actual nonspell hand card and onlyR funded, so native AUTOCHOOSE_IF_1 requires no guessed dialog. The mandatory human discard uses existing discard_policy1; AI naturally discards its sole legal card. Both-affordable Pay5 choice is human-only; no unoffered AI strategy is asserted.'],str(INSIGHT):['Actual additional land discard precedes pending source and persists through Counterspell. A separately paid Archive distinguishes draw2 from put-into-hand.'],str(LUNGE):['Simple independently pinned creature powers avoid unsupported graveyard characteristic-defining power. The source exiles the real own card before pending; physical exiled identity/cost persists through target bounce or counter.'],str(SUMMONS):['AI variable-count choice is not controlled by a target plan: both-seat one-land scenes have one legal land, while explicit two-land and zero-selection controls are human-only. No-land/foreign-only and zero-choice scenes stop at the genuine cast/pending boundary, retaining correct zero-cost availability/cast expectations without claiming a resolution that may be unreachable. Other paid scenes resolve and test both tokens and actual combat.'],str(BOND):['X is chosen by the actual native X request with exact colored/generic funding. Cost life loss and resolution life loss remain distinct under Counterspell and a real damage-prevention permanent.'],str(STAKE):['Real non-symbol tap cost allows fresh creatures. The native tap picker explicitly exposes Done (policy2); only this picker uses choose_done_target. Icy Manipulator supplies an actually tapped contrary payer.'],str(RITUAL):['Its cost is not an Oracle target: real Shroud creature is eligible. Exact -1/-1 counter is observed at pending boundary; lethal payer moves to graveyard, cost survives countering, real hybrid U/B alternatives are funded.'],str(RADIUS):['Reveal acknowledgement is informational; exact hand retention and real downstream mana-value damage are tested without claiming display visibility. Current X of an off-stack revealed card is0; a real zero-mana land creature provides independent zero-value control.']}
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,cid):
 pin=profiles()['sources'].get(record.get('name',''))
 if cid not in SOURCES or not pin or pin['registry']['csvid']!=cid or not exact(record,pin['oracle']):raise ValueError('whole pinned additional-payment card required')
 fee=[1,0,1,0,0,0] if cid==RITUAL else cost_from_oracle(dict(record,mana_cost=record['mana_cost'].replace('{X}','')))
 return dict(csvid=cid,printed_cost=record['mana_cost'],payment=fee,oracle_text=record['oracle_text'],keywords=record.get('keywords',[]))
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in (0,1) if not(p==1 and (s['csvid'],m) in HUMAN_ONLY)]
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('complete reviewed additional-payment variants required')
def spec(d,record):
 pin=profiles()['sources'].get(record.get('name','')) if record else None
 if not pin:raise ValueError('pinned source required')
 s=classify(record,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact version2 whole card required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 pins=profiles()
 if set(pins)!={'sources','witnesses','runtime_tokens'} or set(SOURCES)!={v['registry']['csvid'] for v in pins['sources'].values()}:raise ValueError('complete source profile required')
 for n,v in (pins['sources']|pins['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or v['registry']['kind']!='card' or oracle[n]['layout']!='normal':raise ValueError('source or witness changed: '+n)
  if n in pins['sources']:classify(oracle[n],v['registry']['csvid'])
 if set(pins['runtime_tokens'])!=TOKEN_NAMES or any(not exact(rows.get(n),v['registry']) for n,v in pins['runtime_tokens'].items()):raise ValueError('native token identity changed')
def action(s,zones):
 if s[0]=='choose_done_target':return dict(op=s[0],player=s[4])
 return base_action(s,zones)
class Board(ResourceBoard):
 def __init__(self,*args):
  super().__init__(*args);self.dynamic={};self.damage={};self.minus={};self.loyalty={};self.sequence=0;self.build()
 def deck(self,p,names):
  for i,n in enumerate(names):self.add('deck_'+str(p)+'_'+str(i),n,p,'library')
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if m=='fizzle':self.add('bounce','Unsummon',q,'hand')
  if c==AXE:
   if m!='no_target':self.add('victim','Wall of Stone',q,'battlefield')
   if m not in ('mana','no_extra'):self.add('payment','Spellbook' if m=='nonland_discard' else 'Forest',p,'hand')
  elif c==INSIGHT:
   self.deck(p,['Forest']*8)
   if m!='foreign_only':self.add('payment','Spellbook' if m=='nonland' else 'Volcanic Island' if m=='nonbasic' else 'Forest',p,'hand')
   else:self.add('foreign','Forest',q,'hand')
   if m=='archive':self.add('archive',"Alhammarret's Archive",p,'hand')
  elif c==LUNGE:
   self.add('victim','Wall of Stone',q,'battlefield');self.add('cost','Forest' if m=='wrong_type' else 'Rumbling Baloth' if m=='power4' else 'Darksteel Myr' if m=='power0' else 'Grizzly Bears',q if m=='foreign_only' else p,'graveyard');self.add('wrong_grave','Forest',p,'graveyard')
  elif c==SUMMONS:
   count=2 if m=='two' else 0 if m in ('no_land','foreign_only') else 1
   self.pay_refs=[]
   for i in range(count):
    ref='land'+str(i);self.add(ref,'Volcanic Island' if m=='nonbasic' else 'Forest',p,'battlefield');self.pay_refs.append(ref)
   self.add('foe_land','Forest',q,'battlefield')
   self.x=0 if m in ('zero_with_land','no_land','foreign_only') else count
  elif c==BOND:
   self.x=0 if m=='x0' else 1 if m=='x1' else 2
   if m=='armor':self.add('armor',"Urza's Armor",q,'battlefield')
  elif c==STAKE:
   self.pay_refs=[]
   count=2 if m in ('two','zero') else 0 if m=='foreign_only' else 1
   for i in range(count):
    ref='payer'+str(i);self.add(ref,'Squire',p,'hand' if m=='fresh' else 'battlefield');self.pay_refs.append(ref)
   self.add('foreign','Grizzly Bears',q,'battlefield')
   if m=='tapped':self.add('icy','Icy Manipulator',q,'battlefield')
   if m=='walker':self.add('walker','Jace Beleren',q,'battlefield');self.loyalty['walker']=3
   self.x=0 if m in ('zero','foreign_only','tapped') else count
  elif c==RITUAL:
   if m!='no_creature':self.add('payer','Sphinx of Jwar Isle' if m=='shroud' else 'Suntail Hawk' if m=='lethal' else 'Grizzly Bears',q if m=='foreign_only' else p,'battlefield')
   self.deck(p,['Forest']*8)
  elif c==RADIUS:
   self.add('reveal','Forest' if m=='wrong_type' else 'Scaled Wurm' if m=='high_mv' else 'Dryad Arbor' if m=='zero_mv' else 'Grizzly Bears',q if m=='foreign_only' else p,'hand');self.add('own','Rumbling Baloth',p,'battlefield');self.add('walker','Jace Beleren',q,'battlefield');self.loyalty['walker']=3
   if m!='no_foe':
    self.add('wall','Wall of Stone',q,'battlefield');self.add('small','Suntail Hawk',q,'battlefield')
    if m=='indestructible':self.add('indestructible','Darksteel Myr',q,'battlefield')
 def begin(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.emit('discard_policy',value=1);self.state()
 def finish(self):self.emit('resolve');self.emit('refresh');self.emit('assert_stack',value=0)
 def witness(self,r,*,target=None,permanent=False):
  p=self.objects[r]['player'];self.fund(p,cost_from_oracle(self.oracle[self.objects[r]['name']]))
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.pools[p]=list(ZERO);self.emit('require_card',ref=r,prop='in_hand',value=0);self.finish();self.move(r,'battlefield' if permanent else 'graveyard')
 def state(self):
  self.emit('assert_unused_choices',value=0);universe={self.rows[o['name']]['csvid'] for o in self.objects.values()}|{self.rows[n]['csvid'] for n in TOKEN_NAMES}
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);count=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   for cid in sorted(universe):
    for z,k in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=k,index=cid,value=count[cid,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
   if r in self.dynamic:
    a,b,col=self.dynamic[r];self.observe(r,'power',a);self.observe(r,'toughness',b);self.observe(r,'color',col);self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='token',value=1)
   elif 'Creature' in self.oracle[o['name']]['type_line']:
    self.observe(r,'power',int(self.oracle[o['name']]['power'])-self.minus.get(r,0));self.observe(r,'toughness',int(self.oracle[o['name']]['toughness'])-self.minus.get(r,0));self.observe(r,'damage',self.damage.get(r,0))
   if r in self.minus:self.emit('assert_counter',ref=r,prop='minus1',value=self.minus[r])
  for r,n in self.loyalty.items():self.emit('assert_counter',ref=r,prop='loyalty',value=n)
 def fee(self):
  c,m=self.csvid,self.mode
  if c==AXE:return [5 if m in ('mana','mana_with_card','no_extra') else 0,0,0,0,1,0]
  if c==BOND:return [self.x,1,0,0,0,0]
  if c==RITUAL:return [1,1,0,0,0,0] if m=='black' else [1,0,1,0,0,0]
  return classify(self.oracle[self.name],c)['payment']
 def inputs(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==AXE:
   if p==1 and m in ('discard','nonland_discard','countered','fizzle'):self.emit('choose_dialog',player=p,value=0)
   if m=='mana_with_card':self.emit('choose_dialog',player=p,value=1)
   self.emit('choose_target',ref='victim',player=p)
  elif c==INSIGHT:self.emit('choose_zone_card',player=p,value=self.rows[self.objects['payment']['name']]['csvid'])
  elif c==LUNGE:self.emit('choose_zone_card',player=p,value=self.rows[self.objects['cost']['name']]['csvid']);self.emit('choose_target',ref='victim',player=p)
  elif c==SUMMONS and p==0:
   if m=='zero_with_land':self.emit('choose_cancel_target',player=p)
   else:
    for r in self.pay_refs:self.emit('choose_target',ref=r,player=p)
  elif c==BOND:self.emit('choose_x',player=p,value=self.x)
  elif c==STAKE:
   if m=='zero':self.emit('choose_done_target',player=p)
   elif m not in ('foreign_only','tapped'):
    for r in self.pay_refs:self.emit('choose_target',ref=r,player=p)
   if m=='walker':self.emit('choose_target',ref='walker',player=p)
   else:self.emit('choose_player',player=p,value=self.foe)
  elif c==RITUAL:self.emit('choose_target',ref='payer',player=p)
  elif c==RADIUS:
   self.emit('choose_zone_card',player=p,value=self.rows[self.objects['reveal']['name']]['csvid'])
   if p==0:self.emit('choose_dialog',player=p,value=0)
 def costs(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==AXE and m not in ('mana','mana_with_card'):self.move('payment','graveyard')
  elif c==INSIGHT:self.move('payment','graveyard')
  elif c==LUNGE:self.move('cost','exile')
  elif c==SUMMONS:
   for r in self.pay_refs[:self.x]:self.move(r,'graveyard')
  elif c==BOND:self.life[p]-=self.x
  elif c==STAKE:
   for r in self.pay_refs[:self.x]:self.tapped[r]=True
  elif c==RITUAL:
   self.minus['payer']=1
   if int(self.oracle[self.objects['payer']['name']]['toughness'])==1:self.move('payer','graveyard')
 def effects(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c in (AXE,LUNGE):self.damage['victim']=5 if c==AXE else int(self.oracle[self.objects['cost']['name']]['power'])
  elif c==INSIGHT:self.draw(p,4 if m=='archive' else 2)
  elif c==SUMMONS:
   for i in range(2):
    r='token_'+str(i);self.objects[r]=dict(name='Elemental',player=p,zone='battlefield');self.true_owner[r]=p;self.tapped[r]=False;self.dynamic[r]=(self.x,self.x,16);self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows['Elemental']['csvid'],index=i)
  elif c==BOND:self.life[self.foe]-=self.x
  elif c==STAKE:
   if m=='walker':self.loyalty.pop('walker');self.move('walker','graveyard')
   else:self.life[self.foe]-=3*self.x
  elif c==RITUAL:self.draw(p,2)
  elif c==RADIUS:
   n=self.oracle[self.objects['reveal']['name']];amount=0 if m=='zero_mv' else sum(cost_from_oracle(n))
   for r,o in self.objects.items():
    if o['player']==self.foe and o['zone']=='battlefield' and 'Creature' in self.oracle[o['name']]['type_line']:
     self.damage[r]=amount
     if int(self.oracle[o['name']]['toughness'])<=amount and r!='indestructible':self.move(r,'graveyard')
 def play(self):
  c,m,p=self.csvid,self.mode,self.owner;fee=list(self.fee());denied=m in ('no_target','nonland','wrong_type','foreign_only','no_creature','wrong_color','short','no_extra')
  if c in (SUMMONS,STAKE):denied=False
  if m=='short':fee=list(ZERO)
  if m=='wrong_color':fee=[sum(fee),0,0,0,0,0]
  if m=='no_extra':fee=[0,0,0,0,1,0]
  self.fund(p,fee)
  if denied:
   self.emit('cast',ref='source',value=0);self.emit('assert_stack',value=0);self.state();return
  boundary=c==SUMMONS and m in ('zero_with_land','no_land','foreign_only')
  self.inputs();self.emit('cast',ref='source',value=1);self.pools[p]=list(ZERO);self.move('source','pending');self.costs();self.emit('assert_stack',value=1);self.observe('source','in_hand',0);self.state()
  if boundary:return
  self.emit('announce_spell',ref='source')
  if m in ('countered','fizzle'):
   q=self.foe;self.fund(q,[0,0,2 if m=='countered' else 1,0,0,0])
   if m=='fizzle':self.emit('choose_target',ref='victim',player=q)
   self.emit('cast_response',ref='counter' if m=='countered' else 'bounce',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('counter' if m=='countered' else 'bounce','graveyard')
   if m=='fizzle':self.move('victim','hand')
  else:self.finish();self.effects()
  self.move('source','graveyard');self.emit('assert_stack',value=0);self.state()
  if c==SUMMONS and m=='combat':self.combat()
 def combat(self):
  for _ in range(2):
   for p in (0,1):self.fund(p,ZERO)
   self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current)
  self.emit('turn',player=self.owner);self.emit('begin_attackers');self.emit('attack',ref='token_0',value=1);self.tapped['token_0']=True;self.emit('finish_attackers');self.finish();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.finish();self.emit('end_combat');self.life[self.foe]-=self.x;self.state()
 def run(self):
  self.begin();c,m,p=self.csvid,self.mode,self.owner
  if c==INSIGHT and m=='archive':self.witness('archive',permanent=True)
  if c==STAKE and m=='fresh':self.witness('payer0',permanent=True);self.observe('payer0','sick',1)
  if c==STAKE and m=='tapped':
   q=self.foe;self.fund(q,[1,0,0,0,0,0]);self.emit('choose_target',ref='payer0',player=q);self.emit('activate',ref='icy',value=1);self.pools[q]=list(ZERO);self.tapped['icy']=True;self.finish();self.tapped['payer0']=True
  self.play()
  if m==MODES[c][0] and p==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,variant,rows,oracle):
 m,p=variant.rsplit('_',1);b=Board(cid,name,m,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);zones={k:n for n,k in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};out=[]
 for variant in v:
  b=trial(cid,name,variant,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[str(cid)])))
 return out

# The calibrated pilot Board/variants/records remain immutable. New branches opt in.
PILOT_IDS=frozenset(SOURCES)
HOPE,GREED,FODDER,PYRE,MISERY,SCRYING,SOUL,SURGE,TOXIC,ROAR,PREROGATIVE,PRESENCE,FLAMES=3072,7195,9143,11982,2988,5698,1821,2363,13650,14887,14899,15464,15584
SOURCES.update({HOPE:'tempest.c',GREED:'champions_of_kamigawa.c',FODDER:'lorwyn.c',PYRE:'innistrad.c',MISERY:'weatherlight.c',SCRYING:'odissey.c',SOUL:'fallen_empires.c',SURGE:'alliances.c',TOXIC:'commander_2013.c',ROAR:'dragons_of_tarkir.c',PREROGATIVE:'dragons_of_tarkir.c',PRESENCE:'battle_for_zendikar.c',FLAMES:'oath_of_the_gatewatch.c'})
MODES.update({HOPE:('one','two','zero','foe_short','countered','nonland_discard'),GREED:('one','two','zero','self_target','countered','wrong_subtype'),FODDER:('goblin','wrong_type','foreign_only','own_target','countered','fizzle','expiry'),PYRE:('one','two','zero','foreign_only','countered','fizzle','no_target'),MISERY:('one','two','zero','foreign_only','walker','countered'),SCRYING:('one','two','zero','land_cost','foreign_only','countered'),SOUL:('thrull','non_thrull','shroud_payer','countered','foreign_only','no_grave','hexmage','foreign_owner'),SURGE:('green','red','multicolor','wrong_color','countered','expiry','trample'),TOXIC:('pay2','expiry','indestructible','countered','zero','wrong_color'),ROAR:('reveal','controlled','none','decline','removed_dragon','countered','fizzle'),PREROGATIVE:('reveal','controlled','none','decline','paid','removed_dragon','wrong_color'),PRESENCE:('equal','power_above','zero_power','wrong_color','foreign_only','countered','power_changed'),FLAMES:('basic','nonbasic','tapped','foreign_owner','walker','countered','fizzle','foe_land')})
HUMAN_ONLY|={(SURGE,'trample'),(TOXIC,'zero')}
GAPS.update({str(HOPE):['Actual1B baseline plus extra generic payment is chosen through the native discard count, not an invented X request. Existing discard_policy1 answers the exact offered cost picker; sole/interchangeable cost cards make its choice lawful. Opponent coercion uses real caster-controlled selection. Headless visibility is unobserved.'],str(GREED):['Both actors use only a bounded set of independently legal Spirit costs, with actual automatic AI sacrifices rather than unoffered intents. Optional zero with no eligible Spirit remains legal. A noncreature Spirit-permanent witness is not manufactured.'],str(FODDER):['Actual Goblin sacrifice precedes target resolution. -5/-5 is temporary, not counters; controller damage is independently observed even when caster targets its own creature.'],str(PYRE):['Own grave cards are really exiled; bounded available count below victim toughness removes AI optional-count ambiguity. No-target scene probes actual callback legality with funded mana only, without forcing an illegal picker.'],str(MISERY):['Actual own creature cards are exiled through repeated optional native tutors. The wrong-type-only grave scene declines its real optional selector; no illegal creature or synthetic grave history is supplied.'],str(SCRYING):['Real grave selections determine X; metadata cc[1]=0 and the callback charges selected-count generic, so no unoffered choose_x hint is emitted. Existing has_mana returns available count, allowing actual1/2 selections.'],str(SOUL):['A real Thrull exile produces the printed+2/+2 counter. The direct counter-kind alias is absent; exact P/T and a genuinely paid Hexmage removal prove the counter effect without a new getter. Reanimation binds the actual returned card; no permission or permanent is created by the test.'],str(SURGE):['Real typed hand discard and temporary mana-value-scaled pump; actual two-block-point human allocation proves Trample. The AI can choose other legal allocations, so that exact allocation case is human-only.'],str(TOXIC):['Human real number choice pays life; native AI legal amount is calibrated by exactly one opposing toughness2 creature. ExplicitX0 choice is human-only and stops at cast/pending boundary so a source zero-cost rejection is ordinary, never an invalid parent announcement.'],str(ROAR):['Real optional Dragon hand reveal or controlled Dragon at cast establishes the condition. Human reveal acknowledgement is supplied; existing AI notice policy is retained. Native hand Cancel is a real offered decline, not a fabricated dialog.'],str(PREROGATIVE):['Actual paid Counterspell is a legal target on an uncounterable spell: the comparison tests its effect, not an illegal target. The existing response context is used. Separate Dragon removal action is real; no invented second nested response window is claimed.'],str(PRESENCE):['Real colorless creature reveal remains in hand; the revealed power is fixed while current target power is rechecked after actual Giant Growth response. No display visibility is claimed.'],str(FLAMES):['A controlled land physically returns to its true owner as additional cost. Icy Manipulator supplies the actual tapped-land control; no tapped flag or ownership is synthesized.']})
class FollowerBoard(Board):
 def __init__(self,*args):
  self.pump={};self.p2=False;super().__init__(*args)
 def observe(self,ref,prop,value):
  if ref in self.pump and prop in ('power','toughness'):value+=self.pump[ref][0 if prop=='power' else 1]
  super().observe(ref,prop,value)
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.cost_refs=[]
  if m=='countered' or c==PREROGATIVE and m in ('reveal','controlled','none','decline'):self.add('counter','Counterspell',q,'hand')
  if m in ('fizzle','removed_dragon'):self.add('bounce','Unsummon',q,'hand')
  if m=='power_changed':self.add('growth','Giant Growth',q,'hand')
  if c==HOPE:
   self.x=0 if m=='zero' else 2 if m in ('two','foe_short') else 1
   for i in range(self.x):
    r='payment'+str(i);self.add(r,'Giant Growth' if m=='nonland_discard' else 'Forest',p,'hand');self.cost_refs.append(r)
   self.foe_cards=[]
   for i in range(1 if m=='foe_short' else 2):
    r='opponent_hand'+str(i);self.add(r,'Grizzly Bears' if i==0 else 'Island',q,'hand');self.foe_cards.append(r)
  elif c==GREED:
   self.x=0 if m in ('zero','wrong_subtype') else 2 if m=='two' else 1
   for i in range(self.x):
    r='spirit'+str(i);self.add(r,'Kami of Ancient Law',p,'battlefield');self.cost_refs.append(r)
   self.add('wrong','Grizzly Bears',p,'battlefield');self.add('foreign','Kami of Ancient Law',q,'battlefield')
  elif c==FODDER:
   self.add('payer','Grizzly Bears' if m=='wrong_type' else 'Mogg Fanatic',q if m=='foreign_only' else p,'battlefield');self.add('victim','Wall of Stone',p if m=='own_target' else q,'battlefield')
  elif c in (PYRE,MISERY,SCRYING):
   self.x=0 if m in ('zero','foreign_only') else 2 if m=='two' else 1
   for i in range(self.x):
    r='exile_cost'+str(i);self.add(r,'Forest' if c==PYRE or c==SCRYING and m in ('land_cost','two') else 'Grizzly Bears',p,'graveyard');self.cost_refs.append(r)
   if m=='foreign_only':
    for i in range(2):self.add('foreign_grave'+str(i),'Grizzly Bears',q,'graveyard')
   if c==PYRE and m!='no_target':self.add('victim','Wall of Stone',q,'battlefield')
   if c==MISERY:
    if m=='zero':self.add('wrong_grave','Forest',p,'graveyard')
    if m=='walker':self.add('walker','Jace Beleren',q,'battlefield');self.loyalty['walker']=3
   if c==SCRYING:self.deck(p,['Forest']*8)
  elif c==SOUL:
   self.is_thrull=m not in ('non_thrull','shroud_payer')
   self.add('payer','Grizzly Bears' if m=='non_thrull' else 'Sphinx of Jwar Isle' if m=='shroud_payer' else 'Morgue Thrull',q if m=='foreign_only' else p,'battlefield',opponent_owned=m=='foreign_owner')
   if m!='no_grave':self.add('returned','Grizzly Bears',p,'graveyard')
   else:self.add('wrong_grave','Forest',p,'graveyard')
   if m=='hexmage':self.add('hexmage','Vampire Hexmage',p,'hand')
  elif c==SURGE:
   self.add('payment','Shock' if m=='red' else 'Manamorphose' if m=='multicolor' else 'Counterspell' if m=='wrong_color' else 'Giant Growth',p,'hand');self.add('victim','Grizzly Bears',p,'battlefield')
   if m=='trample':self.add('blocker','Squire',q,'battlefield')
  elif c==TOXIC:
   self.x=0 if m=='zero' else 2;self.add('own','Wall of Stone' if m=='expiry' else 'Squire',p,'battlefield');self.add('victim','Grizzly Bears',q,'battlefield')
   if m=='indestructible':self.add('indestructible','Darksteel Myr',q,'battlefield')
  elif c in (ROAR,PREROGATIVE):
   self.has_dragon=m in ('reveal','controlled','paid','removed_dragon','countered','fizzle')
   if m in ('controlled','removed_dragon'):self.add('dragon','Shivan Dragon',p,'battlefield')
   elif m in ('reveal','paid','decline','countered','fizzle'):self.add('dragon','Shivan Dragon',p,'hand')
   elif m=='none':self.add('not_dragon','Grizzly Bears',p,'hand')
   if c==ROAR:self.add('victim','Wall of Stone',q,'battlefield')
   else:self.deck(p,['Forest']*8)
  elif c==PRESENCE:
   self.add('reveal','Squire' if m=='wrong_color' else 'Darksteel Myr' if m=='zero_power' else 'Walking Atlas',q if m=='foreign_only' else p,'hand');self.add('victim','Grizzly Bears' if m=='power_above' else 'Wall of Stone' if m=='zero_power' else 'Squire',q,'battlefield')
  elif c==FLAMES:
   self.add('land','Volcanic Island' if m=='nonbasic' else 'Forest',q if m=='foe_land' else p,'battlefield',opponent_owned=m=='foreign_owner')
   if m=='tapped':self.add('icy','Icy Manipulator',q,'battlefield')
   if m=='walker':self.add('walker','Jace Beleren',q,'battlefield');self.loyalty['walker']=3
   else:self.add('victim','Wall of Stone',q,'battlefield')
 def fee(self):
  if self.csvid==HOPE:return [1+self.x,1,0,0,0,0]
  if self.csvid==SCRYING:return [self.x,1,0,0,0,0]
  return classify(self.oracle[self.name],self.csvid)['payment']
 def inputs(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==GREED:
   self.emit('choose_player',player=p,value=p if m=='self_target' else self.foe)
   if p==0:
    for r in self.cost_refs:self.emit('choose_target',ref=r,player=p)
  elif c==FODDER:
   if p==0:self.emit('choose_target',ref='payer',player=p)
   self.emit('choose_target',ref='victim',player=p)
  elif c in (PYRE,MISERY,SCRYING):
   if c==PYRE:self.emit('choose_target',ref='victim',player=p)
   if c==MISERY:
    if m=='walker':self.emit('choose_target',ref='walker',player=p)
    else:self.emit('choose_player',player=p,value=self.foe)
   for r in self.cost_refs:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
   if c==MISERY and m=='zero':self.emit('choose_zone',player=p,value=-1)
  elif c==SOUL:self.emit('choose_target',ref='payer',player=p);self.emit('choose_zone_card',player=p,value=self.rows['Grizzly Bears']['csvid'])
  elif c==SURGE:self.emit('choose_target',ref='victim',player=p);self.emit('choose_zone_card',player=p,value=self.rows[self.objects['payment']['name']]['csvid'])
  elif c==TOXIC and p==0:self.emit('choose_number',player=p,value=self.x)
  elif c in (ROAR,PREROGATIVE):
   if 'dragon' in self.objects and self.objects['dragon']['zone']=='hand':
    if m=='decline':self.emit('choose_zone',player=p,value=-1)
    else:
     self.emit('choose_zone_card',player=p,value=self.rows['Shivan Dragon']['csvid'])
     if p==0:self.emit('choose_dialog',player=p,value=0)
   if c==ROAR:self.emit('choose_target',ref='victim',player=p)
  elif c==PRESENCE:
   self.emit('choose_zone_card',player=p,value=self.rows[self.objects['reveal']['name']]['csvid'])
   if p==0:self.emit('choose_dialog',player=p,value=0)
   self.emit('choose_target',ref='victim',player=p)
  elif c==FLAMES:
   self.emit('choose_target',ref='land',player=p);self.emit('choose_target',ref='walker' if m=='walker' else 'victim',player=p)
 def costs(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==HOPE:
   for r in self.cost_refs:self.move(r,'graveyard')
  elif c==GREED:
   for r in self.cost_refs:self.move(r,'graveyard')
  elif c==FODDER:self.move('payer','graveyard')
  elif c in (PYRE,MISERY,SCRYING):
   for r in self.cost_refs:self.move(r,'exile')
  elif c==SOUL:self.move('payer','exile')
  elif c==SURGE:self.move('payment','graveyard')
  elif c==TOXIC:self.life[p]-=self.x
  elif c==FLAMES:self.move('land','hand')
 def resolution_choices(self):
  if self.csvid==HOPE:
   for r in self.foe_cards[:self.x]:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'])
 def effects(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==HOPE:
   for r in self.foe_cards[:self.x]:self.move(r,'graveyard')
  elif c==GREED:
   amount=2+2*self.x;self.life[p if m=='self_target' else self.foe]-=amount;self.life[p]+=amount
  elif c==FODDER:self.pump['victim']=(-5,-5);self.life[self.objects['victim']['player']]-=5
  elif c==PYRE:self.damage['victim']=self.x
  elif c==MISERY:
   if m=='walker':self.loyalty['walker']-=self.x
   else:self.life[self.foe]-=self.x
  elif c==SCRYING:self.draw(p,self.x);self.life[p]-=self.x
  elif c==SOUL:
   self.move('returned','battlefield');self.emit('bind_permanent_copy',ref='returned',player=p,value=self.rows['Grizzly Bears']['csvid'],index=0)
   if self.is_thrull:self.pump['returned']=(2,2);self.p2=True
  elif c==SURGE:self.pump['victim']=(2,0)
  elif c==TOXIC:
   for r,o in self.objects.items():
    if o['zone']=='battlefield' and 'Creature' in self.oracle[o['name']]['type_line']:
     self.pump[r]=(-self.x,-self.x)
     if int(self.oracle[o['name']]['toughness'])<=self.x:self.move(r,'graveyard')
  elif c==ROAR:self.damage['victim']=3;self.life[self.foe]-=3 if self.has_dragon else 0
  elif c==PREROGATIVE:self.draw(p,4)
  elif c==PRESENCE:
   power=int(self.oracle[self.objects['victim']['name']]['power'])+self.pump.get('victim',(0,0))[0];revealed=int(self.oracle[self.objects['reveal']['name']]['power'])
   if power<=revealed:self.move('victim','exile')
  elif c==FLAMES:
   if m=='walker':self.loyalty.pop('walker');self.move('walker','graveyard')
   else:self.damage['victim']=5
 def play(self):
  c,m,p=self.csvid,self.mode,self.owner;fee=list(self.fee());denied=(c==FODDER and m in ('wrong_type','foreign_only') or c==SOUL and m in ('foreign_only','no_grave') or c==SURGE and m=='wrong_color' or c in (TOXIC,PREROGATIVE) and m=='wrong_color' or c==PRESENCE and m in ('wrong_color','foreign_only') or c==FLAMES and m=='foe_land')
  if c in (TOXIC,PREROGATIVE) and m=='wrong_color':fee=[sum(fee),0,0,0,0,0]
  self.fund(p,fee)
  if denied:
   if c==SURGE and m=='wrong_color':
    self.emit('observe_search_filters',value=1);self.emit('choose_target',ref='victim',player=p);self.emit('choose_zone',player=p,value=-1)
   self.emit('cast',ref='source',value=0);self.emit('assert_stack',value=0)
   if c==SURGE and m=='wrong_color':
    self.emit('assert_offered_count',value=1);self.emit('assert_offered_legal_card',index=self.rows['Counterspell']['csvid'],value=0);self.emit('assert_offered_selection_required',value=0)
   self.state();return
  if c==PYRE and m=='no_target':self.emit('choose_cancel_target',player=p);self.emit('cast',ref='source',value=0);self.emit('assert_stack',value=0);self.state();return
  self.inputs();self.emit('cast',ref='source',value=1);self.pools[p]=list(ZERO);self.move('source','pending');self.costs();self.emit('assert_stack',value=1);self.observe('source','in_hand',0);self.state()
  if c==TOXIC and m=='zero':return
  self.emit('announce_spell',ref='source');response=m in ('countered','fizzle','removed_dragon','power_changed') or c==PREROGATIVE and m in ('reveal','controlled','none','decline')
  if response:
   is_counter=m=='countered' or c==PREROGATIVE and m in ('reveal','controlled','none','decline');r='counter' if is_counter else 'growth' if m=='power_changed' else 'bounce';q=self.foe;self.fund(q,[0,0,2 if is_counter else 0 if r=='growth' else 1,1 if r=='growth' else 0,0,0])
   if not is_counter:self.emit('choose_target',ref='dragon' if m=='removed_dragon' else 'victim',player=q)
   self.emit('cast_response',ref=r,value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move(r,'graveyard')
   if m in ('fizzle','removed_dragon'):self.move('dragon' if m=='removed_dragon' else 'victim','hand')
   if m=='power_changed':self.pump['victim']=(3,3)
   if m in ('removed_dragon','power_changed') or c==PREROGATIVE and self.has_dragon:self.effects()
  else:self.resolution_choices();self.finish();self.effects()
  self.move('source','graveyard');self.emit('assert_stack',value=0);self.state()
  if m=='expiry':
   for q in (0,1):self.fund(q,ZERO)
   self.emit('advance_turn');self.current=1-self.current;self.pump.clear();self.damage.clear();self.state()
  if c==SOUL and m=='hexmage':
   self.witness('hexmage',permanent=True);self.emit('choose_target',ref='returned',player=p);self.emit('activate',ref='hexmage',value=1);self.finish();self.move('hexmage','graveyard');self.pump.pop('returned');self.p2=False;self.state()
  if c==SURGE and m=='trample':self.trample()
 def mature(self):
  for _ in range(2):
   for q in (0,1):self.fund(q,ZERO)
   self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current)
  self.emit('turn',player=self.owner)
 def trample(self):
  p=self.owner;self.emit('begin_attackers');self.emit('attack',ref='victim',value=1);self.tapped['victim']=True;self.emit('finish_attackers');self.finish();self.emit('begin_blockers');self.emit('block',ref='blocker',other='victim',value=1);self.emit('advance_combat')
  self.emit('combat_damage');self.finish();self.emit('end_combat');self.move('blocker','graveyard');self.damage['victim']=1;self.life[self.foe]-=2;self.state()
 def run(self):
  self.begin();c,m,p=self.csvid,self.mode,self.owner
  if c==SURGE and m=='trample':self.mature()
  if c==FLAMES and m=='tapped':
   q=self.foe;self.fund(q,[1,0,0,0,0,0]);self.emit('choose_target',ref='land',player=q);self.emit('activate',ref='icy',value=1);self.pools[q]=list(ZERO);self.tapped['icy']=True;self.finish();self.tapped['land']=True
  self.play()
  if m==MODES[c][0] and p==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,variant,rows,oracle):
 m,p=variant.rsplit('_',1);b=(Board if cid in PILOT_IDS else FollowerBoard)(cid,name,m,int(p),rows,oracle);b.run();return b
