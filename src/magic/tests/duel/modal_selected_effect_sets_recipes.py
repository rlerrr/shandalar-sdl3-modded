"""Whole-Oracle selected-set pilots; source-specific real menus and typed costs."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step,cost_from_oracle
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from modal_spell_effect_transitions_recipes import _PilotBoard as ModalBoard
from entwine_modal_effects_recipes import operations as inherited_operations
FAMILY='modal_selected_effect_sets';PREFIX='ModalSelectedEffectSetsRecipe';SEED=9011
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
BLESS,GRACE,MALEV,BRUTAL,DEFIANT,PRIMAL,PROFANE,ART=16035,16041,16043,16055,16056,9237,9238,16504
MODES={BLESS:('life','untap','sacrifice','all','zero_untap','countered','short','replay'),GRACE:('power','toughness','both','expiry','own_scope','countered','short','replay'),MALEV:('plus','minus','both','same','lethal','lost_minus','countered','short','replay'),BRUTAL:('discard','shrink','drain','all','empty_discard','countered','short','replay'),DEFIANT:('wheel','creature','opponent','all','empty_hand','lost_creature','countered','short','replay'),PRIMAL:('pair01','pair02','pair03','pair12','pair13','pair23','lost_only_target','countered','short','replay'),PROFANE:('pair01','pair02','pair03','pair12','pair13','pair23','xzero','fear_black','fear_artifact','lost_shrink','countered','short','replay'),ART:('artifact','creature','both','same','lost_artifact','lost_creature','countered','short','replay')}
HUMAN_ONLY={(BLESS,'zero_untap'),(ART,'same'),*((PRIMAL,m) for m in ('pair03','pair13','pair23','lost_only_target'))}
GAPS={c:['Whole printed modes and exact costs are retained. Actual menu/target inputs are source-backed predictions awaiting root capture, never Oracle rules. Arbitrary multiplayer and unrestricted priority are unobserved.'] for c in MODES}
GAPS[BLESS]+=['Human up-to-zero untap has a real offered Cancel; actor1 voluntary stopping is held. Sacrifice selects the opponent as target, with a unique real attacking victim; no AI victim preference is required.']
GAPS[BRUTAL]+=['Discard costs use identical Forests so every legal automated selection produces the same multiset. Actual hand reveal visibility is not inferred from movement; the offered eligible instant/sorcery and discard are observed.']
GAPS[PRIMAL]+=['Affirmative optional library-search pairs are human0 only. Actor1 raw priority preselects its own player and the unique enemy noncreature before the displayed mode menu; no redundant unoffered target is queued. Mandatory no-search pairs and countered boundaries remain both-seat.']
GAPS[PROFANE]+=['Native AI may preselect the unique grave target at slot18 before the mode choice and automatically chooses opposing life recipient. Do not queue those unoffered inputs. Fear is proved by actual legal/illegal blocker declarations; arbitrary large-X selection limits and full multiple-blocker damage assignment are unobserved.']
GAPS[ART]+=['Same artifact-creature double targeting is human0; AI excludes artifact creatures strategically from both native target definitions. Copy characteristics come from the actual original normal card, not generic token-name stats. Copying arbitrary ETB abilities, counters and other copy effects is unobserved.']

class Board(ModalBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner
  self.mode_key={BLESS:'all',GRACE:'both',MALEV:'both',BRUTAL:'all',DEFIANT:'all',PRIMAL:'pair01',PROFANE:'pair02',ART:'both'}[c] if mode=='replay' else {BLESS:'life',GRACE:'power',MALEV:'plus',BRUTAL:'drain',DEFIANT:'opponent',PRIMAL:'pair01',PROFANE:'pair02',ART:'both'}[c] if mode in ('short','countered') else mode
  self.x=0 if self.mode_key=='xzero' else 1 if c==PROFANE and (self.mode_key in ('pair03','pair23') or self.mode_key.startswith('fear')) else 2
  self.build()
  for p in (0,1):
   for i in range(12):self.add(f'deck{p}_{i}','Forest',p,'library')
  if mode=='countered':self.add('counter','Counterspell',self.foe,'hand')
  if self.mode_key.startswith('lost_'):self.add('answer','Boomerang',owner,'hand')
  self.setup=[(r,p,z,i,(1 if self.tapped.get(r) else 8) if z==1 else flags) for r,p,z,i,flags in self.setup]
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def build(self):
  c,p,q,k=self.csvid,self.owner,self.foe,self.mode_key
  if c==BLESS:
   for r in ('ally','ally2'):self.add(r,'Sage of Lat-Nam' if r=='ally' else 'Wild Mongrel',p,'battlefield');self.tapped[r]=1
   self.add('attacker','Wild Mongrel',q,'battlefield')
  elif c==GRACE:
   self.add('ally','Sage of Lat-Nam',p,'battlefield');self.add('ally2','Wild Mongrel',p,'battlefield');self.add('enemy','Wild Mongrel',q,'battlefield')
  elif c==MALEV:
   self.add('ally','Sage of Lat-Nam',p,'battlefield');self.add('victim','Elvish Mystic' if k=='lethal' else 'Wild Mongrel',q,'battlefield')
  elif c==BRUTAL:
   self.add('victim','Wild Mongrel',q,'battlefield')
   if k=='all':
    for i in range(2):self.add('fee'+str(i),'Forest',p,'hand')
   if k!='empty_discard':self.add('discard','Shock',q,'hand')
   self.add('hand_land','Forest',q,'hand');self.add('hand_creature','Sage of Lat-Nam',q,'hand')
  elif c==DEFIANT:
   self.add('victim','Dazzling Ramparts',q,'battlefield')
   if k!='empty_hand':self.add('stock','Mountain',p,'hand')
  elif c==PRIMAL:
   self.add('noncreature','Spellbook',q,'battlefield');self.add('grave','Mountain',p,'graveyard');self.add('found','Sage of Lat-Nam',p,'library')
  elif c==PROFANE:
   self.add('corpse','Sage of Lat-Nam',p,'graveyard');self.add('ally','Sage of Lat-Nam',p,'battlefield');self.add('victim','Wild Mongrel',q,'battlefield')
   self.add('ally2','Wild Mongrel',p,'battlefield')
   if k.startswith('fear'):self.add('blocker','Scathe Zombies' if k=='fear_black' else 'Darksteel Myr',q,'battlefield')
  elif c==ART:
   self.add('artifact','Darksteel Myr' if k=='same' else 'Spellbook',q,'battlefield');self.add('creature','Sage of Lat-Nam',q,'battlefield')
 def creature(self,r):return 'Creature' in self.oracle[self.objects[r]['name']]['type_line']
 def cost(self,r):
  if r=='source' and self.csvid==PROFANE:return [0,2,0,0,0,0]
  return super().cost(r)
 def receipts(self,pools=(ZERO,ZERO)):
  start=len(self.steps);super().receipts(pools)
  if self.objects['source']['zone']=='stack':
   for i in range(start,len(self.steps)):
    x=list(self.steps[i])
    if x[0]=='assert_zone_multiplicity' and x[4]==self.owner and x[6]==0 and x[7]==self.csvid:x[5]+=1;self.steps[i]=tuple(x)
 def payment(self,count=1):
  v=self.cost('source')
  if self.csvid==PROFANE:v[0]+=self.x
  if count>1:
   extra=2 if self.csvid in (BLESS,MALEV) else 1 if self.csvid==DEFIANT else 0
   v[0]+=extra*(count-1)
   if self.csvid==GRACE:v[0]+=1;v[5]+=1
  return v
 def target(self,kind,value,player=None):
  p=self.owner if player is None else player
  if kind=='target':self.emit('choose_target',ref=value,player=p)
  elif kind=='player':self.emit('choose_player',player=p,value=value)
  elif kind=='grave':self.emit('choose_zone_card',player=p,value=self.rows[self.objects[value]['name']]['csvid'])
  elif kind=='done':self.emit('choose_cancel_target',player=p)
 def pending(self,modes,targets=()):
  p,c=self.owner,self.csvid;self.fund(p,self.payment(len(modes)))
  if c==PROFANE and p==1 and self.x>=int(self.oracle[self.objects['corpse']['name']]['cmc']):
   # CAN_CAST runs before mana payment. has_mana(any,1) returns the
   # available amount (X+BB), so its priority X is already the declared X.
   # The captured first offer is this grave selector, before any X prompt.
   self.emit('choose_zone_card',player=p,value=self.rows[self.objects['corpse']['name']]['csvid'])
  if c==PROFANE:self.emit('choose_x',player=p,value=self.x)
  if c==PROFANE and p==1 and self.x>=int(self.oracle[self.objects['corpse']['name']]['cmc']):
   # CAST repeats the real priority selector with its stored paid X before
   # the mode DIALOG, even for a final pair without reanimation.
   self.emit('choose_zone_card',player=p,value=self.rows[self.objects['corpse']['name']]['csvid'])
  if c==ART:self.emit('choose_dialog',player=p,value=2 if len(modes)==2 else modes[0])
  elif c in (PRIMAL,PROFANE):
   for mode in modes:self.emit('choose_dialog',player=p,value=mode)
  else:
   for i,mode in enumerate(modes):
    self.emit('choose_dialog',player=p,value=mode)
    if i<len(modes)-1:
     self.emit('choose_dialog',player=p,value=0)
     if c==BRUTAL:self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid'])
  for kind,value in targets:self.target(kind,value)
  self.emit('cast',ref='source',value=1);self.wallet[p]=list(ZERO);self.move('source','stack')
  if c==BRUTAL:
   for i in range(len(modes)-1):self.move('fee'+str(i),'graveyard')
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.state()
  if self.mode=='countered':self.counter();return False
  return True
 def bless(self):
  p,q,k=self.owner,self.foe,self.mode_key;modes=[0,1,2] if k=='all' else [0] if k=='life' else [2] if k=='sacrifice' else [1]
  if 2 in modes:self.ready(q);self.start_attack(['attacker'],q)
  targets=[]
  if 0 in modes:targets.append(('player',p))
  if 1 in modes:targets.extend([('done',None)] if k=='zero_untap' else [('target','ally'),('target','ally2')])
  if not self.pending(modes,targets):return
  if 2 in modes and q==0:self.target('target','attacker',q)
  self.settle_source()
  if 0 in modes:self.life[p]+=4
  if 1 in modes and k!='zero_untap':self.tapped['ally']=self.tapped['ally2']=0
  if 2 in modes:self.die('attacker')
  self.done()
 def grace(self):
  k=self.mode_key;modes=[0] if k=='power' else [1] if k=='toughness' else [0,1]
  if not self.pending(modes):return
  self.settle_source()
  for r in ('ally','ally2'):self.buffs[r]=(2 if 0 in modes else 0,2 if 1 in modes else 0)
  self.done()
  if k=='expiry':self.advance();self.done()
 def malev(self):
  k=self.mode_key;modes=[0] if k=='plus' else [1] if k in ('minus','lethal') else [0,1];minus='ally' if k=='same' else 'victim';targets=[]
  if 0 in modes:targets.append(('target','ally'))
  if 1 in modes:targets.append(('target',minus))
  if not self.pending(modes,targets):return
  if k=='lost_minus':self.answer(minus)
  else:self.settle_source()
  if 0 in modes:self.buffs['ally']=(1,1)
  if 1 in modes and k!='lost_minus':
   old=self.buffs.get(minus,(0,0));self.buffs[minus]=(old[0]-1,old[1]-1)
   if self.stats(minus)[1]<=0:self.die(minus)
  self.done()
 def brutal(self):
  p,q,k=self.owner,self.foe,self.mode_key;modes=[0,1,2] if k=='all' else [0] if k in ('discard','empty_discard') else [1] if k=='shrink' else [2]
  if not self.pending(modes,[('target','victim')] if 1 in modes else []):return
  if 0 in modes:self.emit('choose_zone_card' if k!='empty_discard' else 'choose_zone',player=p,value=self.rows['Shock']['csvid'] if k!='empty_discard' else -1)
  self.settle_source()
  if 0 in modes and k!='empty_discard':self.move('discard','graveyard')
  if 1 in modes:self.die('victim')
  if 2 in modes:self.life[q]-=2;self.life[p]+=2
  self.done()
 def defiant(self):
  p,q,k=self.owner,self.foe,self.mode_key;modes=[0,1,2] if k in ('all','lost_creature') else [0] if k in ('wheel','empty_hand') else [1] if k=='creature' else [2];targets=[]
  if 0 in modes:targets.append(('player',p))
  if 1 in modes:targets.append(('target','victim'))
  if 2 in modes:targets.append(('player',q))
  if not self.pending(modes,targets):return
  if 0 in modes and p==0 and 'stock' in self.objects and k!='lost_creature':
   # new_discard_all uses the real human discard picker even when the
   # remaining hand is one card. The response spell leaves before it runs.
   self.emit('choose_zone_card',player=p,value=self.rows['Mountain']['csvid'])
  if k=='lost_creature':
   start=len(self.steps);self.answer('victim')
   if p==0:
    i=next(i for i in range(start,len(self.steps)) if self.steps[i][0]=='resolve_response');self.steps.insert(i,('choose_zone_card','','','',p,self.rows['Mountain']['csvid'],0,0,0))
  else:self.settle_source()
  if 0 in modes:
   hand=[r for r,o in self.objects.items() if o['player']==p and o['zone']=='hand']
   for r in hand:self.move(r,'graveyard')
   self.draw(p,len(hand))
  if 1 in modes and k!='lost_creature':self.damage['victim']=4
  if 2 in modes:self.life[q]-=3
  self.done()
 def primal(self):
  p,q,k=self.owner,self.foe,self.mode_key;modes=[1,3] if k=='lost_only_target' else [int(k[-2]),int(k[-1])];targets=[]
  if 0 in modes and p==0:targets.append(('player',p))
  if 1 in modes and p==0:targets.append(('target','noncreature'))
  if 2 in modes and (p==0 or k=='pair12'):targets.append(('player',p))
  if not self.pending(modes,targets):return
  if 3 in modes and k!='lost_only_target':self.emit('choose_zone_card',player=p,value=self.rows['Sage of Lat-Nam']['csvid'])
  if k=='lost_only_target':
   # Boomerang's mandatory target is consumed during its actual cast. Only
   # after that cast can an optional search on the original spell resolve.
   self.fund(p,self.cost('answer'));self.emit('choose_target',ref='noncreature',player=p);self.emit('cast_response',ref='answer',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=2);self.emit('choose_optional_zone',player=p,value=self.rows['Forest']['csvid']);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard');self.move('noncreature','hand');self.emit('assert_forced_zone_choices',value=0);self.emit('assert_shuffle_count',player=p,value=0);self.done();return
  # Shuffles make order nondeterministic: retain exact identities/multiplicity,
  # and only omit an ordered-top observer after an actually selected shuffle.
  self.settle_source()
  if 0 in modes:self.life[p]+=7
  if 1 in modes:self.to_top('noncreature')
  if 2 in modes:self.move('grave','library');self.library[p].append('grave')
  if 3 in modes:self.move('found','hand')
  if 2 in modes or 3 in modes:self.emit('assert_shuffle_count',player=p,value=int(2 in modes)+int(3 in modes));self.unordered.add(p)
  self.done()
 def profane(self):
  p,q,k=self.owner,self.foe,self.mode_key;modes=[0,3] if k.startswith('fear') else [0,2] if k in ('xzero','lost_shrink') else [int(k[-2]),int(k[-1])];targets=[]
  if 0 in modes and p==0:targets.append(('player',q))
  if 1 in modes and p==0:targets.append(('grave','corpse'))
  if 2 in modes:targets.append(('target','victim'))
  if 3 in modes and self.x:
   targets.append(('target','ally'))
   if self.x>1:targets.append(('target','ally2'))
  if not self.pending(modes,targets):return
  if k=='lost_shrink':self.answer('victim')
  else:self.settle_source()
  if 0 in modes:self.life[q]-=self.x
  if 1 in modes:
   self.rebind('corpse',p)
   if k=='pair13':
    # Native returns a second Sage after the older ally. Rebind the new
    # permanent, not the older Sage which the later combat actually taps.
    x=list(self.steps[-1]);assert x[0]=='bind_permanent_copy' and x[1]=='corpse';x[7]=1;self.steps[-1]=tuple(x)
  if 2 in modes and k!='lost_shrink':
   self.buffs['victim']=(-self.x,-self.x)
   if self.stats('victim')[1]<=0:self.die('victim')
  self.done()
  if 3 in modes and self.x:
   self.emit('begin_attackers');self.emit('attack',ref='ally',value=1);self.tapped['ally']=1;self.emit('finish_attackers');self.resolve_plain();self.emit('begin_blockers');self.emit('block',ref='blocker' if k.startswith('fear') else 'victim',other='ally',value=int(k.startswith('fear')));self.done()
 def copy_token(self,original,artifact,total=None):
  o=self.objects[original];r='copy'+original+('2' if 'copy'+original in self.objects else '');name=o['name'];self.objects[r]=dict(name=name,player=self.owner,zone='battlefield');self.owners[r]=self.owner;self.tapped[r]=0
  if self.creature(original):a,b=self.stats(original);self.token_meta[r]=dict(power=a,toughness=b,color=sum({'B':2,'U':4,'G':8,'R':16,'W':32}[v] for v in self.oracle[name]['colors']))
  count=sum(x['name']==name and x['zone']=='battlefield' and x['player']==self.owner for x in self.objects.values());self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=self.rows[name]['csvid'],value=count if total is None else total);self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows[name]['csvid'],index=count-1);self.emit('assert_matching_permanents',player=self.owner,index=self.rows[name]['csvid'],prop='token',value=1);self.emit('assert_matching_permanents',player=self.owner,index=self.rows[name]['csvid'],prop='artifact',value=int(artifact or 'Artifact' in self.oracle[name]['type_line']))
 def artistry(self):
  k=self.mode_key;modes=[0] if k=='artifact' else [1] if k=='creature' else [0,1];creature='artifact' if k=='same' else 'creature';targets=[]
  if 0 in modes:targets.append(('target','artifact'))
  if 1 in modes:targets.append(('target',creature))
  if not self.pending(modes,targets):return
  if k.startswith('lost_'):self.answer(k[5:])
  else:self.settle_source()
  if 0 in modes and k!='lost_artifact':self.copy_token('artifact',False,total=2 if k=='same' else None)
  if 1 in modes and k!='lost_creature':self.copy_token(creature,True)
  self.done()
 def assert_top(self,seat):
  if seat not in self.unordered:super().assert_top(seat)
 def run(self):
  self.unordered=set();self.begin()
  if self.mode=='short':
   fee=self.payment();fee[next(i for i,x in enumerate(fee) if x)]-=1
   if self.csvid==PROFANE:fee=[0,1,0,0,0,0]
   self.fund(self.owner,fee);self.emit('cast',ref='source',value=0);self.done();return
  method={BLESS:self.bless,GRACE:self.grace,MALEV:self.malev,BRUTAL:self.brutal,DEFIANT:self.defiant,PRIMAL:self.primal,PROFANE:self.profane,ART:self.artistry}[self.csvid]
  if self.mode=='replay':
   cut=len(self.steps);method();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:method()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='nonrepeating_selected_modes_typed_extra_costs')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o):raise ValueError('Exact whole pinned modal-set pilot required')
 return parameters(o,c)
def variants(shape):return [m+'_'+str(p) for m in MODES[shape['csvid']] for p in (0,1) if not(p==1 and (shape['csvid'],m) in HUMAN_ONLY)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));shape=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not shape or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),shape) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(shape)):raise ValueError('Exact explicit modal-set declaration required')
 return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def operations(raw):
 for x in raw:
  if x[0]=='choose_x':yield step('choose_x',player=x[4],value=x[5])
  else:yield from inherited_operations([x])
def expand(name,c,d,shape,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped' if flags==8 else 'tapped']} if z==1 else {})) for r,p,z,i,flags in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out


# Disjoint followers: accepted pilot model/metadata prefix remains byte-exact.
_PilotBoard=Board
_PILOT_CLASSIFY,_PILOT_VARIANTS=classify,variants
import modal_selected_effect_sets_followers as followers
GAPS.update(followers.GAPS)

def Board(c,*args,**kwargs):return (followers.Board if c in followers.MODES else _PilotBoard)(c,*args,**kwargs)

def classify(o,c):
 if c not in followers.MODES:return _PILOT_CLASSIFY(o,c)
 p=profiles()['sources'].get((o or {}).get('name'))
 if not p or p['registry']['csvid']!=c or not exact(p['oracle'],o):raise ValueError('Exact whole pinned modal-set follower required')
 return parameters(o,c)

def variants(shape):
 c=shape['csvid']
 if c not in followers.MODES:return _PILOT_VARIANTS(shape)
 return [mode+'_'+str(p) for mode in followers.MODES[c] for p in (0,1) if not(p==1 and (c,mode) in followers.HUMAN_ONLY)]
