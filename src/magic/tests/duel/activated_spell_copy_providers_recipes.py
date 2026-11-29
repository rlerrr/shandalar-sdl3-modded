"""Sparse real paid permanent-provider spell-copy controls."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as CopyBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='activated_spell_copy_providers';PREFIX='ActivatedSpellCopyProvidersRecipe';SEED=9027
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
GUILD,SHEEN,DUAL,CHARLATAN,TRACER=8078,9825,12358,13483,9432
CONTROLS={GUILD:'instant_0',SHEEN:'targeted_you_0',DUAL:'host_copy_0',CHARLATAN:'own_spell_0',TRACER:'two_wizards_0'}
GAPS={c:[
 'One actual paid positive provider control only; broad whole-Oracle matrix waits native calibration. Both wallets explicitly cleared and source/parent/activation costs independent. Pending spell stack1 before action, pending ability stack2, final stack0.',
 'Existing activate_response supplies actual original spell context. Native auto-bound parent has no queued stack-target selection. Real copied Shock player target is queued only after paid action; no transient-copy reference, fabricated effect, damage carrier or assumed AI strategy.',
 'Whole primary Oracle is pinned. Further printed type/controller/fee/target-loss/removal/replay boundaries and actor1 chooser paths await measured controls. No generic raw availability predicates are enrolled as rules tests.'
 ] for c in CONTROLS}
GAPS[GUILD]+=['Real sourceRR is the single funded hybrid option; activation2U copies own Instant Shock. Sorcery2R, exactMV2/above2/foreign target and hybrid alternatives await matrix; initial source is genuinely fresh and no tap symbol is imposed.']
GAPS[SHEEN]+=['Real source1UU and activation1UU are single-funded hybrid vectors with no guessed menu. Original Shock belongs to opponent and targets source controller; copy belongs to source controller and retargets original caster. Full mana/life/physical owner receipts, no transient color observer.']
GAPS[DUAL]+=['Host is actually paid1G and aged by two legitimate turn advances before paid1R Aura attachment. Actual Aura callback executes native attached-host context; observe physical host tap/R spend/copy effect and source untapped. A direct attachment-pointer/UI authorization observer is unavailable and unclaimed. Printed enchant ANY creature remains intact; native own-only admission and cross-controller clauses await matrix/capture rather than preclassified Known.']
GAPS[CHARLATAN]+=['Source actually pays2U and ages through two real turn advances before2U/T. This first own-parent control has identical source and parent controller; opposing-parent copy-controller distinction is a required later matrix boundary, not silently substituted.']
GAPS[TRACER]+=['Both real Wizards are genuinely paid this turn (Sigil1UU,FugitiveU). The non-tap-symbol cost can tap freshly cast Wizards. Queue exactly two distinct Wizard cost picks, then the real copied target. Full printed Instant/Sorcery restriction and enemy/tapped/non-Wizard exclusions remain matrix obligations; no single witness is paid twice.']

class Board(CopyBoard):
 def build(self):
  p,q=self.owner,self.foe
  self.add('parent','Shock',q if self.csvid==SHEEN else p,'hand')
  if self.csvid==DUAL:self.add('host','Grizzly Bears',p,'hand')
  if self.csvid==TRACER:self.add('wizard','Fugitive Wizard',p,'hand')
  for seat,names in ((p,('Plains','Island','Forest','Mountain')),(q,('Mountain','Forest','Island','Plains'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  if r=='source' and self.csvid==GUILD:return [0,0,0,0,2,0]
  if r=='source' and self.csvid==SHEEN:return [1,0,2,0,0,0]
  return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def fee(self):return [0,0,0,0,1,0] if self.csvid==DUAL else [1,0,1,0,0,0] if self.csvid==TRACER else [1,0,2,0,0,0] if self.csvid==SHEEN else [2,0,1,0,0,0]
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def enter_paid(self,r,targets=()):
  self.cast_paid(r,targets=targets);self.settle();self.move(r,'battlefield',self.objects[r]['player']);self.observe(r,'in_play',1);self.observe(r,'tapped',0);self.tapped[r]=0
  for stat in ('power','toughness'):
   if stat in self.oracle[self.objects[r]['name']]:self.observe(r,stat,int(self.oracle[self.objects[r]['name']][stat]))
 def mature(self,r):
  self.emit('advance_turn');self.current=self.foe;self.emit('advance_turn');self.current=self.owner;self.emit('refresh');self.emit('require_card',ref=r,prop='sick',value=0);self.observe(r,'tapped',0)
 def provider(self):
  if self.csvid==DUAL:self.enter_paid('host');self.observe('host','sick',1);self.mature('host')
  self.enter_paid('source',targets=('host',) if self.csvid==DUAL else ())
  if self.csvid==CHARLATAN:self.observe('source','sick',1);self.mature('source')
  if self.csvid==TRACER:self.enter_paid('wizard');self.observe('source','sick',1);self.observe('wizard','sick',1)
  self.done()
 def parent(self):
  target=self.owner if self.csvid==SHEEN else self.foe
  self.cast_paid('parent',player_target=target);self.emit('announce_spell',ref='parent');self.emit('assert_stack',value=1);self.state();self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=1)
 def action(self):
  p=self.owner;self.fund(p,self.fee())
  if self.csvid==TRACER:
   for r in ('source','wizard'):self.emit('choose_target',ref=r,player=p)
  self.emit('activate_response',ref='source',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=2);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  for r in (('host',) if self.csvid==DUAL else ('source',) if self.csvid==CHARLATAN else ('source','wizard') if self.csvid==TRACER else ()):
   self.tapped[r]=1;self.emit('require_card',ref=r,prop='tapped',value=1)
  if self.csvid!=CHARLATAN and self.csvid!=TRACER:self.observe('source','tapped',0)
  self.emit('choose_player',player=p,value=self.foe);self.settle(response=True)
  self.move('parent','graveyard');self.life[self.foe]-=2;self.life[self.owner if self.csvid==SHEEN else self.foe]-=2
  self.observe('source','in_play',1)
  for r,v in self.tapped.items():self.observe(r,'tapped',v)
  self.done()
 def run(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.provider();self.parent();self.action()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='paid_provider_pending_spell_copy_control')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal activated-copy provider required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit activated-copy control declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def operations(raw):
 for x in raw:
  if x[0]=='activate_response':yield dict(op=x[0],ref=x[1],value=x[5])
  else:yield from inherited_operations([x])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Disjoint meaningful pilot matrix; the original five control bodies/FULL stay literal.
from copy import deepcopy
_ControlBoard=Board
MODES={GUILD:('instant','sorcery','mv_two','above_mv','foreign','short_color','short_generic','hybrid_blue','hybrid_mixed','source_removed','replay'),
 SHEEN:('targeted_you','own_target','not_you','creature_target','untargeted','short_color','short_generic','hybrid_red','hybrid_mixed','replay'),
 DUAL:('host_copy','foreign','fresh_host','repeat_tapped','short_color','host_removed','source_removed','replay'),
 CHARLATAN:('own_spell','foreign','untargeted','foreign_draw','creature_parent','fresh_source','repeat_tapped','short_color','short_generic','copied_X','source_removed','victim_bounced','replay'),
 TRACER:('two_wizards','enemy_wizard','nonwizard','tapped_wizard','short_color','short_generic','source_removed','replay')}
MATRIX_GAPS={c:[
 'Complete five-provider matrix preserves five calibrated controls exactly; whole pinned Oracle and independent source/parent/activation costs stay correct. Both seats where actual offered paid actions are represented, no AI strategy assumption.',
 'Only real source/host/Wizard tap costs and actual spell parent are used. activate_response supplies original context; no extra stack-target chooser. Native Human0 paid priority response operates inside the original+ability two-deep window. No fake history, copied-object refs or arbitrary carriers.',
 'Negative action scenes queue no resolution-time copy choices and observe retained floating fee plus exact original effect. If an unexpected successful action pays a tap cost, its Oracle-correct fatal untapped guard limits claims to executed admission/cost prefix.',
 'Separate UI/controller authorization and arbitrary non-top spell selection remain unobserved. Correct whole Oracle is never normalized to native strategy or source bugs.'
 ] for c in MODES}
MATRIX_GAPS[GUILD]+=['Actual own Instant/Sorcery separate2U/2R fees, MV2 Lightning Strike and above2 Divination, opposing spell denied, fresh non-tap source, RR/UU/UR real hybrid source costs, exact short pools and paid source removal using untargeted Night Whisper. Larger-X spells cannot satisfy MV<=2; copiedX is represented by Charlatan real DisintegrateX1.']
MATRIX_GAPS[SHEEN]+=['Own/opposing spell targeting you copy positively; targeting another player/creature and untargeted original do not. Both source/activation hybrid vectors are independently paid, with correct copy controller and actual life/zone receipts. A source-removal scene with target-dependent copied chooser remains a separate protocol draft rather than manufactured unused-input known.']
MATRIX_GAPS[DUAL]+=['Host is paid and actually matures, or genuinely stays fresh for tap-symbol denial. Subsequent real second Shock tests tapped-host denial. Actual Naturalize(Aura) and Boomerang(host) are paid through native response, with untargeted Night Whisper copy showing independent paid-ability survival and physical owner movement. Printed enchant-any-creature opposing-host admission remains source-qualified prospective mismatch; direct conditional casting intent for a selector never offered by native own-only gate is held, not baselined through generic probe.']
MATRIX_GAPS[CHARLATAN]+=['Actual own/opposing Instant or legal-main Sorcery is copied by that spell controller, with untargeted opposing Divination drawing FOUR to its actual controller. Real source maturity/freshness, tap-repeat denial, short fees, permanent exclusion, paid source removal, strong bounced original target, real DisintegrateX1 and replay. Copied X preserves actual chosen1, independent1R original fee and free-copy effect.']
MATRIX_GAPS[TRACER]+=['Two distinct real paid fresh Wizards pay successful non-tap-symbol cost; initially enemy/non-Wizard/tapped sole other witness cannot pay. Independent1U short pools, paid source death with untargeted copied reward and replay. Native TYPE_SPELL target definition is broader than Oracle; a wrong-type activation would ask two cost selectors after erroneous admission, whereas a correct denial offers neither. No conditional pre-activation admission observer exists, so its original wrong-type intent stays an explicit unexecuted protocol hold, not guessed selectors or a predicted known.']

class PilotBoard(_ControlBoard):
 def replace(self,r,name=None,player=None,zone=None):
  o=self.objects[r];o.update(name=o['name'] if name is None else name,player=o['player'] if player is None else player,zone=o['zone'] if zone is None else zone);self.owners[r]=o['player']
  self.setup=[(ref,o['player'],ZONES[o['zone']],self.rows[o['name']]['csvid'],flags) if ref==r else (ref,p,z,i,flags) for ref,p,z,i,flags in self.setup]
 def build(self):
  super().build();c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  n='Lava Spike' if c==GUILD and k=='sorcery' else 'Lightning Strike' if k=='mv_two' else 'Night\'s Whisper' if k in ('source_removed','host_removed') else 'Disintegrate' if k=='copied_X' else 'Divination' if k in ('untargeted','foreign_draw','above_mv') else 'Grizzly Bears' if k=='creature_parent' else 'Shock'
  caster=q if k in ('foreign','foreign_draw') or c==SHEEN and k!='own_target' else p
  self.replace('parent',n,caster)
  if k=='repeat_tapped':self.add('second','Shock',p,'hand')
  if k in ('victim_bounced','creature_target'):self.add('victim','Grizzly Bears',q,'battlefield')
  if k in ('source_removed','host_removed','victim_bounced'):
   n='Naturalize' if c==DUAL and k=='source_removed' else 'Boomerang' if k in ('host_removed','victim_bounced') else 'Murder';self.add('answer',n,0,'hand')
  if c==TRACER and k in ('enemy_wizard','nonwizard','tapped_wizard'):
   self.replace('wizard','Grizzly Bears' if k=='nonwizard' else 'Fugitive Wizard',q if k=='enemy_wizard' else p,'battlefield')
   if k=='tapped_wizard':self.tapped['wizard']=1
 def cost(self,r):
  if r=='source' and self.csvid==GUILD:
   return [0,0,2,0,0,0] if self.mode=='hybrid_blue' else [0,0,1,0,1,0] if self.mode=='hybrid_mixed' else [0,0,0,0,2,0]
  if r=='source' and self.csvid==SHEEN:
   return [1,0,0,0,2,0] if self.mode=='hybrid_red' else [1,0,1,0,1,0] if self.mode=='hybrid_mixed' else [1,0,2,0,0,0]
  if self.objects[r]['name']=='Disintegrate':return [1,0,0,0,1,0]
  return super().cost(r)
 def fee(self):
  if self.csvid==GUILD:return [2,0,0,0,1,0] if 'Sorcery' in self.oracle[self.objects['parent']['name']]['type_line'] else [2,0,1,0,0,0]
  if self.csvid==SHEEN:return self.cost('source')
  return super().fee()
 def cast_paid(self,r,**kw):
  if self.objects[r]['name']=='Disintegrate':self.emit('choose_x',player=self.objects[r]['player'],value=1)
  super().cast_paid(r,**kw)
 def provider(self):
  c,k=self.csvid,self.mode
  if c==DUAL:
   self.enter_paid('host');self.observe('host','sick',1)
   if k!='fresh_host':self.mature('host')
  self.enter_paid('source',targets=('host',) if c==DUAL else ())
  if c==CHARLATAN:
   self.observe('source','sick',1)
   if k!='fresh_source':self.mature('source')
  if c==TRACER:
   if self.objects['wizard']['zone']=='hand':self.enter_paid('wizard');self.observe('wizard','sick',1)
   else:self.observe('wizard','tapped',int(k=='tapped_wizard'))
   self.observe('source','sick',1)
  self.done()
 def parent_pending(self,r='parent'):
  o=self.objects[r];c,k=self.csvid,self.mode;n=o['name'];target=self.owner if c==SHEEN and k not in ('not_you','creature_target') or k=='foreign' else self.foe
  if n=='Divination' and o['player']!=self.current:
   self.emit('advance_turn');self.current=o['player'];self.emit('refresh')
  targets=('victim',) if k in ('victim_bounced','creature_target') else ()
  player_target=None if targets or n in ('Divination','Night\'s Whisper','Grizzly Bears') else target
  self.cast_paid(r,targets=targets,player_target=player_target);self.emit('announce_spell',ref=r);self.emit('assert_stack',value=1);self.state();self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=1)
 def denied(self):
  c,k=self.csvid,self.mode
  return k in ('short_color','short_generic','fresh_host','fresh_source','enemy_wizard','nonwizard','tapped_wizard','creature_parent') or c==GUILD and k in ('foreign','above_mv') or c==DUAL and k=='foreign' or c==SHEEN and k in ('not_you','creature_target','untargeted')
 def effects(self,r='parent',copies=1):
  o=self.objects[r];n=o['name'];p,q,k,c=self.owner,self.foe,self.mode,self.csvid
  if n in ('Divination','Night\'s Whisper'):
   self.draw(o['player'],2*(copies+1))
   if n=='Night\'s Whisper':self.life[o['player']]-=2*(copies+1)
  elif n=='Grizzly Bears':
   self.move(r,'battlefield',o['player']);self.observe(r,'in_play',1);self.observe(r,'sick',1);self.observe(r,'power',2);self.observe(r,'toughness',2);return
  elif k=='victim_bounced':self.life[q]-=2*copies
  elif k=='creature_target':self.move('victim','graveyard');self.observe('victim','in_play',0)
  else:
   amount=1 if n=='Disintegrate' else 3 if n in ('Lava Spike','Lightning Strike') else 2
   self.life[p if c==SHEEN and k!='not_you' or k=='foreign' else q]-=amount
   if copies:self.life[p if c==CHARLATAN and k=='foreign' else q]-=amount*copies
  self.move(r,'graveyard')
 def deny_action(self,r='parent',repeat=False):
  p=self.owner;pool=self.fee()
  if self.mode=='short_color':pool=[sum(pool),0,0,0,0,0]
  if self.mode=='short_generic':pool[0]-=1
  self.fund(p,pool);self.wallet[p]=list(pool);self.emit('activate_response',ref='source',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p,pool);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if self.csvid==DUAL and not repeat:self.emit('require_card',ref='host',prop='tapped',value=0)
  if self.csvid==CHARLATAN and not repeat:self.emit('require_card',ref='source',prop='tapped',value=0)
  self.settle();self.effects(r,copies=0);self.done()
 def positive_action(self):
  p,c,k=self.owner,self.csvid,self.mode;self.fund(p,self.fee())
  if c==TRACER:
   for r in ('source','wizard'):self.emit('choose_target',ref=r,player=p)
  self.emit('activate_response',ref='source',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=2);self.mana('assert_mana',p);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  for r in (('host',) if c==DUAL else ('source',) if c==CHARLATAN else ('source','wizard') if c==TRACER else ()):
   self.tapped[r]=1;self.emit('require_card',ref=r,prop='tapped',value=1)
  if c not in (CHARLATAN,TRACER):self.observe('source','tapped',0)
  if 'answer' in self.objects:
   self.fund(0,self.cost('answer'));self.emit('choose_priority',ref='answer',player=0);self.emit('choose_target',ref='victim' if k=='victim_bounced' else 'host' if k=='host_removed' else 'source',player=0)
  n=self.objects['parent']['name']
  if n not in ('Divination','Night\'s Whisper'):
   chooser=self.objects['parent']['player'] if c==CHARLATAN else p;self.emit('choose_player',player=chooser,value=p if c==CHARLATAN and k=='foreign' else self.foe)
  self.settle(response=True)
  if 'answer' in self.objects:
   self.wallet[0]=list(ZERO);self.mana('assert_mana',0);self.move('answer','graveyard')
   if k=='source_removed':self.move('source','graveyard');self.observe('source','in_play',0)
   else:
    r='victim' if k=='victim_bounced' else 'host';self.move(r,'hand');self.emit('bind_hand',ref=r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid']);self.observe(r,'in_hand',1)
    if k=='host_removed':self.move('source','graveyard');self.observe('source','in_play',0)
  self.effects();self.done()
 def scene(self):
  self.provider();self.parent_pending()
  if self.denied():self.deny_action();return
  self.positive_action()
  if self.mode=='repeat_tapped':self.parent_pending('second');self.deny_action('second',repeat=True)
 def run(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()

def Board(c,name,k,p,*a,**kw):return (_ControlBoard if f'{k}_{p}'==CONTROLS[c] else PilotBoard)(c,name,k,p,*a,**kw)
def variants(s):return [k+'_'+str(p) for p in (0,1) for k in MODES[s['csvid']]]
_control_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_control_expand(name,c,d,s,selected,rows,oracle)
 for case in out:
  if case['_recipe']['variant']!=CONTROLS[c]:case['_recipe']['untested_components']=MATRIX_GAPS[c]
 return out
