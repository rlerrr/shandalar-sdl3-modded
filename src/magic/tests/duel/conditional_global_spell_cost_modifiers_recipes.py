"""Actual conditional global cost providers with independent printed wallets."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle,COLORS

FAMILY='conditional_global_spell_cost_modifiers';PREFIX='ConditionalGlobalSpellCostModifiersRecipe';SEED=9026
PROFILE=Path(__file__).with_name('data')/'conditional_global_spell_cost_modifiers_wave9_profiles.json'
GRID,SPHERE,CONDUIT,SEAL=1012,6983,15299,15540
SOURCES=(GRID,SPHERE,CONDUIT,SEAL)
VARIANTS={GRID:('taxed_0','taxed_1'),SPHERE:('floor_0','floor_1'),CONDUIT:('first_0',),SEAL:('colors_0',)}
GAPS=['Sparse paid-effect controls calibrate four distinct global cost paths before a full matrix. Whole pinned Oracle/source/witness records remain authoritative; these are not whole pilot closure.',
 'Defense Grid uses legal off-turn Instants from each actual opposing payer and normal own-turn fees; no off-turn Sorcery bypass is treated as legality.',
 'Conduit uses actual paid cast/tutor/shuffle/top card and real scheduled-turn first/second creature casts. Fixture reconciliation creates the real RulesEngine from the source category12. No history, trap or counter is injected.',
 'Seal uses only actual Human0 offered different-color choices. Native AI derives its second color from a policy choice, so artificial two-color AI equivalence remains held; opponent spell scope is a later real negative.',
 'Source removal, multiple providers, shortages/type/scope edges, actual Trinisphere tap/floor interactions and responses/replay remain later matrix intentions. Arbitrary X/hybrid/alternate cost layering and unoffered AI decisions stay held. No inferred known signatures.']

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())

def classify(r,c):
 pin=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r['layout']!='normal':raise ValueError('whole pinned global cost provider required')
 return dict(csvid=c,model={GRID:'symmetric_offturn_generic_plus_three',SPHERE:'symmetric_untapped_total_mana_floor_three',CONDUIT:'own_first_creature_generic_minus_two_with_cast_tutor',SEAL:'own_generic_minus_one_per_selected_matching_color'}[c],printed_cost=r['mana_cost'],base=cost_from_oracle(r),oracle_text=r['oracle_text'],keywords=r['keywords'],power=r.get('power'),toughness=r.get('toughness'))

def variants(s):return list(VARIANTS[s['csvid']])

def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact global cost provider control scope required')

def spec(d,r):
 pin=profiles()['sources'].get(r.get('name','')) if r else None
 if not pin:raise ValueError('pinned source required')
 s=classify(r,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact version2 global provider declaration required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)

def validate_witnesses(o,rows):
 pin=profiles()
 if set(pin)!={'sources','witnesses'} or {v['registry']['csvid'] for v in pin['sources'].values()}!=set(SOURCES):raise ValueError('complete four-source provider profile required')
 for n,v in (pin['sources']|pin['witnesses']).items():
  if not exact(v,dict(oracle=o.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or o[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in pin['sources']:classify(o[n],rows[n]['csvid'])

class Board(PaidBoard):
 def build(self):
  self.ordered=[True,True];self.top=[None,None];p,q,c=self.owner,self.foe,self.csvid
  for a in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'deck_{a}_{i}',n,a,'library')
  if c==GRID:
   self.add('taxed','Lightning Bolt',q,'hand');self.add('own_turn','Lightning Bolt',p,'hand')
  elif c==SPHERE:
   self.add('cheap','Lightning Bolt',p,'hand');self.add('three','Divination',p,'hand')
  elif c==CONDUIT:
   for i,n in enumerate(('Myr Enforcer','Spined Wurm','Spellbook')):self.add('search_'+str(i),n,p,'library')
   self.add('first','Hill Giant',p,'hand');self.add('second','Rumbling Baloth',p,'hand')
  elif c==SEAL:
   self.add('two_colors','Assault Zeppelid',p,'hand');self.add('one_color','Runeclaw Bear',p,'hand')

 def state(self):
  self.emit('assert_unused_choices',value=0);universe=sorted({self.rows[o['name']]['csvid'] for o in self.objects.values()})
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],'hand' if o['zone']=='pending' else o['zone']) for o in self.objects.values() if o['player']==p)
   self.emit('assert_zone',player=p,zone=0,value=sum(o['player']==p and o['zone'] in ('hand','pending') for o in self.objects.values()))
   for c in universe:
    for z,num in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=num,index=c,value=counts[c,z])
   if self.ordered[p]:
    for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
   elif self.top[p]:self.emit('assert_zone_card',player=p,zone=2,index=0,value=self.rows[self.objects[self.top[p]]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    self.observe(r,'power',int(rec['power']));self.observe(r,'toughness',int(rec['toughness']));self.observe(r,'damage',0)

 def cast(self,r,fee,*,recipient=None,source=False):
  p=self.objects[r]['player'];self.fund(p,fee)
  if source and self.csvid==CONDUIT:
   self.emit('observe_search_filters',value=1);self.emit('choose_dialog',player=p,value=0);self.emit('choose_zone_card',player=p,value=self.rows['Myr Enforcer']['csvid'])
  if recipient is not None:self.emit('choose_player',player=p,value=recipient)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending');self.emit('assert_stack',value=1)
  if source and self.csvid==CONDUIT:
   self.shuffles[p]+=1;self.ordered[p]=False;self.top[p]='search_0';self.library[p].remove('search_0');self.library[p].insert(0,'search_0')
  self.state();self.emit('announce_spell',ref=r)
  if source and self.csvid==SEAL:
   self.emit('choose_color',player=p,value=COLORS['G']);self.emit('choose_color',player=p,value=COLORS['U'])
  self.settle()
  permanent=any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Creature','Artifact','Enchantment','Planeswalker'))
  self.move(r,'battlefield' if permanent else 'graveyard')
  if permanent:self.tapped[r]=False;self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  if self.objects[r]['name']=='Lightning Bolt':self.life[recipient]-=3
  if self.objects[r]['name']=='Divination':self.draw(p,2)
  self.state()

 def advance(self,actor):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_scheduled_turn',value=actor);self.current=actor;self.emit('untap_step',player=actor);self.emit('turn',player=actor)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==actor:self.tapped[r]=False

 def run(self):
  self.begin();self.cast('source',self.cost('source'),source=True);p,q,c=self.owner,self.foe,self.csvid
  if c==GRID:
   self.cast('taxed',[3,0,0,0,1,0],recipient=p);self.cast('own_turn',[0,0,0,0,1,0],recipient=q)
  elif c==SPHERE:
   self.cast('cheap',[2,0,0,0,1,0],recipient=q);self.cast('three',[2,0,1,0,0,0])
  elif c==CONDUIT:
   self.advance(q);self.advance(p);self.cast('first',[1,0,0,0,1,0]);self.cast('second',[2,0,0,2,0,0])
  elif c==SEAL:
   self.cast('two_colors',[0,0,1,1,0,0]);self.cast('one_color',[0,0,0,1,0,0])

def trial(c,n,v,rows,o):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,o);b.run();return b

def expand(n,c,d,s,chosen,rows,o):
 require_variants(s,chosen);validate_witnesses(o,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v in chosen:
  b=trial(c,n,v,rows,o);out.append(dict(name=f'{PREFIX}_{c}_{v}',card=n,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS if v in CONTROL_VARIANTS[c] else MATRIX_GAPS))))
 return out


CONTROL_VARIANTS={c:tuple(v) for c,v in VARIANTS.items()}
_control_trial=trial
COMMON=('normal_0','short_0','wrong_color_0','remove_0','two_sources_0','counter_provider_0','replay_0')
EXTRA={GRID:('foe_turn_0','land_0','target_creature_0','opponent_normal_0','short_1','wrong_color_1','counter_probe_0'),
 SPHERE:('zero_0','colored_three_0','above_floor_0','tap_0','untap_floor_0','opponent_0','target_creature_0'),
 CONDUIT:('same_turn_0','noncreature_first_0','counter_first_0','opponent_0','decline_0','fail_to_find_0','no_match_0','filter_0','put_not_cast_0'),
 SEAL:('one_chosen_0','one_of_two_0','unrelated_0','colorless_0','floor_0','other_pair_0','opponent_0','target_spell_0')}
VARIANTS={c:CONTROL_VARIANTS[c]+COMMON+EXTRA[c] for c in SOURCES}
MATRIX_GAPS=['Whole pinned Oracle is authoritative. Every cost expectation is independently calculated from printed fees, actual active providers and actual turn/cast history; no raw CAN_CAST or source cost query is used.',
 'Actual paid normal/countered casts, source removal, multiple sources, colored shortages, replay and legal caster/turn scopes are exercised. Real land play is not a spell. Off-turn Sorcery/Creature rejection through bare cast remains outside this transport.',
 'Trinisphere tap state comes from paid Relic Barrier and actual activation, with floor restoration through genuine scheduled turn/untap. No synthetic tap, reduction, history or color-mask field is supplied.',
 'Conduit has real cast tutor, accept/decline/fail-to-find and actual offered filter mask, first/second/countered-first/noncreature history and real paid Zombify entry. Human TUTOR_DECK directly puts the selected iid on top; independent public reveal-notice visibility lacks an observer and remains an explicit printed-rider gap, with no inferred known.',
 'Seal retains actual Human0 different-color menus, matching-color count rather than symbol count, normal enemy fees and actual targeted spell effect. Native AI auto-selected/derived color pair remains held; no AI strategy or unoffered intent is forced.',
 'Arbitrary X/hybrid/alternate-payment order under Trinisphere, interrupted nested tutor timing and unsupported public-information notices remain drafts. Unused choices, invalid protocols and observer sentinels cannot become known failures.']

class MatrixBoard(Board):
 def build(self):
  self.ordered=[True,True];self.top=[None,None];self.history_count=[0,0];self.color_pairs={};self.damage={};p,q,c,m=self.owner,self.foe,self.csvid,self.mode
  for a in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'deck_{a}_{i}',n,a,'library')
  if c==GRID:
   self.add('probe','Lightning Bolt',p if m=='foe_turn' else q,'hand')
   if m=='land':self.add('land','Forest',p,'hand')
  elif c==SPHERE:
   name={'zero':'Spellbook','colored_three':'Leatherback Baloth','above_floor':'Hill Giant'}.get(m,'Lightning Bolt');self.add('probe',name,q if m=='opponent' else p,'hand')
   if m in ('tap','untap_floor'):self.add('tapper','Relic Barrier',p,'hand')
  elif c==CONDUIT:
   if m!='no_match':self.add('search_0','Myr Enforcer',p,'library')
   for i,n in enumerate(('Spined Wurm','Spellbook')):self.add('search_wrong_'+str(i),n,p,'library')
   if m=='filter':
    for i,n in enumerate(("Ulamog's Crusher",'Wurmcoil Engine','Scaled Wurm','Spine of Ish Sah')):self.add('filter_'+str(i),n,p,'library')
   self.add('probe','Hill Giant',q if m=='opponent' else p,'hand')
   if m=='counter_first':self.add('after_counter','Rumbling Baloth',p,'hand')
   if m=='noncreature_first':self.add('history','Reach Through Mists',p,'hand')
   if m=='put_not_cast':
    self.setup[0]=('source',p,ZONES['graveyard'],c,0);self.objects['source']['zone']='graveyard';self.add('raiser','Zombify',p,'hand')
  elif c==SEAL:
   name={'one_chosen':'Rumbling Baloth','one_of_two':'Raging Kavu','unrelated':'Hill Giant','colorless':'Millstone','floor':'Elvish Mystic','target_spell':'Unsummon','two_sources':'Simic Sky Swallower'}.get(m,'Assault Zeppelid');self.add('probe',name,q if m=='opponent' else p,'hand')
  if m=='two_sources':self.add('second_source',self.name,p,'hand')
  if m=='remove':self.add('removal','Murder' if c==CONDUIT else 'Naturalize',p,'hand')
  if m in ('counter_provider','counter_probe','counter_first'):self.add('answer','Counterspell',q if c!=GRID or m!='counter_probe' else p,'hand')
  if m in ('target_creature','target_spell'):self.add('victim','Runeclaw Bear',p if c==GRID else q,'battlefield')

 def state(self):
  start=len(self.steps);super().state()
  for i in range(start,len(self.steps)):
   s=self.steps[i]
   if s[0]=='assert_card' and s[3]=='damage':self.steps[i]=(*s[:5],self.damage.get(s[1],0),*s[6:])

 def printed_fee(self,r):
  rec=self.oracle[self.objects[r]['name']];return list(ZERO) if rec['mana_cost']=='{0}' else cost_from_oracle(rec)

 def fee(self,r):
  rec=self.oracle[self.objects[r]['name']];caster=self.objects[r]['player'];fee=self.printed_fee(r);creature='Creature' in rec['type_line'];minimum=False
  for provider,obj in self.objects.items():
   if obj['zone']!='battlefield' or obj['name']!=self.name:continue
   if self.csvid==GRID and caster!=self.current:fee[0]+=3
   elif self.csvid==SPHERE and not self.tapped[provider]:minimum=True
   elif self.csvid==CONDUIT and caster==obj['player'] and creature and self.history_count[caster]==0:fee[0]-=2
   elif self.csvid==SEAL and caster==obj['player']:fee[0]-=len(set(rec['colors'])&set(self.color_pairs[provider]))
  fee[0]=max(0,fee[0])
  if minimum:fee[0]=max(fee[0],3-sum(fee[1:]))
  return fee

 def draw(self,p,count=1):
  for _ in range(count):
   if not self.ordered[p]:assert self.top[p] is not None,'unsupported unknown shuffled draw';self.top[p]=None
   self.move(self.library[p][0],'hand')

 def tutor_choice(self,source):
  p=self.objects[source]['player'];decline=self.mode=='decline' or source!='source';self.emit('observe_search_filters',value=1);self.emit('choose_dialog',player=p,value=int(decline))
  if decline:return None
  if self.mode in ('fail_to_find','no_match'):self.emit('choose_optional_zone',player=p,value=self.rows['Myr Enforcer']['csvid']);return 'empty'
  chosen='filter_0' if self.mode=='filter' else 'search_0';self.emit('choose_zone_card',player=p,value=self.rows[self.objects[chosen]['name']]['csvid']);return chosen

 def cast(self,r,fee=None,*,target=None,recipient=None,source=False,denied=False,countered=False,grave=None):
  p=self.objects[r]['player'];expected=self.fee(r);budget=list(expected if fee is None else fee);self.fund(p,budget);choice=None
  if source and self.csvid==CONDUIT and not denied:choice=self.tutor_choice(r)
  if not denied:
   if target:self.emit('choose_target',ref=target,player=p)
   if recipient is not None:self.emit('choose_player',player=p,value=recipient)
   if grave:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[grave]['name']]['csvid'])
  self.emit('cast',ref=r,value=int(not denied));self.emit('require_card',ref=r,prop='in_hand',value=int(denied));self.emit('assert_stack',value=int(not denied))
  if denied:self.state();return
  self.pools[p]=[a-b for a,b in zip(budget,expected)];assert min(self.pools[p])>=0;self.move(r,'pending')
  if 'Creature' in self.oracle[self.objects[r]['name']]['type_line']:self.history_count[p]+=1
  if choice is not None:
   self.shuffles[p]+=1;self.ordered[p]=False;self.top[p]=None if choice=='empty' else choice
   if choice!='empty':self.library[p].remove(choice);self.library[p].insert(0,choice)
  self.state();self.emit('announce_spell',ref=r)
  if countered:
   a=self.objects['answer']['player'];wallet=self.fee('answer');self.fund(a,wallet);self.emit('cast_response',ref='answer',value=1);self.emit('require_card',ref='answer',prop='in_hand',value=0);self.pools[a]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move(r,'graveyard');self.emit('assert_stack',value=0);self.state();return
  if source and self.csvid==SEAL:
   pair=('B','W') if self.mode=='other_pair' else ('G','U')
   for color in pair:self.emit('choose_color',player=p,value=COLORS[color])
   self.color_pairs[r]=pair
  self.settle();rec=self.oracle[self.objects[r]['name']];permanent=any(t in rec['type_line'] for t in ('Creature','Artifact','Enchantment','Planeswalker'));self.move(r,'battlefield' if permanent else 'graveyard')
  if permanent:self.tapped[r]=False;self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid'],index=1 if r=='second_source' else 0)
  name=self.objects[r]['name']
  if name=='Lightning Bolt':
   if target:self.move(target,'graveyard')
   else:self.life[recipient]-=3
  if name=='Reach Through Mists':self.draw(p)
  if name=='Divination':self.draw(p,2)
  if name in ('Naturalize','Murder'):self.move(target,'graveyard')
  if name=='Unsummon':self.move(target,'hand');self.emit('bind_hand_copy',ref=target,player=self.true_owner[target],value=self.rows[self.objects[target]['name']]['csvid'])
  if name=='Zombify':self.move(grave,'battlefield');self.tapped[grave]=False;self.emit('bind_permanent_copy',ref=grave,player=p,value=self.rows[self.objects[grave]['name']]['csvid'])
  self.state()

 def advance(self,actor):
  super().advance(actor);self.history_count=[0,0];self.damage.clear()

 def fresh_turn(self):self.advance(self.foe);self.advance(self.owner)

 def probe(self,*,denied=False,countered=False,budget=None):
  obj=self.objects['probe'];name=obj['name'];target='victim' if self.mode in ('target_creature','target_spell') else None;recipient=self.owner if obj['player']==self.foe else self.foe
  self.cast('probe',budget,target=target,recipient=recipient if name=='Lightning Bolt' and not target else None,denied=denied,countered=countered)

 def tap_source(self):
  self.cast('tapper');self.emit('choose_target',ref='source',player=self.owner);self.emit('activate',ref='tapper',value=1);self.tapped['tapper']=True;self.emit('assert_stack',value=1);self.state();self.settle();self.tapped['source']=True;self.state()

 def run(self):
  self.begin();c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m=='normal':self.probe();self.cast('source',source=True);return
  if m=='put_not_cast':
   self.emit('prepare_graveyard_abilities');self.cast('raiser',grave='source');self.probe();return
  self.cast('source',source=True,countered=m=='counter_provider')
  if m=='counter_provider':self.probe();return
  if m=='two_sources':self.cast('second_source',source=True)
  if m=='remove':self.cast('removal',target='source');self.probe();return
  if c==CONDUIT:
   if m=='filter':
    for name,legal in (("Ulamog's Crusher",1),('Myr Enforcer',1),('Wurmcoil Engine',0),('Scaled Wurm',0),('Spine of Ish Sah',0),('Forest',0)):self.emit('assert_offered_legal_card',index=self.rows[name]['csvid'],value=legal)
   if m=='opponent':self.advance(q)
   elif m!='same_turn':self.fresh_turn()
   if m=='noncreature_first':self.cast('history')
   if m=='counter_first':self.probe(countered=True);self.cast('after_counter');return
  if c==GRID:
   if m in ('foe_turn','opponent_normal'):self.advance(q)
   if m=='land':self.emit('play_land',ref='land',value=1);self.move('land','battlefield');self.tapped['land']=False;self.emit('bind_permanent_copy',ref='land',player=p,value=self.rows['Forest']['csvid']);self.state();return
  if c==SPHERE and m in ('tap','untap_floor'):
   self.tap_source()
   if m=='untap_floor':self.fresh_turn()
  if c==SEAL and m=='opponent':self.advance(q)
  if m in ('short','wrong_color'):
   budget=self.fee('probe');i=next(i for i,v in enumerate(budget) if v and (m=='short' or i))
   budget[i]-=1
   if m=='wrong_color':budget[0]+=1
   self.probe(denied=True,budget=budget);return
  self.probe(countered=m=='counter_probe')


def trial(c,n,v,rows,o):
 if v in CONTROL_VARIANTS[c]:return _control_trial(c,n,v,rows,o)
 mode,p=v.rsplit('_',1);b=MatrixBoard(c,n,mode,int(p),rows,o);b.run()
 if mode=='replay':
  blank=('','','',0,0,0,0,0);run=list(b.steps);b.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
 return b
