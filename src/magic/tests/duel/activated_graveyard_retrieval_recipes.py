"""Paid typed graveyard retrieval with actual ownership, costs and turn history."""
from functools import lru_cache
from pathlib import Path
import json
from upkeep_mandatory_payments_recipes import PaidBoard,ZONES,ZERO
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
RUIN,ADVOCATE,WISDOM,GUTTER=11787,5946,5579,19648
FAMILY='activated_graveyard_retrieval';PREFIX='ActivatedGraveyardRetrievalRecipe';SEED=9005
SOURCES={RUIN:'m12.c',ADVOCATE:'judgement.c',WISDOM:'odyssey.c',GUTTER:'ravnica_allegiance.c'}
MODES={RUIN:('mana','return_budget3','wrong_type_mana','return_exact2','short','empty'),
 ADVOCATE:('own','foe','fresh','own_grave_only','offturn'),
 WISDOM:('creature','shared_artifact','land','nonmatching','short','empty_hand','empty_grave'),
 GUTTER:('paid','offturn','short','wrong_color','no_loss','own_loss','next_turn_reset')}
HUMAN_ONLY={(RUIN,'return_exact2'),(RUIN,'short'),(RUIN,'empty')}
PROFILE=Path(__file__).with_name('data')/'activated_graveyard_retrieval_wave9_profiles.json'
GAPS={str(RUIN):['The automated callback has no value-mode dialog and uses a three-mana recycle readiness heuristic. Its successful return supplies3, spends the printed2 and retains1. Human0 independently covers exactly2, shortage and no target; no unoffered AI mode is forced or classified as a rules bug.'],
 str(ADVOCATE):['Both actual selected targets remain in their initial zones until resolution. Partial target invalidation during a pending response remains uncalibrated.'],
 str(WISDOM):['Creature, artifact/creature shared-type and Land positive conditions plus a legal nonmatching target are covered. Kindred/Battle-specific intersections are not in this pilot.'],
 str(GUTTER):['The actual graveyard proxy/menu and real opponent life-loss history are used. No trap or history flags are seeded. Activation timing retains source in its graveyard until resolution even if the production menu removes it early.']}
BEAR,GIANT,BOOK,FOREST,ISLAND,BOLT='Grizzly Bears','Hill Giant','Spellbook','Forest','Island','Lightning Bolt'

class Board(PaidBoard):
 def resolve(self):
  self.emit('resolve');self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=0)
 def state(self,pool=ZERO):self.emit('assert_unused_choices',value=0);super().state(pool)
 def play(self):
  self.emit('turn',player=self.owner)
  if self.csvid==RUIN:
   self.emit('play_land',ref='source',value=1);self.move('source','battlefield');self.observe('source','in_play',1);self.observe('source','tapped',0)
  else:self.begin_source();self.complete_source()
  self.state()
 def advance(self):
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current)
 def mature(self):self.advance();self.advance();self.emit('turn',player=self.owner)
 def paid_spell(self,ref,actor,*,target=None,recipient=None):
  self.fund(actor,self.cost(ref))
  if target is not None:self.emit('choose_target',ref=target,player=actor)
  if recipient is not None:self.emit('choose_player',player=actor,value=recipient)
  self.emit('cast',ref=ref,value=1);self.emit('assert_stack',value=1);self.mana('assert_mana',actor);self.resolve();self.move(ref,'graveyard')
 def choose_mode(self,label):self.emit('choose_activation_mode',ref='source',player=self.owner,prop=label,value=1)
 def require(self,value):self.emit('require_activation_mode',value=value)
 def pending(self):self.emit('assert_stack',value=1);self.emit('assert_unused_choices',value=0)
 def ruin(self):
  if self.mode!='empty':self.add('target',BEAR if self.mode=='wrong_type_mana' else BOOK,self.owner,'graveyard')
  self.add('foreign',BOOK,self.foe,'graveyard');self.play()
  if self.mode in ('mana','wrong_type_mana'):
   if self.owner==0:self.emit('choose_dialog',player=0,value=0)
   self.emit('activate',ref='source',value=1);self.observe('source','tapped',1);self.emit('assert_stack',value=0);self.state([1,0,0,0,0,0]);return
  pool=[1 if self.mode=='short' else 2 if self.mode=='return_exact2' else 3,0,0,0,0,0];self.fund(self.owner,pool)
  allowed=self.mode not in ('short','empty')
  self.emit('can_activate',ref='source',value=1)
  if self.owner==0:self.choose_mode('Recycle an artifact')
  if self.mode!='empty':self.emit('choose_zone_card',player=self.owner,value=self.rows[BOOK]['csvid'])
  if self.mode=='short':self.emit('choose_cancel_mana',player=self.owner) # native grave target selection precedes actual payment
  self.emit('activate',ref='source',value=int(allowed))
  if self.owner==0:self.require(int(allowed))
  if not allowed:self.emit('assert_stack',value=0);self.observe('source','tapped',0);self.state(pool);return
  self.move('source','graveyard');self.observe('source','in_play',0);pool[0]-=2;self.pending();self.state(pool)
  self.resolve();self.move('target','hand');self.emit('bind_hand_copy',ref='returned',player=self.owner,value=self.rows[BOOK]['csvid']);self.observe('returned','in_hand',1);self.state(pool)
 def advocate(self):
  self.add('recipient',BEAR,self.foe if self.mode=='foe' else self.owner,'battlefield');self.add('own_grave',ISLAND,self.owner,'graveyard')
  if self.mode!='own_grave_only':self.add('foreign',FOREST,self.foe,'graveyard')
  self.play()
  if self.mode!='fresh':self.mature()
  if self.mode=='offturn':self.advance()
  allowed=self.mode not in ('fresh','own_grave_only');self.emit('can_activate',ref='source',value=int(allowed))
  if not allowed:self.observe('source','tapped',0);self.state();return
  self.emit('choose_target',ref='recipient',player=self.owner);self.emit('choose_zone_card',player=self.owner,value=self.rows[FOREST]['csvid']);self.emit('activate',ref='source',value=1)
  self.observe('source','tapped',1);self.emit('assert_counter',ref='recipient',prop='plus1',value=0);self.pending();self.state()
  self.resolve();self.move('foreign','hand');self.emit('assert_counter',ref='recipient',prop='plus1',value=1);self.observe('recipient','power',3);self.observe('recipient','toughness',3);self.emit('can_activate',ref='source',value=0);self.state()
 def wisdom(self):
  cost=BEAR if self.mode=='creature' else 'Myr Retriever' if self.mode=='shared_artifact' else FOREST
  target=GIANT if self.mode in ('creature','nonmatching') else BOOK if self.mode=='shared_artifact' else ISLAND
  if self.mode!='empty_hand':self.add('exile_cost',cost,self.owner,'hand')
  if self.mode!='empty_grave':self.add('target',target,self.owner,'graveyard')
  self.add('foreign',target,self.foe,'graveyard');self.play();pool=[1 if self.mode=='short' else 2,0,0,0,0,0];self.fund(self.owner,pool)
  allowed=self.mode not in ('short','empty_hand','empty_grave');self.emit('can_activate',ref='source',value=int(allowed))
  if not allowed:self.state(pool);return
  self.emit('choose_zone_card',player=self.owner,value=self.rows[cost]['csvid']);self.emit('choose_zone_card',player=self.owner,value=self.rows[target]['csvid']);self.emit('activate',ref='source',value=1)
  self.move('exile_cost','exile');self.pending();self.state();self.resolve()
  if self.mode!='nonmatching':self.move('target','hand')
  self.state()
 def gutter(self):
  self.add('kill',BOLT,self.foe,'hand');self.add('history',BOLT,self.owner,'hand');self.play();self.observe('source','tapped',1)
  self.paid_spell('kill',self.foe,target='source');self.move('source','graveyard');self.state();self.emit('prepare_graveyard_abilities')
  if self.mode=='offturn':self.advance()
  if self.mode!='no_loss':
   recipient=self.owner if self.mode=='own_loss' else self.foe
   self.paid_spell('history',self.owner,recipient=recipient);self.life[recipient]-=3;self.state()
  if self.mode=='next_turn_reset':self.mature()
  pool=[0,1,0,0,0,0] if self.mode=='short' else [1,0,1,0,0,0] if self.mode=='wrong_color' else [1,1,0,0,0,0]
  self.fund(self.owner,pool);allowed=self.mode=='paid';self.emit('can_activate_graveyard',ref='source',value=int(allowed))
  if allowed:self.emit('choose_dialog',player=self.owner,value=1)
  self.emit('activate_graveyard',ref='source',value=int(allowed))
  if not allowed:self.emit('assert_stack',value=0);self.state(pool);return
  self.pending();self.state();self.resolve();self.move('source','hand');self.emit('bind_hand_copy',ref='source',player=self.owner,value=self.csvid);self.observe('source','in_hand',1);self.state()
  self.fund(self.owner,self.cost('source'));self.emit('cast',ref='source',value=1);self.mana('assert_mana',self.owner);self.resolve();self.move('source','battlefield');self.inspect_source();self.observe('source','tapped',1);self.state()
 def run(self):
  self.current=self.owner
  for p in (0,1):self.mana('set_mana',p)
  self.emit('present_ai_dialogs',value=1)
  {RUIN:self.ruin,ADVOCATE:self.advocate,WISDOM:self.wisdom,GUTTER:self.gutter}[self.csvid]()
  if self.mode==MODES[self.csvid][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,csvid):
 pin=profiles()['sources'].get(record.get('name',''))
 if csvid not in SOURCES or not pin or pin['registry']['csvid']!=csvid or not exact(record,pin['oracle']):raise ValueError('complete pinned graveyard retrieval card required')
 return dict(csvid=csvid,printed_cost=None if 'Land' in record['type_line'] else cost_from_oracle(record),ability=record['oracle_text'],keywords=record.get('keywords',[]))
def variants(shape):return [mode+'_'+str(seat) for mode in MODES[shape['csvid']] for seat in (0,1) if not(seat==1 and (shape['csvid'],mode) in HUMAN_ONLY)]
def require_variants(shape,chosen):
 if not exact(chosen,variants(shape)):raise ValueError('complete retrieval variants required')
def spec(declaration,record):
 pin=profiles()['sources'].get(record.get('name','')) if record else None
 if not pin:raise ValueError('pinned source required')
 shape=classify(record,pin['registry']['csvid'])
 if declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2 or not exact(shape,declaration.get('params')) or declaration.get('oracle_text')!=record['oracle_text']:raise ValueError('exact version2 retrieval recipe required')
 require_variants(shape,declaration.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 pins=profiles()
 if set(pins)!={'sources','witnesses','runtime_effects'} or set(SOURCES)!={p['registry']['csvid'] for p in pins['sources'].values()}:raise ValueError('complete retrieval pins required')
 for name,pin in (pins['sources']|pins['witnesses']).items():
  if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']) or pin['registry']['kind']!='card' or oracle[name]['layout']!='normal':raise ValueError('retrieval source/witness changed: '+name)
  if name in pins['sources']:classify(oracle[name],pin['registry']['csvid'])
 from generate_cases import registry
 registered={r['csvid']:r for r in registry()}
 for pin in pins['runtime_effects'].values():
  if pin['registry']['kind']!='internal' or not exact(registered.get(pin['registry']['csvid']),pin['registry']):raise ValueError('actual Nissa emblem identity changed')
def trial(csvid,name,variant,rows,oracle):
 mode,seat=variant.rsplit('_',1);b=(Board if csvid in PILOTS else FollowerBoard)(csvid,name,mode,int(seat),rows,oracle);b.run();return b


def setup_record(row, zone_names, names):
    ref, player, zone, csvid, state = row
    entry = dict(ref=ref, player=player, zone=zone_names[zone], name=names[csvid])
    if state:
        assert state == 16
        entry['state'] = ['opponent_owned']
    return entry


def action(row, zone_names):
    op, ref, other, prop, player, value, zone, index, color = row
    entry = dict(op=op)
    if ref:
        entry['ref'] = ref
    if other:
        entry['other'] = other
    if prop:
        entry['property'] = prop
    if op in {'untap_step', 'upkeep_step', 'draw_step'}:
        return dict(op=op, player=player)
    if op == 'choose_mana_source':
        return dict(op=op, ref=ref)
    if op == 'choose_trigger_source':
        return dict(op=op, ref=ref, player=player)
    if op == 'assert_shuffle_count':
        return dict(op=op, player=player, value=value)
    if op in ('begin_required_attackers',):
        return dict(op=op)
    if op in ('can_finish_attackers','require_activation_mode'):
        return dict(op=op,value=value)
    if op=='play_land':
        return dict(op=op,ref=ref,value=value)
    if op=='bind_internal_effect':
        return dict(op=op,ref=ref,player=player,value=value)
    if op in ('can_play_exiled','play_exiled'):
        return dict(op=op,player=player,index=index,value=value,owner=zone-1)
    if op=='choose_done_target':
        return dict(op=op,player=player)
    if op=='assert_counter':
        return dict(op=op,ref=ref,counter_kind=prop,value=value)
    if op=='choose_activation_mode':
        return dict(op=op,ref=ref,player=player,mode_label=prop,fallback_color=color,allow_auto_nonmana=bool(value))
    if op == 'advance_scheduled_turn':
        return dict(op=op, value=value)
    entry.update(player=player, value=value, zone=zone_names[zone], index=index, color=color)
    return entry




def expand(name,csvid,declaration,shape,chosen,rows,oracle):
 require_variants(shape,chosen);validate_witnesses(oracle,rows)
 if classify(oracle[name],csvid)!={k:shape[k] for k in ('csvid','printed_cost','ability','keywords')}:raise ValueError('exact registered retrieval card required')
 zones={code:name for name,code in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};cases=[]
 for variant in chosen:
  b=trial(csvid,name,variant,rows,oracle)
  recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=GAPS.get(str(csvid),[]))
  cases.append(dict(name=f'{PREFIX}_{csvid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=recipe))
 return cases


PILOTS=set(SOURCES)
FENGRAF,RESERVOIR,NULLMAGE,FIELD,TITAN,SHARD,SPURNMAGE,NISSA,SEER,FOLLY,MULTANI=12199,11315,5983,5654,10051,6781,6010,16462,18158,18459,18469
SOURCES.update({FENGRAF:'dark_ascension.c',RESERVOIR:'scars_of_mirrodin.c',NULLMAGE:'judgement.c',FIELD:'odyssey.c',TITAN:'shards_of_alara.c',SHARD:'mirrodin.c',SPURNMAGE:'judgement.c',NISSA:'kaladesh.c',SEER:'rivals_of_ixalan.c',FOLLY:'dominaria.c',MULTANI:'dominaria.c'})
MODES.update({FENGRAF:('mana','one','mixed_random','empty'),RESERVOIR:('return','wrong_type','short','mana_myr_cast','mana_nonmyr','mana_myr_activation'),
 NULLMAGE:('artifact','enchantment','indestructible','one_grave','fresh'),FIELD:('mana','return','wrong_type_mana'),
 TITAN:('normal','alternate','alternate_short','return','grave_short'),SHARD:('black','generic','short','wrong_type'),
 SPURNMAGE:('foe_attacker','own_attacker','not_attacking','one_grave'),NISSA:('animate','return_land','return_artifact','wrong_type','foe_land_only','emblem_accept','emblem_decline','emblem_foe'),
 SEER:('mana_green','mana_white','mana_blue','mana_black','mana_red','return_fresh','return_tapped'),FOLLY:('mana','return','wrong_type_mana'),
 MULTANI:('stats','trample','reach','return','return_tapped','return_short','one_land','foreign_owner','offturn')})
HUMAN_ONLY|={(NISSA,'emblem_decline'),*( (SEER,'mana_'+color) for color in ('white','blue','black','red'))}
GAPS.update({str(FENGRAF):['Mixed distinct creature identities use exact total returns, per-card hand/grave conservation and type exclusion rather than a guessed random outcome. Distribution fairness is not inferred from one seeded game.'],
 str(RESERVOIR):['The native mana mode is explicitly uncoded. Correct Oracle availability gates precede real Myr casting, non-Myr rejection and paid Myr Propagator activation. A failing required availability receipt stops before fabricating mana or forcing a nonexistent selector.'],
 str(SEER):['Human0 chooses each of the five actual colored outputs. The automated mana path chooses a native legal green output; unoffered AI color strategies are held. Fresh and already-tapped sacrifice branches show that the separate return has no tap cost.'],
 str(TITAN):['Normal paid cast and actual alternate three-artifact sacrifice are independent. Graveyard costs select three other artifact cards; exiling the returning Titan itself remains an additional uncalibrated branch.'],
 str(MULTANI):['Actual land movement proves controlled battlefield and owned graveyard contributions. A foreign-owned controlled land is returned to its true owner as a real graveyard-ability cost. The graveyard source is a declared initial card; no live-card reference is repurposed as an unrelated grave index.'],
 str(NISSA):['Real loyalty buildup precedes the emblem. Land animation is checked through haste combat, Elemental subtype, opponent-turn persistence and next-own-turn expiry. The actual internal emblem is bound read-only for its optional trigger source.']})

class FollowerBoard(Board):
 def __init__(self,*args):super().__init__(*args);self.random_refs=[];self.random_result=False;self.loyalty=5
 def inspect_source(self):
  if self.csvid==MULTANI:
   self.observe('source','in_play',1);self.multani_stats()
  else:super().inspect_source()
 def multani_stats(self):
  amount=sum(o['player']==self.owner and o['zone'] in ('battlefield','graveyard') and 'Land' in self.oracle[o['name']]['type_line'] for o in self.objects.values())
  self.observe('source','power',amount);self.observe('source','toughness',amount)
 def receipts(self,pools=(ZERO,ZERO)):
  start=len(self.steps);super().receipts(pools)
  if self.random_result:
   ids={self.rows[self.objects[ref]['name']]['csvid'] for ref in self.random_refs}
   self.steps[start:]=[s for s in self.steps[start:] if not(s[0]=='assert_zone_multiplicity' and s[4]==self.owner and s[6] in (0,3) and s[7] in ids)]
   for cid in ids:
    self.emit('assert_hand_graveyard_total',player=self.owner,index=cid,value=1)
    for zone in (0,3):self.emit('assert_zone_multiplicity_max',player=self.owner,zone=zone,index=cid,value=1)
   own=[o for o in self.objects.values() if o['player']==self.owner]
   self.emit('assert_zone',player=self.owner,zone=0,value=sum(o['zone']=='hand' for o in own)+1)
   self.emit('assert_zone',player=self.owner,zone=3,value=sum(o['zone']=='graveyard' for o in own)-1)
 def state(self,pool=ZERO):
  if self.csvid==NISSA and self.objects['source']['zone']=='battlefield':self.emit('assert_counter',ref='source',prop='loyalty',value=self.loyalty)
  if self.csvid==MULTANI and self.objects['source']['zone']=='battlefield':self.multani_stats()
  super().state(pool)
 def play(self):
  if self.csvid not in (FENGRAF,FIELD,FOLLY):super().play();return
  self.emit('turn',player=self.owner);self.emit('play_land',ref='source',value=1);self.move('source','battlefield');self.observe('source','in_play',1);self.observe('source','tapped',int(self.csvid==FOLLY));self.state()
 def initially_grave(self):
  ref,seat,zone,cid,state=self.setup[0];self.setup[0]=(ref,seat,ZONES['graveyard'],cid,state);self.objects['source']['zone']='graveyard'
 def returned(self,ref):
  self.move(ref,'hand');self.emit('bind_hand_copy',ref='returned',player=self.objects[ref]['player'],value=self.rows[self.objects[ref]['name']]['csvid']);self.observe('returned','in_hand',1)
 def ordinary_return(self,*,label=None,pool=ZERO,target='target',sacrifice=False):
  self.fund(self.owner,pool);self.emit('can_activate',ref='source',value=1)
  if label:self.choose_mode(label)
  self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[target]['name']]['csvid']);self.emit('activate',ref='source',value=1)
  if label:self.require(1)
  if sacrifice:self.move('source','graveyard');self.observe('source','in_play',0)
  else:self.observe('source','tapped',1)
  self.pending();self.state();self.resolve();self.returned(target);self.state()
 def land_returns(self):
  if self.csvid==FENGRAF:
   if self.mode in ('one','mixed_random'):
    self.add('a',BEAR,self.owner,'graveyard')
    if self.mode=='mixed_random':self.add('b',GIANT,self.owner,'graveyard')
   self.add('not_creature',ISLAND,self.owner,'graveyard');self.add('foreign',BEAR,self.foe,'graveyard');self.play()
   if self.mode=='mana':self.emit('activate',ref='source',value=1);self.observe('source','tapped',1);self.state([1,0,0,0,0,0]);return
   self.fund(self.owner,[4,0,0,0,0,0]);self.choose_mode('Sac & return random crit');self.emit('activate',ref='source',value=1);self.require(1);self.move('source','graveyard');self.pending();self.state([1,0,0,0,0,0]);self.resolve()
   if self.mode=='one':self.returned('a')
   if self.mode=='mixed_random':self.random_refs=['a','b'];self.random_result=True
   self.state([1,0,0,0,0,0]);return
  target=ISLAND if self.csvid==FIELD else GIANT
  self.add('target',BEAR if self.mode=='wrong_type_mana' else target,self.owner,'graveyard');self.add('foreign',target,self.foe,'graveyard');self.play()
  if self.csvid==FOLLY:self.emit('can_activate',ref='source',value=0);self.mature()
  if self.mode!='return':
   if self.csvid==FIELD and self.mode=='mana' or self.csvid==FOLLY and self.owner==1:self.emit('choose_dialog',player=self.owner,value=0)
   self.emit('activate',ref='source',value=1);self.observe('source','tapped',1);self.state([0,1,0,0,0,0] if self.csvid==FOLLY else [1,0,0,0,0,0]);return
  if self.csvid==FIELD:self.ordinary_return(label='Return a land from grave',sacrifice=True);return
  pool=[3,1,0,0,0,0];self.fund(self.owner,pool);self.choose_mode('Return a creature to your hand');self.emit('choose_zone_card',player=self.owner,value=self.rows[target]['csvid']);self.emit('activate',ref='source',value=1);self.require(1);self.move('source','graveyard');self.pending();self.state([1,0,0,0,0,0]);self.resolve();self.returned('target');self.state([1,0,0,0,0,0])
 def artifact_returns(self):
  if self.csvid==SHARD:
   target=BOOK if self.mode=='wrong_type' else 'Myr Retriever';self.add('target',target,self.owner,'graveyard');self.add('foreign','Myr Retriever',self.foe,'graveyard');self.play()
   pool=[0,1,0,0,0,0] if self.mode=='black' else [2 if self.mode=='short' else 3,0,0,0,0,0]
   self.fund(self.owner,pool);allowed=self.mode not in ('short','wrong_type');self.emit('can_activate',ref='source',value=int(allowed))
   if not allowed:self.state(pool);return
   self.emit('choose_zone_card',player=self.owner,value=self.rows[target]['csvid']);self.emit('activate',ref='source',value=1);self.observe('source','tapped',1);self.pending();self.state();self.resolve();self.returned('target');self.state();return
  if self.mode.startswith('mana'):
   if self.mode=='mana_myr_activation':self.add('myr','Myr Propagator',self.owner,'battlefield')
   else:self.add('spend','Myr Retriever' if self.mode=='mana_myr_cast' else 'Mind Stone',self.owner,'hand')
   self.play()
   if self.mode=='mana_myr_activation':self.mature();self.fund(self.owner,[1,0,0,0,0,0])
   self.emit('can_activate',ref='source',value=1);self.emit('require_can_activate',ref='source',value=1)
   self.emit('activate',ref='source',value=1);self.observe('source','tapped',1);self.emit('assert_stack',value=0)
   if self.mode=='mana_myr_activation':
    self.mana('assert_mana',self.owner,[3,0,0,0,0,0]);self.emit('activate',ref='myr',value=1);self.resolve();self.objects['myr_copy']=dict(name='Myr Propagator',player=self.owner,zone='battlefield');self.state()
   else:
    self.mana('assert_mana',self.owner,[2,0,0,0,0,0]);allowed=self.mode=='mana_myr_cast';self.emit('cast',ref='spend',value=int(allowed))
    if allowed:self.emit('require_card',ref='spend',prop='in_hand',value=0);self.resolve();self.move('spend','battlefield');self.state()
    else:self.state([2,0,0,0,0,0])
   return
  self.add('target',BOOK if self.mode=='wrong_type' else 'Myr Retriever',self.owner,'graveyard');self.add('foreign','Myr Retriever',self.foe,'graveyard');self.play();pool=[2 if self.mode=='short' else 3,0,0,0,0,0];self.fund(self.owner,pool)
  allowed=self.mode=='return';self.emit('can_activate',ref='source',value=int(allowed))
  if not allowed:self.state(pool);return
  self.emit('choose_zone_card',player=self.owner,value=self.rows['Myr Retriever']['csvid']);self.emit('activate',ref='source',value=1);self.observe('source','tapped',1);self.pending();self.state();self.resolve();self.returned('target');self.state()
 def advocate_destroy(self):
  attack=self.csvid==SPURNMAGE
  for i in range(1 if self.mode=='one_grave' else 2):self.add(f'foreign_{i}',FOREST,self.foe,'graveyard')
  self.add('own_grave',ISLAND,self.owner,'graveyard')
  if attack:self.add('victim',BEAR,self.owner if self.mode=='own_attacker' else self.foe,'battlefield')
  else:self.add('victim','Fervor' if self.mode=='enchantment' else 'Darksteel Relic' if self.mode=='indestructible' else BOOK,self.foe,'battlefield')
  self.play()
  if self.mode!='fresh':self.mature()
  if attack and self.mode!='not_attacking':
   actor=self.objects['victim']['player']
   if actor!=self.current:self.advance()
   self.emit('turn',player=actor);self.emit('begin_attackers');self.emit('attack',ref='victim',value=1);self.emit('finish_attackers');self.resolve()
  allowed=self.mode not in ('one_grave','fresh','not_attacking');self.emit('can_activate',ref='source',value=int(allowed))
  if not allowed:self.state();return
  self.emit('choose_target',ref='victim',player=self.owner)
  for _ in range(2):self.emit('choose_zone_card',player=self.owner,value=self.rows[FOREST]['csvid'])
  self.emit('activate',ref='source',value=1);self.observe('source','tapped',1);self.pending();self.state();self.resolve()
  for i in range(2):self.move(f'foreign_{i}','hand')
  if self.mode!='indestructible':self.move('victim','graveyard')
  self.state()
  if attack and self.mode!='not_attacking':self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.state()
 def titan(self):
  if self.mode in ('return','grave_short'):
   self.initially_grave()
   for i in range(1 if self.mode=='grave_short' else 3):self.add(f'fuel_{i}',BOOK,self.owner,'graveyard')
   self.add('foreign',BOOK,self.foe,'graveyard');self.emit('turn',player=self.owner);self.emit('prepare_graveyard_abilities');self.state();allowed=self.mode=='return';self.emit('can_activate_graveyard',ref='source',value=int(allowed))
   if not allowed:self.state();return
   self.emit('choose_dialog',player=self.owner,value=1)
   for _ in range(3):self.emit('choose_zone_card',player=self.owner,value=self.rows[BOOK]['csvid'])
   self.emit('activate_graveyard',ref='source',value=1)
   for i in range(3):self.move(f'fuel_{i}','exile')
   self.pending();self.state();self.resolve();self.returned('source');self.state();return
  if self.mode!='normal':
   for i in range(2 if self.mode=='alternate_short' else 3):self.add(f'fuel_{i}',BOOK,self.owner,'battlefield')
   self.add('foreign',BOOK,self.foe,'battlefield');self.emit('turn',player=self.owner)
   if self.mode=='alternate_short':self.emit('cast',ref='source',value=0);self.state();return
   if self.owner==0:
    for i in range(3):self.emit('choose_target',ref=f'fuel_{i}',player=0)
   self.emit('cast',ref='source',value=1);self.emit('assert_stack',value=1)
   for i in range(3):self.move(f'fuel_{i}','graveyard')
   self.mana('assert_mana',self.owner);self.resolve();self.move('source','battlefield');self.inspect_source();self.state();return
  self.play()
 def seer(self):
  is_return=self.mode.startswith('return')
  if is_return:self.add('target','Colossal Dreadmaw',self.owner,'graveyard');self.add('wrong',BEAR,self.owner,'graveyard');self.add('foreign','Colossal Dreadmaw',self.foe,'graveyard')
  if self.mode=='return_tapped':self.add('tap_witness','Frost Lynx',self.foe,'hand')
  self.play()
  if self.mode!='return_fresh':self.mature()
  if self.mode=='return_tapped':
   self.advance();self.fund(self.foe,self.cost('tap_witness'));self.emit('cast',ref='tap_witness',value=1);self.mana('assert_mana',self.foe);self.emit('choose_target',ref='source',player=self.foe);self.resolve();self.move('tap_witness','battlefield');self.observe('source','tapped',1)
  if not is_return:
   color={'green':3,'white':5,'blue':2,'black':1,'red':4}[self.mode.split('_')[1]]
   self.emit('choose_color',player=self.owner,value=color)
   self.emit('activate',ref='source',value=1);pool=[0]*6;pool[color]=1;self.observe('source','tapped',1);self.state(pool);return
  if self.owner==0:self.choose_mode('Return a dino')
  self.emit('choose_zone_card',player=self.owner,value=self.rows['Colossal Dreadmaw']['csvid']);self.emit('activate',ref='source',value=1)
  if self.owner==0:self.require(1)
  self.move('source','graveyard');self.pending();self.state();self.resolve();self.returned('target');self.state()

 def nissa_act(self,label,delta,*,target=None,grave=None):
  self.emit('can_activate',ref='source',value=1);self.choose_mode(label)
  if target:self.emit('choose_target',ref=target,player=self.owner)
  if grave:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[grave]['name']]['csvid'])
  self.emit('activate',ref='source',value=1);self.require(1);self.loyalty+=delta
  if self.loyalty:self.emit('assert_counter',ref='source',prop='loyalty',value=self.loyalty)
  else:self.move('source','graveyard');self.observe('source','in_play',0)
  self.pending();self.resolve()
  if self.objects['source']['zone']=='battlefield':self.emit('can_activate',ref='source',value=0)
 def nissa(self):
  if self.mode=='animate':
   self.add('land',FOREST,self.owner,'hand');self.add('spend','Giant Growth',self.owner,'hand');self.add('bear',BEAR,self.owner,'battlefield');self.add('probe','Murder',self.foe,'hand')
  elif self.mode.startswith('return'):
   self.add('target',FOREST if self.mode=='return_land' else BOOK,self.owner,'graveyard');self.add('wrong','Reach Through Mists',self.owner,'graveyard');self.add('foreign',BOOK,self.foe,'graveyard')
  elif self.mode=='wrong_type':self.add('wrong','Reach Through Mists',self.owner,'graveyard');self.add('foreign',BOOK,self.foe,'graveyard')
  elif self.mode=='foe_land_only':self.add('foreign',FOREST,self.foe,'battlefield')
  else:
   self.add('land',FOREST,self.owner,'battlefield');self.add('new_land',ISLAND,self.foe if self.mode=='emblem_foe' else self.owner,'hand');self.deck(self.owner,(ISLAND,ISLAND,ISLAND))
  self.play()
  if self.mode in ('wrong_type','foe_land_only'):self.emit('can_activate',ref='source',value=0);self.state();return
  if self.mode.startswith('return'):
   self.nissa_act('Return permanent from grave',-3,grave='target');self.returned('target');self.state();return
  if self.mode=='animate':
   self.emit('play_land',ref='land',value=1);self.move('land','battlefield');self.emit('activate',ref='land',value=1);self.mana('assert_mana',self.owner,[0,0,0,1,0,0])
   self.emit('choose_target',ref='bear',player=self.owner);self.emit('cast',ref='spend',value=1);self.mana('assert_mana',self.owner);self.resolve();self.move('spend','graveyard');self.observe('land','tapped',1)
   self.nissa_act('Untap & animate',1,target='land');self.observe('land','tapped',0);self.observe('land','power',5);self.observe('land','toughness',5)
   self.emit('assert_matching_permanents',player=self.owner,index=self.rows[FOREST]['csvid'],prop='subtype_Elemental',value=1)
   self.emit('can_target_creature',ref='probe',other='land',value=1)
   self.emit('begin_attackers');self.emit('attack',ref='land',value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.life[self.foe]-=5;self.state()
   self.advance();self.observe('land','power',5);self.observe('land','toughness',5);self.emit('can_target_creature',ref='probe',other='land',value=1)
   self.advance();self.emit('can_target_creature',ref='probe',other='land',value=0);self.observe('land','power',0);self.observe('land','toughness',0);self.state();return
  self.nissa_act('Untap & animate',1,target='land');self.mature();self.nissa_act('Emblem',-6)
  self.emit('bind_internal_effect',ref='emblem',player=self.owner,value=16463)
  if self.mode=='emblem_foe':self.advance();self.emit('turn',player=self.foe)
  elif self.owner==0:
   if self.mode=='emblem_decline':self.emit('choose_priority',player=0,value=-2)
   else:self.emit('choose_trigger_source',ref='emblem',player=0)
  self.emit('play_land',ref='new_land',value=1);self.move('new_land','battlefield');self.resolve()
  if self.mode=='emblem_accept':self.draw(self.owner,1)
  self.state()
 def tap_return_lands(self):
  self.add('growth','Giant Growth',self.owner,'hand');self.add('draw_spell','Reach Through Mists',self.owner,'hand');self.add('bear',BEAR,self.owner,'battlefield');self.deck(self.owner,(FOREST,ISLAND))
 def spend_land_mana(self):
  self.emit('activate',ref='land_0',value=1);self.mana('assert_mana',self.owner,[0,0,0,1,0,0]);self.emit('choose_target',ref='bear',player=self.owner);self.emit('cast',ref='growth',value=1);self.mana('assert_mana',self.owner);self.resolve();self.move('growth','graveyard')
  self.emit('activate',ref='land_1',value=1);self.mana('assert_mana',self.owner,[0,0,1,0,0,0]);self.emit('cast',ref='draw_spell',value=1);self.mana('assert_mana',self.owner);self.resolve();self.move('draw_spell','graveyard');self.draw(self.owner,1)
  self.observe('land_0','tapped',1);self.observe('land_1','tapped',1)
 def multani(self):
  returning=self.mode not in ('stats','trample','reach')
  if returning:self.initially_grave()
  count=1 if self.mode=='one_land' else 4 if self.mode in ('trample','reach') else 2
  for i in range(count):self.add(f'land_{i}',FOREST if i%2==0 else ISLAND,self.owner,'battlefield',opponent_owned=self.mode=='foreign_owner' and i==0)
  self.add('foreign_land',FOREST,self.foe,'battlefield');self.add('foreign_grave',ISLAND,self.foe,'graveyard')
  if self.mode=='stats':
   self.add('own_grave','Mountain',self.owner,'graveyard');self.add('nonland',BEAR,self.owner,'graveyard');self.add('bounce','Boomerang',self.owner,'hand')
  if self.mode=='trample':self.add('blocker',BEAR,self.foe,'battlefield')
  if self.mode=='reach':self.add('attacker','Wind Drake',self.foe,'battlefield')
  if self.mode in ('return_tapped','return_short'):self.tap_return_lands()
  if returning:
   self.emit('turn',player=self.owner);self.emit('prepare_graveyard_abilities')
   if self.mode in ('return_tapped','return_short'):self.spend_land_mana()
   if self.mode=='offturn':self.advance()
   pool=[0,0,0,1,0,0] if self.mode=='return_short' else [1,0,0,1,0,0];self.fund(self.owner,pool);allowed=self.mode not in ('return_short','one_land');self.emit('can_activate_graveyard',ref='source',value=int(allowed))
   if not allowed:self.state(pool);return
   self.emit('choose_dialog',player=self.owner,value=1)
   for i in range(2):self.emit('choose_target',ref=f'land_{i}',player=self.owner)
   self.emit('activate_graveyard',ref='source',value=1)
   for i in range(2):
    self.move(f'land_{i}','hand')
    if self.mode=='foreign_owner' and i==0:self.objects['land_0']['player']=self.foe
   self.pending();self.state();self.resolve();self.returned('source');self.state();return
  self.play()
  if self.mode=='stats':
   self.paid_spell('bounce',self.owner,target='land_0');self.move('land_0','hand');self.state();self.mature();self.emit('bind_hand_copy',ref='land_0',player=self.owner,value=self.rows[FOREST]['csvid']);self.emit('play_land',ref='land_0',value=1);self.move('land_0','battlefield');self.state();return
  self.mature()
  if self.mode=='reach':self.advance();attacker='attacker';blocker='source'
  else:attacker='source';blocker='blocker'
  self.emit('turn',player=self.current);self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',ref=blocker,other=attacker,value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
  if self.mode=='reach':self.move('attacker','graveyard');self.observe('source','damage',2)
  else:self.move('blocker','graveyard');self.life[self.foe]-=2;self.observe('source','damage',2)
  self.state()
 def run(self):
  self.current=self.owner
  for p in (0,1):self.mana('set_mana',p)
  self.emit('present_ai_dialogs',value=1)
  if self.csvid in (FENGRAF,FIELD,FOLLY):self.land_returns()
  elif self.csvid in (RESERVOIR,SHARD):self.artifact_returns()
  elif self.csvid in (NULLMAGE,SPURNMAGE):self.advocate_destroy()
  elif self.csvid==TITAN:self.titan()
  elif self.csvid==SEER:self.seer()
  elif self.csvid==NISSA:self.nissa()
  elif self.csvid==MULTANI:self.multani()
  else:raise ValueError(self.csvid)
  if self.mode==MODES[self.csvid][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
