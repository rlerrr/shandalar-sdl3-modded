"""Actual Hideaway entry, linked exile and conditional paid free-play controls."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='hideaway_land_play_permissions';PREFIX='HideawayLandPlayPermissionsRecipe';SEED=9028
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
HOLLOW,BRIDGE,ISLE,KNOLL,HEIGHTS=9174,9215,9255,9267,9312
COLOR={HOLLOW:1,BRIDGE:3,ISLE:2,KNOLL:4,HEIGHTS:5}
CONTROLS={c:'free_creature_0' for c in COLOR}
GAPS={c:[
 'Sparse actual positive true-condition control only. Whole modern Hideaway4, separate tapped entry, printed mana and colored-pip/T free-play clauses remain pinned. First real land play is on active own main; no synthetic exiledby legacy, exile result, condition counter or event.',
 'Three actually offered ETB card choices select top Hill Giant and put identical Forest remainders on bottom. Identity/multiset/bottom facts are invariant under correct random ordering; a random distribution or face-down UI/privacy observer is unavailable and unclaimed. Actual native source-linked exiledby record alone authorizes later free play.',
 'Actual paid Unbender Tine2WU and its real0/T target-source ability untap the land after tapped entry; no phase rewrite, skipped draw assumption, fake untap or manual ready flag. Ready artifact tap and all costs are separate receipts. Source activation uses actual named Play the exiled card mode, printed colored pip/source tap, real linked-card selector and native free-cast helper; Hill Giant3/3 is rebound after new physical entry.',
 'Printed if-condition belongs to effect resolution, not an activation restriction. False/gained/lost-condition intentions remain explicit in proposal; native early menu gating/no-late-recheck is prospective only. Generic mana can_activate is not a Play-mode admission observer. No known classification, arbitrary AI choice or transient internal effect reference.'
 ] for c in COLOR}
GAPS[HOLLOW]+=['Both hands truly empty after ordinary source land play and actual ready artifact cast. No draw step occurs or is implicitly assumed; control remains on original legal main turn. Own/opposing nonempty hands and condition changes in response wait calibration.']
GAPS[BRIDGE]+=['Real own Craw Wurm6 plus two Grizzly Bears2 each have total power10, independently observed from pinned stats. Enemy/9-power cases and actual response-based threshold changes wait calibration.']
GAPS[ISLE]+=['Actual own library count3 after Hideaway is <=20, with independent opponent library4. Exact after-exile20/21 and opponent-only small-library boundaries wait calibration.']
GAPS[KNOLL]+=['Actual paid Lightning Bolt3 plus Shock2 plus Shock2 resolve and each life receipt passes; total opponent damage7 this turn, life13, with no injected trap/history or incidental carrier. Self/life-loss/6/next-turn conditions wait calibration.']
GAPS[HEIGHTS]+=['Three distinct real mature own Fugitive Wizards make actual legal simultaneous attacker declarations, unblocked combat deals3, then real end_combat reaches main2 before paid source activation. No write to private targets[3] or guessed extra-combat count.']

class Board(Ledger):
 def build(self):
  p,q=self.owner,self.foe;self.add('ready','Unbender Tine',p,'hand')
  for i,n in enumerate(('Hill Giant','Forest','Forest','Forest')):self.add('hidden' if i==0 else f'deck{i}',n,p,'library')
  for i,n in enumerate(('Mountain','Forest','Island','Plains')):self.add(f'foe_deck{i}',n,q,'library')
  if self.csvid==BRIDGE:
   for r,n in [('power6','Craw Wurm'),('power2a','Grizzly Bears'),('power2b','Grizzly Bears')]:self.add(r,n,p,'battlefield')
  if self.csvid==HEIGHTS:
   for i in range(3):self.add(f'attacker{i}','Fugitive Wizard',p,'battlefield')
  if self.csvid==KNOLL:
   for r,n in [('bolt','Lightning Bolt'),('shock0','Shock'),('shock1','Shock')]:self.add(r,n,p,'hand')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']];return list(ZERO) if not o['mana_cost'] else cost_from_oracle(o)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def enter(self):
  p=self.owner
  for _ in range(3):self.emit('choose_zone',player=p,value=0)
  self.emit('play_land',ref='source',value=1);self.move('source','battlefield',p);self.move('hidden','exile');self.settle();self.tapped['source']=1;self.emit('require_card',ref='source',prop='in_play',value=1);self.emit('require_card',ref='source',prop='tapped',value=1);self.done()
 def ready_source(self):
  self.cast_paid('ready');self.settle();self.move('ready','battlefield',self.owner);self.observe('ready','in_play',1);self.observe('ready','tapped',0);self.fund(self.owner,ZERO);self.emit('choose_target',ref='source',player=self.owner);self.emit('activate',ref='ready',value=1);self.emit('assert_stack',value=1);self.emit('require_card',ref='ready',prop='tapped',value=1);self.tapped['ready']=1;self.settle();self.tapped['source']=0;self.emit('require_card',ref='source',prop='tapped',value=0);self.mana('assert_mana',self.owner);self.done()
 def condition(self):
  p,q=self.owner,self.foe
  if self.csvid==HOLLOW:
   for seat in (p,q):self.emit('assert_zone',player=seat,zone=0,value=0)
  elif self.csvid==BRIDGE:
   for r,power,toughness in [('power6',6,4),('power2a',2,2),('power2b',2,2)]:self.observe(r,'in_play',1);self.observe(r,'power',power);self.observe(r,'toughness',toughness)
  elif self.csvid==ISLE:self.emit('assert_zone',player=p,zone=2,value=3);self.emit('assert_zone',player=q,zone=2,value=4)
  elif self.csvid==KNOLL:
   for r,amount in [('bolt',3),('shock0',2),('shock1',2)]:
    self.cast_paid(r,player_target=q);self.settle();self.move(r,'graveyard');self.life[q]-=amount;self.emit('assert_life',player=q,value=self.life[q]);self.done()
  elif self.csvid==HEIGHTS:
   self.emit('begin_attackers')
   for i in range(3):
    r=f'attacker{i}';self.observe(r,'sick',0);self.emit('attack',ref=r,value=1);self.observe(r,'attacking',1);self.tapped[r]=1
   self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=3;self.emit('assert_life',player=q,value=self.life[q]);self.done()
 def free_play(self):
  p=self.owner;pool=list(ZERO);pool[COLOR[self.csvid]]=1;self.fund(p,pool);self.emit('choose_activation_mode',ref='source',player=p,prop='Play the exiled card',color=COLOR[self.csvid],value=1);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('require_card',ref='source',prop='tapped',value=1);self.tapped['source']=1;self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  self.emit('choose_zone',player=p,value=0);self.settle();self.move('hidden','battlefield',p);self.emit('bind_permanent',ref='hidden',player=p,value=self.rows['Hill Giant']['csvid'],index=-1)
  for prop,value in [('csvid',self.rows['Hill Giant']['csvid']),('in_play',1),('power',3),('toughness',3),('sick',1),('tapped',0)]:self.observe('hidden',prop,value)
  self.observe('source','in_play',1);self.observe('source','tapped',1);self.observe('ready','tapped',1);self.done()
 def run(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.enter();self.ready_source();self.condition();self.free_play()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,mana_color=COLOR[c],whole_clauses=o['oracle_text'].splitlines(),model='actual_hideaway_link_paid_true_condition_free_play')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in COLOR or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal Hideaway land required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit Hideaway control declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def operations(raw):
 for x in raw:
  op,r,o,prop,p,v,z,i,c=x
  if op=='play_land':yield dict(op=op,ref=r,value=v)
  elif op=='choose_activation_mode':yield dict(op=op,ref=r,player=p,mode_label=prop,fallback_color=c,allow_auto_nonmana=bool(v))
  elif op=='require_activation_mode':yield dict(op=op,value=v)
  elif op=='advance_scheduled_turn':yield dict(op=op,value=v)
  elif op=='choose_exiled_card_or_notice':yield dict(op=op,player=p,value=v,zone_prompt=prop,empty_notice=o)
  else:yield from inherited_operations([x])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Complete supported matrix; the five captured control bodies/FULL are literal.
from copy import deepcopy
_ControlBoard=Board
HUMAN=('free_creature','free_spell','decline','mana','wrong_color_mana','short_library','empty','free_land','land_used','offturn','land_offturn','condition_false','source_lost','target_lost','replay')
AI_SAFE=('mana','wrong_color_mana','condition_false','empty','land_used','land_offturn')
MODES={c:{0:HUMAN+(('condition_gained',) if c!=HEIGHTS else ())+(('foreign_link',) if c==ISLE else ()),1:AI_SAFE} for c in CONTROLS}
MATRIX_GAPS={c:[
 'Whole modern Oracle and five measured BODY/FULL remain literal. Actual source land entry, native linked exile, explicit named mode, printed colored fee/T, real free spell/land and physical owner movement. Old random-order/privacy holds remain; no generic mana query is a Play-mode rules test.',
 'Condition false means legal paid activation followed by NO free play if still false. Correctly gained condition is checked on resolution. Native early menu gating may reject these legal actions; require_activation_mode1 is a fatal observed admission guard before any resolution choice is queued. Unexecuted response/effect tails remain Oracle intentions, never inferred outcomes.',
 'The true-to-false response originals are retained OUT in held-intents: exiledby resolution uses info-only show_deck lacking zone_must_select. Current optional-zone(-5) cannot conditionally retire/consume that offer. No forced picker or no-play substitution certifies a late-check rule bug before a qualified observer. Historical damage/attack facts cannot normally be erased within a pending ability.',
 'Actor1 exiledby_choose returns autonomous optional choice before show_deck, so mandatory free-card outcomes/declines remain held. Enrolled actor1 mana/no-effect/admission cases assert no arbitrary AI free-play strategy; ETB selections use actual scripted source selectors.',
 'Actual Walking Atlas put-from-hand handles new free-land/offturn worlds without a fake phase change or skipped draw assumption. Normal land-play controls remain unchanged. Paid Tine untaps source on own main; offturn has a genuine ready fixture Tine/Atlas and real instant-speed abilities.',
 'Actual source removal uses ready Human0 Dwarven Blastminer2R/T and real nonbasic target. Target-loss free Shock uses own actual Phyrexian Ghoul sacrifice cost AFTER the free-card selector and initial target choice, so no early-priority confusion or pending-damage inference. No synthetic legacy/history or direct permission-bypassing exile cast.'
 ] for c in CONTROLS}
MATRIX_GAPS[HOLLOW]+=['False/gained has one real own Forest in hand. Correct gained response uses actual Putrid Imp discard of that sole card; no assumed AI discard. Both hands are directly checked before/after. Foreign-owner link is exercised by the shared Shelldock case, no claim all five independent sibling outcomes.']
MATRIX_GAPS[BRIDGE]+=['Actual own power9 versus10, and9->12 via native paid Giant GrowthG/+3 response. Response helper power is included; other helpers may make positive totals greater than10, never claimed exactly10 by a private counter.']
MATRIX_GAPS[ISLE]+=['False/gained starts own22 before exile ->21 after, opponent21; real Millstone2/T response mills two to reach19. Foreign-owner real Shelldock entry by player1, paid Confiscate by player0 and rebind precede human-controlled linked play; actual Avatar of Woe destruction afterward checks original creature-owner grave if reached.']
MATRIX_GAPS[KNOLL]+=['False/gained actual paid Bolt3+Lightning Strike3 give6, gained real Prodigal Sorcerer0/T response adds1. Positive actual Bolt3+Shock2+Shock2 give7. Life loss is not damage, no trap/history injection; true historical damage cannot be undone by lifegain.']
MATRIX_GAPS[HEIGHTS]+=['False uses two distinct actual attackers; positives use three. Offturn owner did not attack that turn, so effect must do nothing despite legal activation. Gaining/losing an irreversible attacked-this-turn fact during a pending ordinary ability is not fabricated with a phase rewrite or extra private counter.']

class PilotBoard(_ControlBoard):
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.origin=1 if k=='foreign_link' else p;self.atlas=k in ('free_land','offturn','land_offturn');self.offturn=k in ('offturn','land_offturn');self.hidden_name='Forest' if k in ('free_land','land_used','land_offturn') else 'Shock' if k in ('free_spell','target_lost') else 'Hill Giant'
  if k=='foreign_link':
   self.objects['source']['player']=1;self.owners['source']=1;self.setup=[(r,1,z,i,f) if r=='source' else (r,pl,z,i,f) for r,pl,z,i,f in self.setup]
  self.add('ready','Unbender Tine',p,'battlefield' if self.offturn else 'hand')
  count=0 if k=='empty' else 1 if k=='short_library' else 22 if c==ISLE and k in ('condition_false','condition_gained') else 4
  for i in range(count):self.add('hidden' if i==0 else f'deck{i}',self.hidden_name if i==0 else 'Forest',self.origin,'library')
  for i in range(21 if c==ISLE and k in ('condition_false','condition_gained') else 4):self.add(f'foe_deck{i}',('Mountain','Forest','Island','Plains')[i%4],1-self.origin,'library')
  if c==BRIDGE:
   ps=[('power6','Craw Wurm'),('power3','Centaur Courser')] if k=='condition_false' else [('power6','Craw Wurm'),('power3','Centaur Courser')] if k=='condition_gained' else [('power6','Craw Wurm'),('power2a','Grizzly Bears'),('power2b','Grizzly Bears')]
   for r,n in ps:self.add(r,n,p,'battlefield')
  if c==HEIGHTS:
   for i in range(2 if k=='condition_false' else 3):self.add(f'attacker{i}','Fugitive Wizard',p,'battlefield')
  if c==KNOLL:
   for r,n in ([('bolt','Lightning Bolt'),('strike','Lightning Strike')] if k in ('condition_false','condition_gained') else [('bolt','Lightning Bolt'),('shock0','Shock'),('shock1','Shock')]):self.add(r,n,p,'hand')
  if self.atlas:self.add('atlas','Walking Atlas',p,'battlefield')
  if k=='free_land' and c!=HOLLOW:self.add('probe_land','Forest',p,'hand')
  if k=='condition_false' and c==HOLLOW or k=='condition_gained' and c==HOLLOW:self.add('extra','Forest',p,'hand')
  if k=='condition_gained':self.add('change','Giant Growth' if c==BRIDGE else 'Putrid Imp' if c==HOLLOW else 'Millstone' if c==ISLE else 'Prodigal Sorcerer',0,'hand' if c==BRIDGE else 'battlefield')
  if k=='source_lost':self.add('response','Dwarven Blastminer',0,'battlefield')
  if k=='target_lost':self.add('response','Phyrexian Ghoul',0,'battlefield');self.add('victim','Fugitive Wizard',0,'battlefield')
  if k=='foreign_link':self.add('takeover','Confiscate',0,'hand');self.add('owner_kill','Avatar of Woe',0,'battlefield')
 def entry_choices(self):
  count=len(self.library[self.origin]);n=min(4,count)
  if n:self.emit('choose_zone',player=self.origin,value=0)
  for _ in range(max(0,n-2)):self.emit('choose_zone',player=self.origin,value=0)
 def enter(self):
  p=self.origin
  if self.atlas:
   self.fund(self.owner,ZERO);self.emit('activate',ref='atlas',value=1);self.emit('require_card',ref='atlas',prop='tapped',value=1);self.tapped['atlas']=1;self.emit('assert_stack',value=1);self.emit('choose_zone_card',player=self.owner,value=self.csvid);self.entry_choices();self.settle()
  else:self.entry_choices();self.emit('play_land',ref='source',value=1);self.settle()
  self.move('source','battlefield',p)
  if 'hidden' in self.objects:self.move('hidden','exile')
  self.tapped['source']=1;self.emit('require_card',ref='source',prop='tapped',value=1);self.done()
 def ready_source(self):
  if self.mode=='foreign_link':
   self.emit('advance_scheduled_turn',value=0);self.current=0;self.cast_paid('takeover',targets=('source',));self.settle();self.move('takeover','battlefield',0);self.move('source','battlefield',0);self.emit('bind_permanent',ref='source',player=0,value=self.csvid,index=-1);self.emit('require_card',ref='source',prop='in_play',value=1);self.emit('require_card',ref='source',prop='tapped',value=1)
  if self.objects['ready']['zone']=='hand':self.cast_paid('ready');self.settle();self.move('ready','battlefield',self.owner)
  self.fund(self.owner,ZERO);self.emit('choose_target',ref='source',player=self.owner);self.emit('activate',ref='ready',value=1);self.emit('require_card',ref='ready',prop='tapped',value=1);self.tapped['ready']=1;self.settle();self.tapped['source']=0;self.emit('require_card',ref='source',prop='tapped',value=0);self.done()
 def condition(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode
  if c==HOLLOW:
   for seat in (p,q):self.emit('assert_zone',player=seat,zone=0,value=sum(o['zone']=='hand' and o['player']==seat for o in self.objects.values()))
  elif c==BRIDGE:
   for r in ('power6','power3','power2a','power2b','change'):
    if r in self.objects and 'power' in self.oracle[self.objects[r]['name']]:
     for prop in ('power','toughness'):self.observe(r,prop,int(self.oracle[self.objects[r]['name']][prop]))
  elif c==ISLE:
   for seat in (0,1):self.emit('assert_zone',player=seat,zone=2,value=len(self.library[seat]))
  elif c==KNOLL:
   for r,amount in ([('bolt',3),('strike',3)] if 'strike' in self.objects else [('bolt',3),('shock0',2),('shock1',2)]):
    self.cast_paid(r,player_target=q);self.settle();self.move(r,'graveyard');self.life[q]-=amount;self.emit('assert_life',player=q,value=self.life[q]);self.done()
  elif c==HEIGHTS and not self.offturn:
   self.emit('begin_attackers')
   for r in (r for r in self.objects if r.startswith('attacker')):self.emit('attack',ref=r,value=1);self.observe(r,'attacking',1);self.tapped[r]=1
   self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=sum(r.startswith('attacker') for r in self.objects);self.emit('assert_life',player=q,value=self.life[q]);self.done()
 def response_plan(self):
  c,k,p=self.csvid,self.mode,self.owner
  if k=='source_lost':
   self.fund(0,[2,0,0,0,1,0]);self.emit('choose_priority',ref='response',player=0);self.emit('choose_target',ref='source',player=0)
  if k=='condition_gained':
   fee=[0,0,0,1,0,0] if c==BRIDGE else [2,0,0,0,0,0] if c==ISLE else list(ZERO);self.fund(0,fee);self.emit('choose_priority',ref='change',player=0)
   if c==HOLLOW:self.emit('choose_zone',player=0,value=0)
   if c==BRIDGE:self.emit('choose_target',ref='power3',player=0)
   if c==ISLE:self.emit('choose_player',player=0,value=0)
   if c==KNOLL:self.emit('choose_player',player=0,value=1)
 def response_effects(self):
  c,k=self.csvid,self.mode
  if k=='source_lost':self.move('source','graveyard');self.tapped['response']=1;self.wallet[0]=list(ZERO)
  if k=='condition_gained':
   self.wallet[0]=list(ZERO)
   if c==HOLLOW:self.move('extra','graveyard')
   elif c==BRIDGE:self.move('change','graveyard');self.observe('power3','power',6);self.observe('power3','toughness',6)
   elif c==ISLE:
    for r in self.library[0][:2]:self.move(r,'graveyard')
    self.tapped['change']=1
   elif c==KNOLL:self.life[1]-=1;self.tapped['change']=1
 def mana_action(self):
  p=self.owner;pool=list(ZERO);pool[0 if self.mode=='wrong_color_mana' else COLOR[self.csvid]]=1 if self.mode=='wrong_color_mana' else 2;self.fund(p,pool);self.emit('choose_activation_mode',ref='source',player=p,prop='Get mana',color=COLOR[self.csvid],value=0);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(pool);self.wallet[p][COLOR[self.csvid]]+=1;self.tapped['source']=1;self.emit('assert_stack',value=0);self.mana('assert_mana',p,self.wallet[p]);self.observe('source','tapped',1);self.done()
 def free_play(self):
  p,c,k=self.owner,self.csvid,self.mode;pool=list(ZERO);pool[COLOR[c]]=1;self.fund(p,pool);self.emit('choose_activation_mode',ref='source',player=p,prop='Play the exiled card',color=COLOR[c],value=1);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.emit('require_card',ref='source',prop='tapped',value=1);self.tapped['source']=1
  self.response_plan();no_card=k in ('empty','land_used','land_offturn','condition_false') or c==HEIGHTS and self.offturn
  if not no_card:
   if p==0:
    if k=='source_lost':self.emit('choose_exiled_card_or_notice',player=p,value=110,prop='Card cards exiled by '+self.name,other='No Card cards have been exiled by Air Elemental.')
    else:self.emit('choose_zone',player=p,value=-1 if k=='decline' else 0)
   if self.hidden_name=='Shock' and k!='decline':
    self.emit('choose_target',ref='victim',player=p) if k=='target_lost' else self.emit('choose_player',player=p,value=self.foe)
   if k=='target_lost':self.emit('choose_priority',ref='response',player=0);self.emit('choose_target',ref='victim',player=0)
  self.settle();self.response_effects()
  if k=='target_lost':self.move('victim','graveyard')
  if not no_card and k!='decline':
   self.move('hidden','graveyard' if self.hidden_name=='Shock' else 'battlefield',None if self.hidden_name=='Shock' else p)
   if self.hidden_name=='Shock':
    if k!='target_lost':self.life[self.foe]-=2
   else:
    self.state();self.emit('bind_permanent',ref='hidden',player=p,value=self.rows[self.hidden_name]['csvid'],index=-1);self.emit('require_card',ref='hidden',prop='in_play',value=1);self.observe('hidden','tapped',0)
    if self.hidden_name=='Hill Giant':self.observe('hidden','power',3);self.observe('hidden','toughness',3);self.observe('hidden','sick',1)
  if k=='free_land' and 'probe_land' in self.objects:self.emit('play_land',ref='probe_land',value=0);self.emit('require_card',ref='probe_land',prop='in_hand',value=1)
  if k=='foreign_link':
   self.fund(0,ZERO);self.emit('choose_target',ref='hidden',player=0);self.emit('activate',ref='owner_kill',value=1);self.emit('require_card',ref='owner_kill',prop='tapped',value=1);self.settle();self.move('hidden','graveyard');self.observe('hidden','in_play',0)
  self.done()
 def scene(self):
  self.enter();self.ready_source();self.condition()
  if self.mode in ('mana','wrong_color_mana'):self.mana_action()
  else:self.free_play()
 def run(self):
  first=1 if self.mode=='foreign_link' else self.foe if self.offturn else self.owner;self.current=first;self.emit('turn',player=first);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()

def Board(c,name,k,p,*a,**kw):return (_ControlBoard if f'{k}_{p}'==CONTROLS[c] else PilotBoard)(c,name,k,p,*a,**kw)
def variants(s):return [k+'_'+str(p) for p in (0,1) for k in MODES[s['csvid']][p]]
_control_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_control_expand(name,c,d,s,selected,rows,oracle)
 for case in out:
  if case['_recipe']['variant']!=CONTROLS[c]:case['_recipe']['untested_components']=MATRIX_GAPS[c]
 return out
