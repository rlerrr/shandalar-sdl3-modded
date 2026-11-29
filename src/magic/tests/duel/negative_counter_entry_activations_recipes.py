"""Whole pinned life-gain riders with real paid source and event spells."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='negative_counter_entry_activations';PREFIX='NegativeCounterEntryActivationsRecipe';SEED=9042
PROFILE=Path(__file__).parent/'data/negative_counter_entry_activations_wave9_profiles.json'
IDS={11219:'global_minus',9495:'remove_target_minus',9557:'move_minus',9904:'destroy_permanent'}
INITIAL={11219:2,9495:2,9557:3,9904:1}
MODES=('paid_activate',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole life-gain creature required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in MODES for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole life-gain matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned life-gain source/witness '+n)
class Board(Ledger):
 def build(self):
  self.add('target','Hill Giant',self.foe,'battlefield');self.add('friendly','Hill Giant',self.owner,'battlefield');self.add('artifact','Spellbook',self.foe,'battlefield');self.minus={'source':INITIAL[self.csvid],'target':0,'friendly':0}
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def fee(self):return [3,0,0,0,0,0] if self.csvid==9495 else [0,1,0,0,0,0] if self.csvid==11219 else [0,0,0,1,0,0] if self.csvid==9904 else list(ZERO)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def stats(self):
  for r in ('source','target','friendly'):
   if self.objects[r]['zone']!='battlefield':self.observe(r,'in_play',0);continue
   o=self.oracle[self.objects[r]['name']];self.observe(r,'in_play',1);self.emit('assert_counter',r,prop='minus1',value=self.minus[r]);self.observe(r,'power',int(o['power'])-self.minus[r]);self.observe(r,'toughness',int(o['toughness'])-self.minus[r]);self.observe(r,'tapped',self.tapped[r])
 def next_turn(self):
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['player']==self.current and o['zone']=='battlefield':self.tapped[r]=0
 def run(self):
  p,c=self.owner,self.csvid;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.stats();self.done()
  if c==9495:self.next_turn();self.next_turn();self.observe('source','sick',0);self.stats();self.done()
  self.fund(p,self.fee())
  if c!=11219:self.emit('choose_target','source' if c==9495 else 'artifact' if c==9904 else 'target',player=p)
  self.emit('activate','source',value=1);self.wallet[p]=list(ZERO);self.stack=1
  if c==9495:self.tapped['source']=1
  else:self.minus['source']-=1
  self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.stats();self.emit('assert_choices_consumed');self.settle()
  if c==9495:self.minus['source']-=1
  elif c==11219:
   for r in ('target','friendly'):self.minus[r]+=1
  elif c==9557:self.minus['target']+=1
  else:self.move('artifact','graveyard')
  self.stats();self.done()
def operations(raw):
 for s in raw:
  if s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Real paid source enters with the printed -1/-1 counters. Chainbreaker waits for a real later untap and pays3/T; its counter removal is the resolution effect, not an activation cost. The other sources remove a source counter as cost and remain untapped, paying the exact B/G where required. Real stack receipts distinguish costs from target/global counter effects or artifact destruction; exact source and both-controller creature P/T, mana, owner zones and libraries are independent.'],untested_components=['Pilot only; counterless/self target legality, full depletion, Carnifex flying, target loss, source lifecycle and destruction alternatives must qualify before enrollment. No synthetic counter history.'])))
 return out


_PilotBoard=Board
COMMON=('entry','insufficient_cast','countered','removed','bounce_replay','tax','ability_countered','source_removed_pending')
EXTRA={11219:('deplete','insufficient_activation','flying','tapped_activate','shrouded_other'),9495:('fresh_denied','repeat','foreign_counter','counterless_target','insufficient_activation','target_lost'),9557:('deplete','own_target','self_target_illegal','probe_artifact','probe_shroud','target_lost'),9904:('deplete','enchantment_target','own_target','indestructible','probe_creature','insufficient_activation','target_lost')}
def variants(s):return [f'{k}_{p}' for k in ('paid_activate',)+COMMON+EXTRA[s['csvid']] for p in (0,1)]
class ExpandedBoard(_PilotBoard):
 def build(self):
  super().build();c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k in ('removed','source_removed_pending'):self.add('answer','Murder',p,'hand')
  if k=='bounce_replay':self.add('answer','Unsummon',p,'hand')
  if k=='tax':self.add('taxer','Suppression Field',p,'hand')
  if k=='ability_countered':self.add('answer','Voidslime',q,'hand')
  if k=='target_lost':self.add('answer','Boomerang' if c==9904 else 'Unsummon',q,'hand')
  if k=='shrouded_other':self.add('ward','Blastoderm',q,'battlefield');self.minus['ward']=0
  if c==9495 and k in ('foreign_counter','source_removed_pending'):self.add('wound','Virulent Wound',p,'hand')
  if c==9904 and k in ('enchantment_target','deplete'):self.add('enchantment','Fervor',q,'battlefield')
  if c==9904 and k=='own_target':self.add('ownartifact','Spellbook',p,'battlefield')
  if k=='indestructible':self.add('protected_artifact','Darksteel Relic',q,'battlefield')
  if k=='probe_shroud':self.add('illegal','Blastoderm',q,'battlefield');self.minus['illegal']=0
 def stats(self):
  for r in self.minus:
   if self.objects[r]['zone']!='battlefield':self.observe(r,'in_play',0);continue
   o=self.oracle[self.objects[r]['name']];self.observe(r,'in_play',1);self.emit('assert_counter',r,prop='minus1',value=self.minus[r]);self.observe(r,'power',int(o['power'])-self.minus[r]);self.observe(r,'toughness',int(o['toughness'])-self.minus[r]);self.observe(r,'tapped',self.tapped[r])
 def entry(self):
  self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.minus['source']=INITIAL[self.csvid];self.stats();self.done()
 def mature(self):
  self.next_turn();self.next_turn();self.observe('source','sick',0);self.stats();self.done()
 def target_ref(self):
  c,k=self.csvid,self.mode
  if c==9495:return 'target' if k in ('foreign_counter','source_removed_pending') else 'source'
  if c==9557:return 'friendly' if k=='own_target' else 'target'
  return {'enchantment_target':'enchantment','own_target':'ownartifact','indestructible':'protected_artifact'}.get(k,'artifact')
 def activate_one(self):
  p,c,k=self.owner,self.csvid,self.mode;fee=self.fee();fee[0]+=2 if k=='tax' else 0;self.fund(p,fee)
  target=self.target_ref()
  if c!=11219:self.emit('choose_target',target,player=p)
  self.emit('activate','source',value=1);self.wallet[p]=list(ZERO);self.stack=1
  if c==9495:self.tapped['source']=1
  else:self.minus['source']-=1
  self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.stats();self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if k in ('ability_countered','source_removed_pending','target_lost'):
   self.cast_paid('answer',targets=('source',) if k=='source_removed_pending' else (target,) if k=='target_lost' else ());self.settle();self.move('answer','graveyard')
   if k=='source_removed_pending':self.move('source','graveyard')
   if k=='target_lost':
    owner=self.owners[target];self.move(target,'hand');self.emit('bind_hand',target,player=owner,value=self.rows[self.objects[target]['name']]['csvid'],index=-1)
  else:self.settle()
  if k not in ('ability_countered','target_lost'):
   if c==9495:self.minus[target]-=1
   elif c==11219:
    for r in self.minus:
     if r!='source' and self.objects[r]['zone']=='battlefield':self.minus[r]+=1
   elif c==9557:self.minus[target]+=1
   elif k!='indestructible':self.move(target,'graveyard')
   for r in self.minus:
    if self.objects[r]['zone']=='battlefield' and self.minus[r]>=int(self.oracle[self.objects[r]['name']]['toughness']):self.move(r,'graveyard')
  self.stats();self.done()
 def run(self):
  p,c,k=self.owner,self.csvid,self.mode;self.current=p;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k=='insufficient_cast':
   fee=self.cost('source');fee[0]-=1;self.fund(p,fee);self.wallet[p]=fee;self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='countered':
   self.cast_paid('source');self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  self.entry()
  if k=='entry':return
  if k=='removed':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done();return
  if k=='bounce_replay':
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,value=c,index=-1);self.done();self.entry();return
  if k=='fresh_denied':
   self.wallet[p]=self.fee();self.fund(p,self.wallet[p]);self.emit('activate','source',value=0);self.stats();self.done();return
  if c==9495:self.mature()
  if c==9495 and k in ('foreign_counter','source_removed_pending'):
   self.cast_paid('wound',targets=('target',));self.settle();self.move('wound','graveyard');self.minus['target']=1;self.stats();self.done()
  if k=='tax':self.cast_paid('taxer');self.settle();self.move('taxer','battlefield');self.tapped['taxer']=0;self.done()
  if k=='insufficient_activation':
   fee=self.fee();color=next(i for i,n in enumerate(fee) if n);fee[color]-=1;self.fund(p,fee);self.wallet[p]=fee;self.emit('activate','source',value=0);self.stats();self.done();return
  if k in ('counterless_target','self_target_illegal','probe_artifact','probe_shroud','probe_creature'):
   self.wallet[p]=self.fee();self.fund(p,self.wallet[p]);target='target' if k in ('counterless_target','probe_creature') else 'source' if k=='self_target_illegal' else 'illegal' if k=='probe_shroud' else 'artifact';self.emit('probe_activation_target','source',target,value=int(k=='counterless_target'),index=-1);self.stats();self.done();return
  if k in ('flying','tapped_activate'):
   self.mature();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers')
   if k=='tapped_activate':self.activate_one()
   self.emit('begin_blockers');self.emit('block','target','source',value=0);self.emit('advance_combat');self.observe('source','blocked',0);self.emit('combat_damage');self.emit('resolve');self.emit('end_combat');self.life[self.foe]-=6-self.minus['source'];self.stats();self.done();return
  if k in ('deplete','repeat'):
   count=INITIAL[c]
   for i in range(count):
    if i and c==9495:self.mature()
    self.activate_one()
   if c!=9495:
    self.wallet[p]=self.fee();self.fund(p,self.wallet[p]);self.emit('activate','source',value=0);self.stats();self.done()
   return
  self.activate_one()
def Board(c,name,mode,owner,rows,oracle):return (_PilotBoard if mode=='paid_activate' else ExpandedBoard)(c,name,mode,owner,rows,oracle)
_Expanded=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_Expanded(name,c,d,s,selected,rows,oracle)
 for row in out:
  if not row['_recipe']['variant'].startswith('paid_activate_'):
   row['_recipe']['covered_clauses']=['Real paid source entry, lifecycle and countered source; exact activation fees, counter costs versus resolution effects and real tap/summoning restrictions. Full counter depletion, repeat Chainbreaker self-removal, actual Virulent Wound foreign-counter removal, printed Carnifex flying and a real tapped attack, non-targeted counters through printed shroud, owned/foreign artifact/enchantment and indestructible targets. Actual target definitions preserve correct counterless creature and another-creature rules without illegal inputs. Real paid ability countering, source removal and target bounce retain costs and independent outcomes. All mana, owner zones, library order, source/creature counters/P-T, stack and tap state remain independent.']
   row['_recipe']['untested_components']=['Matrix pending actual runtime. A fatal target-definition assertion stops on genuine admission bugs before unexecuted tails. Layered counter multipliers and source control transfer remain follow-up; no harness or unoffered-input error may be Known.']
 return out
