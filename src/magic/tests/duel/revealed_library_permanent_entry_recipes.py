"""Whole-Oracle reveal-to-permanent entries; real choices, costs and settlement."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step,cost_from_oracle
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from modal_spell_effect_transitions_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations as inherited_operations

FAMILY='revealed_library_permanent_entry';PREFIX='RevealedLibraryPermanentEntryRecipe';SEED=9014
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
POLY,TELE,GENESIS,AWAKEN,DESTINY,MADCAP,CREATIVE,DIRECTIVE=2563,10214,11260,15079,15543,16439,16732,19118
MODES={POLY:('deep','first','no_creature','foreign_controller','indestructible','lost_target','countered','short','replay'),
 TELE:('deep','first','no_creature','owner_grave','countered','short','replay'),
 GENESIS:('permanents','mixed','decline','short_library_filter','zero','countered','short','replay'),
 AWAKEN:('mixed','mastery','one_spell','foreign_mastery','zero','countered','short','replay'),
 DESTINY:('own_end','opponent_end','zero','count_snapshot','short_library','countered','short','replay'),
 MADCAP:('deep','first','no_artifact','empty','countered','short','replay'),
 CREATIVE:('one','two','cross_controller','indestructible','lost_all','countered','short','replay'),
 DIRECTIVE:('artifacts','mixed','decline','improvise','zero','countered','short','replay')}
HUMAN_ONLY={(CREATIVE,'indestructible')}
GAPS={c:['Whole printed Oracle and independent effect/cost expectations are pinned. Actual source-backed input order awaits capture; input availability and native AI policy are not rules. Two seats only; arbitrary multiplayer/priority is unobserved. Revealed-card identities/counts and resulting zones are tested, not private visual information.'] for c in MODES}
GAPS[POLY]+=['Destroy uses the actual paid spell, including an indestructible target that survives but still causes a reveal. Nonempty revealed-rest shuffle is observed directly; empty-rest shuffle-call cardinality is unobserved. The cannot-be-regenerated clause is preserved; a separately qualified actual regeneration-shield response is not exercised here.']
GAPS[TELE]+=['Stolen revealed creature retains its actual library owner, checked by subsequent paid Murder. Caster and opponent libraries are adequate distinct real lists; the native helper caster-sized VLA with a longer opposing revealed prefix is a separate prospective source risk, not a certified result.']
GAPS[GENESIS]+=['Short-library eligibility is observed through the real optional selector legal mask and an explicit decline, without pretending an ineligible native offer was accepted. Correct MV bound remains declared X, not revealed count. Cage-specific optional acceptance is unobserved.']
GAPS[AWAKEN]+=['Spell mastery is actual own graveyard instant/sorcery state, with one-spell and opponent-only guards. Existing tapped Island stays tapped; only revealed lands are untapped. Random-bottom blocks are observed as exact multisets, not a prescribed random permutation.']
GAPS[DESTINY]+=['Real cleanup/end-turn reaches the next end-step trigger, including opposing turn and a newly cast creature after the exile. No synthetic legacy ID or direct event call. Command-zone and arbitrary future entry restrictions are unobserved.']
GAPS[MADCAP]+=['A separate real paid Shock to the opponent follows original resolution and actual cleanup, settling native pending damage before the original correct self-loss receipt. Opponent Shock damage is accounted for independently. No pending Damage object substitutes for dealt damage.']
GAPS[CREATIVE]+=['X is the number of actual selected targets; carddata has no ordinary numeric-X intent. Buffer C=2X permits possible native extra costs while expected fee remains XRRR and residual X. No Done is queued when all eligible targets are exhausted. AI indestructible selection is held because its native strategic extra predicate excludes that offer. Prospective three-versus-five-argument predicate ABI mismatch is not certified without actual platform evidence. X0 admission and regenerated-destruction counting await a separately qualified selector probe.']
GAPS[DIRECTIVE]+=['Core numeric X and the existing helper numeric X are explicit source-backed opt-in intents, not a claim two dialogs were observed. Buffer C=2X preserves printed XRRR and expected X residual; Improvise expects selected artifacts to pay only generic, including a fresh artifact creature. Exact-budget casting, larger arbitrary tap sets and Cage-specific optional acceptance remain uncalibrated. Negative intermediate native Improvise charge is prospective source risk, not a rule or input baseline.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True]
  self.key={POLY:'deep',TELE:'deep',GENESIS:'permanents',AWAKEN:'mixed',DESTINY:'own_end',MADCAP:'deep',CREATIVE:'one',DIRECTIVE:'artifacts'}[c] if mode in ('countered','short','replay') else mode
  self.x=0 if self.key=='zero' else 4 if self.key=='short_library_filter' else 3 if c in (GENESIS,AWAKEN) else 2 if c==DIRECTIVE or self.key in ('two','cross_controller') else 1
  self.build()
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if self.key in ('lost_target','lost_all'):self.add('answer','Boomerang',owner,'hand')
  self.setup=[(r,p,z,i,(1 if self.tapped.get(r) else 8) if z==1 else f) for r,p,z,i,f in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def deck(self,p,names):
  for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.key
  if c==POLY:
   self.add('victim','Darksteel Myr' if k=='indestructible' else 'Wild Mongrel',q,'battlefield')
   if k=='foreign_controller':self.add('theft','Confiscate',p,'hand')
   seat=p if k=='foreign_controller' else q
   self.deck(seat,['Grizzly Bears','Forest'] if k=='first' else ['Forest','Shock'] if k=='no_creature' else ['Forest','Shock','Grizzly Bears','Hill Giant'])
   self.deck(1-seat,['Island']*5)
  elif c==TELE:
   self.deck(q,['Grizzly Bears','Forest'] if k=='first' else ['Forest','Shock'] if k=='no_creature' else ['Forest','Shock','Grizzly Bears','Hill Giant']);self.deck(p,['Island']*5)
   if k=='owner_grave':self.add('kill','Murder',p,'hand')
  elif c==GENESIS:
   self.deck(p,['Hill Giant'] if k=='short_library_filter' else ['Grizzly Bears','Shock','Hill Giant','Island'] if k=='mixed' else ['Forest','Grizzly Bears','Spellbook','Island']);self.deck(q,['Mountain','Plains'])
  elif c==AWAKEN:
   self.deck(p,['Forest','Shock','Izzet Guildgate','Grizzly Bears']);self.deck(q,['Mountain','Plains'])
   self.add('existing','Island',p,'battlefield');self.tapped['existing']=1
   if k in ('mastery','one_spell','foreign_mastery'):
    s=q if k=='foreign_mastery' else p;self.add('old_instant','Giant Growth',s,'graveyard')
    if k!='one_spell':self.add('old_sorcery','Divination',s,'graveyard')
  elif c==DESTINY:
   if k!='zero':self.add('first','Wild Mongrel',p,'battlefield');self.add('second','Sage of Lat-Nam',p,'battlefield')
   self.add('foreign','Furnace Whelp',q,'battlefield');self.deck(p,['Forest','Grizzly Bears'] if k=='short_library' else ['Forest','Grizzly Bears','Shock','Hill Giant','Island']);self.deck(q,['Plains','Mountain'])
   if k=='count_snapshot':self.add('later','Elvish Mystic',p,'hand')
  elif c==MADCAP:
   self.deck(p,[] if k=='empty' else ['Spellbook','Forest'] if k=='first' else ['Forest','Shock'] if k=='no_artifact' else ['Forest','Grizzly Bears','Spellbook','Island']);self.deck(q,['Mountain','Plains']);self.add('carrier','Shock',p,'hand')
  elif c==CREATIVE:
   self.add('first','Darksteel Myr' if k=='indestructible' else 'Wild Mongrel',p,'battlefield')
   if k in ('two','cross_controller'):self.add('second','Spellbook',q if k=='cross_controller' else p,'battlefield')
   self.deck(p,['Grizzly Bears','Hill Giant','Forest']);self.deck(q,['Darksteel Relic','Mountain'])
  elif c==DIRECTIVE:
   self.deck(p,['Bonesplitter','Forest','Island'] if k=='mixed' else ['Bonesplitter','Darksteel Relic','Island']);self.deck(q,['Mountain','Plains'])
   if k=='improvise':
    self.add('tap_book','Spellbook',p,'battlefield');self.add('tap_myr','Darksteel Myr',p,'hand');self.add('enemy_artifact','Welding Jar',q,'battlefield');self.add('nonartifact','Wild Mongrel',p,'battlefield')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']];mana=o['mana_cost'].replace('{X}','');return list(ZERO) if mana in ('','{0}') else cost_from_oracle(dict(o,mana_cost=mana))
 def assert_top(self,p):
  self.emit('assert_zone',player=p,zone=2,value=len(self.library[p]))
  if self.ordered[p]:
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
 def receipts(self,pools=(ZERO,ZERO)):
  cut=len(self.steps);PaidBoard.receipts(self,pools)
  # Raw zone 0 also includes the pending stack card; logical hand stays separate.
  pending=Counter((o['player'],self.rows[o['name']]['csvid']) for o in self.objects.values() if o['zone']=='stack')
  for i in range(cut,len(self.steps)):
   op,r,other,prop,p,v,z,idx,col=self.steps[i]
   if op=='assert_zone_multiplicity' and z==0:self.steps[i]=(op,r,other,prop,p,v+pending[p,idx],z,idx,col)
 def enter(self,r,controller=None,*,tapped=0):
  p=self.owners[r] if controller is None else controller;self.move(r,'battlefield',p);self.tapped[r]=tapped;self.damage.pop(r,None)
  self.emit('bind_permanent',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
  self.observe(r,'in_play',1);self.observe(r,'tapped',tapped)
 def ack(self,p):self.emit('choose_zone',player=p,value=-1)
 def pair_ack(self,nonempty=True):
  if nonempty:self.ack(self.current);self.ack(1-self.current)
 def actual_cast(self,r,target=None,*,pool=None):
  p=self.objects[r]['player'];fee=self.cost(r);self.fund(p,fee if pool is None else pool)
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.wallet[p]=list(ZERO);self.move(r,'stack');self.emit('assert_stack',value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.mana('assert_mana',p)
  self.resolve_plain();self.move(r,'graveyard')
 def pending(self,targets=(),*,player_target=None):
  p=self.owner;fee=self.cost('source');x=self.x if self.csvid in (GENESIS,AWAKEN,CREATIVE,DIRECTIVE) else 0;fee[0]+=x;pool=fee.copy()
  if self.csvid in (CREATIVE,DIRECTIVE):pool[0]+=x
  if self.mode=='short':
   # Missing indispensable printed colored pip, with no ready land to supply it.
   fee[next(i for i in range(1,6) if fee[i])]-=1;self.fund(p,fee);self.emit('cast',ref='source',value=0);self.done();return False
  self.fund(p,pool)
  if self.csvid in (GENESIS,AWAKEN,DIRECTIVE):self.emit('choose_x',player=p,value=x)
  if self.csvid==DIRECTIVE and self.key=='improvise':
   self.emit('choose_dialog',player=p,value=0 if self.key=='improvise' else 1)
   if self.key=='improvise':
    for r in ('tap_book','tap_myr'):self.emit('choose_target',ref=r,player=p)
   self.emit('choose_x',player=p,value=x)
  if player_target is not None and self.csvid!=TELE:self.emit('choose_player',player=p,value=player_target)
  for r in targets:self.emit('choose_target',ref=r,player=p)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=[a-b for a,b in zip(pool,fee)]
  if self.csvid==DIRECTIVE and self.key=='improvise':self.wallet[p][0]+=2;self.tapped['tap_book']=self.tapped['tap_myr']=1
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if self.mode=='countered':self.counter();return False
  return True
 def settle(self):self.resolve_plain();self.move('source','graveyard')
 def done(self):
  self.state()
  for p in (0,1):
   if self.shuffle_known[p]:self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
  self.finish()
 def answer(self,r,*,reveal=False):
  self.fund(self.owner,self.cost('answer'));self.emit('choose_target',ref=r,player=self.owner);self.emit('cast_response',ref='answer',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=2)
  if reveal:self.pair_ack()
  self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move(r,'hand');self.move('source','graveyard')
 def borrow(self,r):
  self.actual_cast('theft',r);self.move('theft','battlefield',self.owner);self.tapped['theft']=0;self.objects[r]['player']=self.owner
  self.emit('bind_permanent',ref=r,player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.done()
 def common_reveal(self,p,kind,*,count=1,where='shuffle',recipient=None):
  if count==0:return [],[]
  prefix=[];hits=[]
  for r in self.library[p]:
   prefix.append(r)
   if kind in self.oracle[self.objects[r]['name']]['type_line'] or kind=='ArtifactOrCreature' and any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Artifact','Creature')):
    hits.append(r)
    if len(hits)==count:break
  if count==0:prefix=[]
  self.pair_ack(bool(prefix))
  return prefix,hits
 def account_common(self,p,prefix,hits,*,where='shuffle',recipient=None):
  rest=[r for r in prefix if r not in hits]
  for r in hits:self.enter(r,p if recipient is None else recipient)
  if where=='grave':
   for r in rest:self.move(r,'graveyard')
  elif where=='bottom':
   self.library[p]=[r for r in self.library[p] if r not in rest]+rest
   if len(rest)>1:self.ordered[p]=False
  else:
   self.ordered[p]=False
   if rest:self.shuffles[p]+=1
   else:self.shuffle_known[p]=False
  return hits
 def polymorph(self):
  p=self.objects['victim']['player']
  if self.key=='foreign_controller':self.borrow('victim');p=self.owner
  if not self.pending(['victim']):return
  if self.key=='lost_target':self.answer('victim')
  else:
   prefix,hits=self.common_reveal(p,'Creature');self.settle()
   if self.key!='indestructible':self.die('victim')
   if self.key=='foreign_controller':self.die('theft')
   self.account_common(p,prefix,hits)
  self.done()
 def telemin(self):
  if not self.pending(player_target=self.foe):return
  prefix,hits=self.common_reveal(self.foe,'Creature');self.settle();self.account_common(self.foe,prefix,hits,where='grave',recipient=self.owner);self.done()
  if self.key=='owner_grave' and hits:self.actual_cast('kill',hits[0]);self.die(hits[0]);self.done()
 def choose_top(self,artifact=False):
  if artifact and self.key=='improvise':self.actual_cast('tap_myr');self.enter('tap_myr');self.observe('tap_myr','sick',1);self.done()
  if not self.pending():return
  p=self.owner;prefix=self.library[p][:self.x];chosen=[]
  if prefix:
   self.ack(p)
   if self.key=='short_library_filter':self.emit('observe_search_filters',value=1)
   if self.key not in ('decline','short_library_filter'):
    for r in prefix:
     o=self.oracle[self.objects[r]['name']];permanent=any(t in o['type_line'] for t in (('Artifact',) if artifact else ('Artifact','Creature','Enchantment','Land','Planeswalker','Battle')))
     if permanent and o['cmc']<=self.x:chosen.append(r);self.emit('choose_zone_card',player=p,value=self.rows[o['name']]['csvid'])
   if len(chosen)<len(prefix):self.ack(p)
  self.settle()
  if self.key=='short_library_filter':
   self.emit('assert_offered_legal_card',player=p,value=1,index=self.rows['Hill Giant']['csvid'])
  for r in chosen:self.enter(r)
  for r in prefix:
   if r not in chosen:self.move(r,'graveyard')
  self.done()
 def awakening(self):
  if not self.pending():return
  p=self.owner;prefix=self.library[p][:self.x];lands=[r for r in prefix if 'Land' in self.oracle[self.objects[r]['name']]['type_line']];rest=[r for r in prefix if r not in lands];mastery=self.key=='mastery';self.ack(0);self.settle()
  for r in lands:self.enter(r,tapped=int(not mastery))
  self.library[p]=[r for r in self.library[p] if r not in rest]+rest
  if len(rest)>1:self.ordered[p]=False
  self.done()
 def destiny(self):
  if self.key=='opponent_end':self.emit('turn',player=self.foe);self.current=self.foe
  if not self.pending():return
  refs=[r for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==self.owner and self.creature(r)];self.settle()
  for r in refs:self.move(r,'exile')
  self.done()
  if self.key=='count_snapshot':
   self.fund(self.owner,self.cost('later'));self.emit('cast',ref='later',value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=1);self.resolve_plain();self.enter('later');self.done()
  # End-of-turn empties floating mana; no hidden pool is carried across the boundary.
  self.fund(0,ZERO);self.fund(1,ZERO)
  prefix,hits=self.common_reveal(self.owner,'Creature',count=len(refs));self.emit('cleanup');self.emit('refresh');self.account_common(self.owner,prefix,hits);self.done()
  # One-shot delayed effect: a later real cleanup must not reveal another card.
  self.emit('advance_turn');self.current=1-self.current;self.emit('turn',player=self.current);self.emit('cleanup');self.emit('refresh');self.done()
 def madcap(self):
  if not self.pending():return
  p=self.owner;prefix,hits=self.common_reveal(p,'Artifact');self.settle();self.account_common(p,prefix,hits,where='bottom')
  self.emit('cleanup');self.emit('refresh');self.wallet=[list(ZERO),list(ZERO)]
  self.fund(p,self.cost('carrier'));self.emit('choose_player',player=p,value=self.foe);self.emit('cast',ref='carrier',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.resolve_plain();self.move('carrier','graveyard');self.life[p]-=len(prefix);self.life[self.foe]-=2;self.done()
 def creativity(self):
  refs=['first','second'] if self.key in ('two','cross_controller') else ['first']
  if not self.pending(refs):return
  if self.key=='lost_all':self.answer('first');self.done();return
  counts=[0,0]
  for r in refs:
   if self.key!='indestructible':counts[self.objects[r]['player']]+=1
  # The real accumulator batches each controller's destroyed permanents.
  results=[]
  for p in (self.owner,self.foe):
   work=list(self.library[p])
   for _ in range(counts[p]):
    prefix=[];hits=[]
    for r in work:
     prefix.append(r)
     if any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Artifact','Creature')):hits=[r];break
    self.pair_ack(bool(prefix));results.append((p,prefix,hits));work=[r for r in work if r not in prefix]+[r for r in prefix if r not in hits]
  self.settle()
  for r in refs:
   if self.key!='indestructible':self.die(r)
  for p,prefix,hits in results:self.account_common(p,prefix,hits,where='bottom')
  for p in (0,1):
   if counts[p]:self.ordered[p]=False;self.shuffles[p]+=1
  self.done()
 def run(self):
  self.begin()
  method={POLY:self.polymorph,TELE:self.telemin,GENESIS:self.choose_top,AWAKEN:self.awakening,DESTINY:self.destiny,MADCAP:self.madcap,CREATIVE:self.creativity,DIRECTIVE:lambda:self.choose_top(True)}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='real_reveal_library_permanent_entry_with_independent_cost_and_owner_ledger')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole pinned normal reveal-entry primary required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in (0,1) if not(p==1 and (s['csvid'],m) in HUMAN_ONLY)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit whole-Oracle reveal-entry declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def operations(raw):
 for x in raw:
  if x[0] in ('choose_done_target','choose_cancel_target'):yield step(x[0],player=x[4])
  elif x[0] in ('observe_search_filters',):yield step(x[0],value=x[5])
  elif x[0]=='assert_offered_legal_card':yield step(x[0],player=x[4],value=x[5],index=x[7])
  else:yield from inherited_operations([x])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped' if f==8 else 'tapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out


# Disjoint released followers. The calibrated pilot recipe prefix is unchanged.
_PILOT_IDS=frozenset(MODES)
_PilotBoard=Board
import revealed_library_permanent_entry_followers as followers
MODES.update(followers.MODES)
GAPS.update(followers.GAPS)
HUMAN_ONLY.update(followers.HUMAN_ONLY)
def Board(c,*args,**kwargs):return (followers.Board if c in followers.MODES else _PilotBoard)(c,*args,**kwargs)
_PILOT_VALIDATE_WITNESSES=validate_witnesses
def validate_witnesses(oracle,rows):
 _PILOT_VALIDATE_WITNESSES(oracle,rows)
 for n,p in profiles().get('tokens',{}).items():
  if p['registry']!=rows.get(n) or p['creator_oracle']!=oracle.get('Dragon Fodder'):raise ValueError('Changed actual creator-derived native token '+n)
