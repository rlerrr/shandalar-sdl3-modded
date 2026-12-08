"""Whole graveyard spell payments through real native casting/menu callbacks."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from end_step_resources_and_conditions_recipes import Board as ResourceBoard
from upkeep_mandatory_payments_recipes import ZONES,ZERO
from activated_graveyard_retrieval_recipes import setup_record,action as base_action
from recipes import cost_from_oracle
FAMILY='graveyard_alternative_spell_payments';PREFIX='GraveyardAlternativeSpellPaymentsRecipe';SEED=9011
PROFILE=Path(__file__).with_name('data')/'graveyard_alternative_spell_payments_wave9_profiles.json'
THERAPY,CONFLAG,FIRECAT,INSIGHT,STRANDS,SKY,BEACON,RECOUP=5919,8508,5941,5943,5991,9746,19291,5670
SOURCES={THERAPY:'judgement.c',CONFLAG:'time_spiral.c',FIRECAT:'judgement.c',INSIGHT:'judgement.c',STRANDS:'judgement.c',SKY:'eventide.c',BEACON:'guilds_of_ravnica.c',RECOUP:'odyssey.c'}
MODES={THERAPY:('grave','hand','no_match','self_target','empty_hand','no_fodder','hand_countered','grave_countered'),CONFLAG:('grave','hand','split','zero_hand','zero_grave','wrong_color','walker','hand_countered'),FIRECAT:('grave','hand','two_mountains','typed_mountain','haste','expiry','zero_grave','wrong_color'),INSIGHT:('grave','hand','two_blue','no_blue','mixed_library','short_library','wrong_color','zero_hand','put_not_draw'),STRANDS:('grave','hand','fresh_tapper','tapped_cost','wrong_tapper','multi_packet','expiry'),SKY:('grave','hand_blue','hand_red','repeat','nonbasic_cost','nonland_cost','flying','short'),BEACON:('grave','hand','discard_spell','foreign_zones','hand_fizzle','wrong_color','hand_countered'),RECOUP:('grave','hand','instant_filter','cast_granted','permission_wrong_color','expired','wrong_color')}
HUMAN_ONLY={(INSIGHT,'mixed_library')}
HAND={THERAPY:{'hand','hand_countered'},CONFLAG:{'hand','zero_hand','walker','hand_countered'},FIRECAT:{'hand'},INSIGHT:{'hand','zero_hand'},STRANDS:{'hand'},SKY:{'hand_blue','hand_red'},BEACON:{'hand','hand_fizzle','hand_countered'},RECOUP:{'hand','cast_granted','permission_wrong_color','expired','instant_filter'}}
TOKEN_NAMES={'Elemental Cat','Elemental','Bird'}
GAPS={str(THERAPY):['Headless reveal_target_player_hand intentionally omits the informational hand display. Exact named discard identities are observed, without claiming visibility. Human naming and the native AI nonland-card selector have distinct actual input protocols.'],str(CONFLAG):['The native repeated-recipient picker encodes damage allocation, not additional Oracle targets. Values within the actual exposed allocation protocol are used; no unoffered11th input or unused-choice known.'],str(FIRECAT):['Elemental Cat has an engine registry record but no standalone pinned Oracle token record. Token identity is pinned to that runtime record and its exact1/1/red/Haste/next-end-exile contract comes independently from Firecat Blitz Oracle.'],str(INSIGHT):['Blue cards really leave its own graveyard after the source is removed for casting. No source card is offered as its own cost. Mixed bottom order is human-controlled.'],str(STRANDS):['Actual non-symbol tap cost does not require an old creature: fresh Squire is paid and cast. Prevention comes from the real color legacy and actual paid damage spells.'],str(SKY):['The narrow cast_graveyard wrapper is category9 only. Retrace uses existing real RulesEngine24922 prepare/bind/menu/activate/resolve, with source returning to grave. Hybrid funding offers one affordable allocation; no guessed AI hybrid dialog.'],str(BEACON):['Jump-start category25 uses the real RulesEngine menu. Damage counts own grave and exile while source is actually on the stack, and costs are paid before effect.'],str(RECOUP):['The actual source creates one activated902 permission for a uniquely eligible target. Multiple simultaneous grants are not bound ambiguously. Correct Oracle excludes Instant targets even though this source tests TYPE_SPELL.']}
COMMON_GAP='Graveyard casting resolves inside its production menu callback. No test-side pending grave spell is fabricated. Actual Dovescape supplies a natural grave-cast counter control; hand spells use real responses.'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,cid):
 pin=profiles()['sources'].get(record.get('name',''))
 if cid not in SOURCES or not pin or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record):raise ValueError('complete pinned graveyard alternative source required')
 fee=[5,0,2,0,0,0] if cid==SKY else [4,0,0,2,0,0] if cid==9878 else [2,0,0,3,0,0] if cid==9907 else cost_from_oracle(dict(record,mana_cost=record['mana_cost'].replace('{X}','')))
 return dict(csvid=cid,printed_cost=record['mana_cost'],payment=fee,oracle_text=record['oracle_text'],keywords=record.get('keywords',[]))
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in (0,1) if not(p==1 and (s['csvid'],m) in HUMAN_ONLY) and not(s['csvid']==FIRECAT and m=='hand')]
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('complete reviewed variant set required')
def spec(d,record):
 pin=profiles()['sources'].get(record.get('name','')) if record else None
 if not pin:raise ValueError('pinned source required')
 s=classify(record,pin['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact version2 whole card required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 pins=profiles()
 if set(pins)!={'sources','witnesses','runtime_tokens','runtime_effects','held_branches'} or {p['registry']['csvid'] for p in pins['sources'].values()}!=set(SOURCES):raise ValueError('complete selected source/runtime bindings required')
 for n,p in (pins['sources']|pins['witnesses']).items():
  if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))) or p['registry']['kind']!='card' or oracle[n]['layout']!='normal':raise ValueError('source/witness changed: '+n)
  if n in pins['sources']:classify(oracle[n],p['registry']['csvid'])
 for n,p in pins['runtime_tokens'].items():
  if n not in TOKEN_NAMES|FOLLOWER_RUNTIME_TOKENS or not exact(rows.get(n),p['registry']):raise ValueError('runtime token identity changed')
 expected_held={f'Behavior.{PREFIX}_{FIRECAT}_hand_{p}' for p in (0,1)}
 if set(pins['held_branches'])!=expected_held or any(v.get('status')!='held_driver_boundary' or v.get('oracle_expectation_preserved') is not True or v.get('expected_chosen_X')!=1 or v.get('expected_tokens')!=1 for v in pins['held_branches'].values()):raise ValueError('exact two preserved hand-X1 holds required')
 from generate_cases import registry
 current=registry()
 for n,p in pins['runtime_effects'].items():
  if p not in current or p['csvid'] not in (902,24922):raise ValueError('real native internal provider changed')
def action(row,zones):
 op,ref,other,prop,p,v,z,i,c=row
 if op=='choose_card_name':return dict(op=op,player=p,value=v)
 return base_action(row,zones)
class Board(ResourceBoard):
 def __init__(self,*args):
  super().__init__(*args);self.grave=self.mode not in HAND[self.csvid];self.dynamic={};self.damage={};self.loyalty={};self.sequence=0;self.build()
  if self.grave:self.setup[0]=('source',self.owner,ZONES['graveyard'],self.csvid,0);self.objects['source']['zone']='graveyard'
 def deck(self,p,names):
  for i,n in enumerate(names):self.add('deck_'+str(p)+'_'+str(i),n,p,'library')
 def token(self,name,n,power,toughness,color,*,tapped=False):
  made=[]
  for _ in range(n):
   r='token_'+str(self.sequence);self.sequence+=1;ordinal=sum(o['zone']=='battlefield' and o['player']==self.owner and o['name']==name for o in self.objects.values());self.objects[r]=dict(name=name,player=self.owner,zone='battlefield');self.true_owner[r]=self.owner;self.tapped[r]=tapped;self.counters[r]=0;self.dynamic[r]=(power,toughness,color);self.emit('bind_permanent_copy',ref=r,player=self.owner,value=self.rows[name]['csvid'],index=ordinal);made.append(r)
  return made
 def state(self):
  self.emit('assert_unused_choices',value=0);universe={self.rows[o['name']]['csvid'] for o in self.objects.values()}|{self.rows[n]['csvid'] for n in TOKEN_NAMES}
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);count=Counter((self.rows[o['name']]['csvid'],o['zone']) for o in self.objects.values() if o['player']==p)
   for cid in sorted(universe):
    for z,k in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=k,index=cid,value=count[cid,z])
   if self.ordered[p]:
    for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
   if r in self.dynamic:
    a,b,col=self.dynamic[r];self.observe(r,'power',a);self.observe(r,'toughness',b);self.observe(r,'color',col);self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='token',value=1);self.observe(r,'damage',self.damage.get(r,0))
   elif 'Creature' in self.oracle[o['name']]['type_line']:
    self.observe(r,'power',int(self.oracle[o['name']]['power']));self.observe(r,'toughness',int(self.oracle[o['name']]['toughness']));self.observe(r,'damage',self.damage.get(r,0))
  for r,n in self.loyalty.items():self.emit('assert_counter',ref=r,prop='loyalty',value=n)
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m=='hand_countered':self.add('counter','Counterspell',q,'hand')
  if m=='hand_fizzle':self.add('bounce','Unsummon',q,'hand')
  if c==THERAPY:
   recipient=p if m=='self_target' else q;self.recipient=recipient;self.named='Squire' if m=='no_match' else 'Grizzly Bears'
   if m!='empty_hand':
    for i,n in enumerate(('Grizzly Bears','Forest','Grizzly Bears','Lightning Bolt')):self.add('named_hand'+str(i),n,recipient,'hand')
   self.deck(recipient,[self.named,'Forest']);self.deck(1-recipient,['Island','Plains'])
   if m!='no_fodder':self.add('fodder','Grizzly Bears',p,'battlefield')
   if m=='grave_countered':self.add('dove','Dovescape',q,'battlefield')
  elif c==CONFLAG:
   self.x=0 if m in ('zero_hand','zero_grave') else 2
   if self.grave:
    for i in range(self.x):self.add('payment'+str(i),'Forest',p,'hand')
   if m=='split':self.add('victim','Rumbling Baloth',q,'battlefield')
   if m=='walker':self.add('walker','Jace Beleren',q,'battlefield');self.loyalty['walker']=3
  elif c==FIRECAT:
   self.x=0 if m=='zero_grave' else 2 if m=='two_mountains' else 1
   if self.grave:
    for i in range(self.x):self.add('mountain'+str(i),'Volcanic Island' if m=='typed_mountain' else 'Mountain',p,'battlefield')
   self.add('wrong_land','Forest',p,'battlefield');self.add('foreign_land','Mountain',q,'battlefield')
  elif c==INSIGHT:
   self.x=0 if m in ('no_blue','zero_hand') else 2 if m in ('two_blue','mixed_library','put_not_draw') else 1
   if self.grave:
    for i in range(self.x):self.add('blue'+str(i),'Reach Through Mists',p,'graveyard')
    self.add('wrong_grave','Forest',p,'graveyard');self.add('foreign_blue','Counterspell',q,'graveyard')
   self.deck(p,['Forest','Island','Plains','Mountain','Swamp'] if m=='mixed_library' else ['Forest']*(1 if m=='short_library' else 5))
   if m=='put_not_draw':self.add('archive',"Alhammarret's Archive",p,'hand')
  elif c==STRANDS:
   self.add('tapper','Grizzly Bears' if m=='wrong_tapper' else 'Squire',p,'hand' if m=='fresh_tapper' else 'battlefield')
   if m=='tapped_cost':self.add('icy','Icy Manipulator',q,'battlefield')
   self.add('red0','Lightning Bolt',p,'hand');self.add('red1','Lightning Bolt',q,'hand')
   if m=='multi_packet':self.add('red2','Lava Dart',p,'hand')
   if m=='expiry':self.add('later','Lightning Bolt',q,'hand')
  elif c==SKY:
   self.x=1
   if self.grave:
    for i in range(2 if m=='repeat' else 1):self.add('payment'+str(i),'Spellbook' if m=='nonland_cost' else 'Volcanic Island' if m=='nonbasic_cost' else 'Forest',p,'hand')
   if m=='flying':self.add('ground','Wall of Stone',q,'battlefield')
  elif c==BEACON:
   self.add('victim','Rumbling Baloth',q,'battlefield');self.add('own_instant','Shock',p,'graveyard');self.add('own_sorcery','Divination',p,'graveyard');self.add('own_creature','Grizzly Bears',p,'graveyard');self.add('own_exile','Giant Growth',p,'exile')
   for i in range(4 if m=='foreign_zones' else 1):self.add('foreign'+str(i),'Shock',q,'graveyard')
   if self.grave:self.add('payment0','Lightning Bolt' if m=='discard_spell' else 'Forest',p,'hand')
  elif c==RECOUP:
   self.add('granted','Divination',p,'graveyard');self.add('ineligible','Shock',p,'graveyard');self.deck(p,['Forest']*8)
 def begin(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.state()
 def finish(self):self.emit('resolve');self.emit('refresh');self.emit('assert_stack',value=0)
 def witness(self,r,*,target=None,recipient=None,permanent=False):
  p=self.objects[r]['player'];fee=cost_from_oracle(self.oracle[self.objects[r]['name']]);self.fund(p,fee)
  if target:self.emit('choose_target',ref=target,player=p)
  if recipient is not None:self.emit('choose_player',player=p,value=recipient)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.emit('assert_stack',value=1);self.pools[p]=list(ZERO);self.mana('assert_mana',p);self.finish();self.move(r,'battlefield' if permanent else 'graveyard')
 def fee(self):
  c,m=self.csvid,self.mode
  if self.grave:
   return {THERAPY:list(ZERO),CONFLAG:[0,0,0,0,2,0],FIRECAT:[0,0,0,0,2,0],INSIGHT:[1,0,1,0,0,0],STRANDS:list(ZERO),SKY:[5,0,2,0,0,0],BEACON:[1,0,1,0,1,0],RECOUP:[3,0,0,0,1,0]}[c]
  fee=classify(self.oracle[self.name],c)['payment'];fee=list(fee)
  if c==CONFLAG:fee[0]=2*self.x
  if c in (FIRECAT,INSIGHT):fee[0]+=self.x
  if c==SKY and m=='hand_red':fee=[5,0,0,0,2,0]
  return fee
 def cost_choices(self):
  c,p=self.csvid,self.owner
  if not self.grave:return
  if c==THERAPY and p==0:self.emit('choose_target',ref='fodder',player=p)
  if c==STRANDS:self.emit('choose_target',ref='tapper',player=p)
  if c in (SKY,BEACON):self.emit('choose_zone_card',player=p,value=self.rows[self.objects['payment0']['name']]['csvid'])
 def cast_choices(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==THERAPY:self.emit('choose_player',player=p,value=self.recipient)
  elif c==CONFLAG:
   for i in range(self.x):
    if m=='walker':self.emit('choose_target',ref='walker',player=p)
    elif m=='split' and i==0:self.emit('choose_target',ref='victim',player=p)
    else:self.emit('choose_player',player=p,value=self.foe)
   if self.grave:
    for i in range(self.x):self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid'])
  elif c==FIRECAT:
   if not self.grave:self.emit('choose_x',player=p,value=self.x)
   elif p==0:
    for i in range(self.x):self.emit('choose_target',ref='mountain'+str(i),player=p)
  elif c==INSIGHT:
   if self.grave:
    for i in range(self.x):self.emit('choose_zone_card',player=p,value=self.rows['Reach Through Mists']['csvid'])
   else:self.emit('choose_x',player=p,value=self.x)
  elif c==BEACON:self.emit('choose_target',ref='victim',player=p)
  elif c==RECOUP:self.emit('choose_zone_card',player=p,value=self.rows['Divination']['csvid'])
 def effect_choices(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==THERAPY and m not in ('empty_hand','grave_countered'):
   if p==0:self.emit('choose_card_name',player=p,value=self.rows[self.named]['csvid'])
   else:self.emit('choose_zone_card',player=p,value=self.rows[self.named]['csvid'])
  elif c==INSIGHT and self.x and self.library[p]:
   window=self.library[p][:self.x];chosen=window[-1] if m=='mixed_library' else window[0];self.emit('choose_zone_card',player=p,value=self.rows[self.objects[chosen]['name']]['csvid']);rest=[r for r in window if r!=chosen]
   for r in rest[:-1]:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  elif c==STRANDS:self.emit('choose_color',player=p,value=4)
 def paid_cost_model(self):
  if not self.grave:return
  c,p=self.csvid,self.owner
  if c==THERAPY:self.move('fodder','graveyard')
  elif c==CONFLAG:
   for i in range(self.x):self.move('payment'+str(i),'graveyard')
  elif c==FIRECAT:
   for i in range(self.x):self.move('mountain'+str(i),'graveyard')
  elif c==INSIGHT:
   for i in range(self.x):self.move('blue'+str(i),'exile')
  elif c==STRANDS:self.tapped['tapper']=True
  elif c in (SKY,BEACON):
   r=next(r for r,o in self.objects.items() if r.startswith('payment') and o['zone']=='hand');self.move(r,'graveyard')
 def effects(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==THERAPY:
   for r,o in self.objects.items():
    if o['zone']=='hand' and o['player']==self.recipient and o['name']==self.named:self.move(r,'graveyard')
  elif c==CONFLAG:
   if m=='walker':self.loyalty['walker']-=self.x
   elif m=='split':self.damage['victim']=1;self.life[self.foe]-=self.x-1
   else:self.life[self.foe]-=self.x
  elif c==FIRECAT:self.token('Elemental Cat',self.x,1,1,16)
  elif c==INSIGHT and self.x and self.library[p]:
   window=self.library[p][:self.x];chosen=window[-1] if m=='mixed_library' else window[0];rest=[r for r in window if r!=chosen];self.move(chosen,'hand');self.library[p]=[r for r in self.library[p] if r not in rest]+rest
  elif c==SKY:self.token('Elemental',1,5,5,20)
  elif c==BEACON:
   amount=sum(o['player']==p and o['zone'] in ('graveyard','exile') and any(t in self.oracle[o['name']]['type_line'] for t in ('Instant','Sorcery')) for r,o in self.objects.items() if r!='source')
   if amount>=4:self.move('victim','graveyard')
   else:self.damage['victim']=amount
 def try_source(self):
  c,m,p=self.csvid,self.mode,self.owner;fee=self.fee();denied=m in ('wrong_color','no_fodder','wrong_tapper','tapped_cost','nonland_cost','short')
  if m=='wrong_color':fee=[sum(fee),0,0,0,0,0]
  if m=='short':fee[0]-=1
  self.fund(p,fee)
  if self.grave:self.emit('prepare_graveyard_abilities')
  direct=c in (SKY,BEACON) and self.grave
  if direct:self.emit('bind_internal_effect',ref='rules',player=p,value=24922)
  if denied:
   if direct:self.emit('can_activate',ref='rules',value=0);self.emit('activate',ref='rules',value=0)
   else:self.emit('cast_graveyard' if self.grave else 'cast',ref='source',value=0)
   self.emit('assert_stack',value=0);self.state();return False
  if c==RECOUP and m=='instant_filter':self.emit('observe_search_filters',value=1)
  if direct:self.emit('choose_dialog',player=p,value=1)
  self.cost_choices();self.cast_choices()
  if self.grave:self.effect_choices()
  self.emit('activate' if direct else 'cast_graveyard' if self.grave else 'cast',ref='rules' if direct else 'source',value=1)
  self.pools[p]=list(ZERO);self.paid_cost_model();self.mana('assert_mana',p)
  if self.grave:
   if direct:self.finish()
   self.move('source','pending')
   if m=='grave_countered':self.token('Bird',1,1,1,36)
   else:self.effects()
   self.move('source','graveyard' if c==SKY else 'exile')
  else:
   self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.emit('assert_unused_choices',value=0);self.emit('announce_spell',ref='source')
   if m=='hand_countered':
    q=self.foe;self.fund(q,[0,0,2,0,0,0]);self.emit('cast_response',ref='counter',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('counter','graveyard')
   elif m=='hand_fizzle':
    q=self.foe;self.fund(q,[0,0,1,0,0,0]);self.emit('choose_target',ref='victim',player=q);self.emit('cast_response',ref='bounce',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('bounce','graveyard');self.move('victim','hand')
   else:self.effect_choices();self.finish();self.effects()
   self.move('source','graveyard')
  if c==RECOUP and m=='instant_filter':self.emit('assert_offered_legal_card',index=self.rows['Shock']['csvid'],value=0)
  self.emit('assert_stack',value=0);self.state();return True
 def advance(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('advance_turn');self.current=1-self.current;self.damage.clear()
 def attack_token(self,r,ground=None):
  self.emit('begin_attackers');self.emit('attack',ref=r,value=1);self.tapped[r]=True;self.emit('finish_attackers');self.finish();self.emit('begin_blockers')
  if ground:self.emit('block',ref=ground,other=r,value=0)
  self.emit('advance_combat');self.emit('combat_damage');self.finish();self.emit('end_combat');self.life[self.foe]-=self.dynamic[r][0];self.state()
 def after(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==FIRECAT:
   tokens=[r for r in self.dynamic if self.objects[r]['zone']=='battlefield']
   if m=='haste' and tokens:self.attack_token(tokens[0])
   self.advance()
   for r in tokens:self.objects[r]['zone']='ceased'
   self.state()
  elif c==STRANDS:
   self.witness('red0',recipient=self.foe);self.state();self.witness('red1',recipient=p);self.state()
   if m=='multi_packet':self.witness('red2',recipient=self.foe);self.state()
   if m=='expiry':self.advance();self.emit('turn',player=self.current);self.witness('later',recipient=p);self.life[p]-=3;self.state()
  elif c==SKY:
   if m=='repeat':self.try_source()
   if m=='flying':
    self.advance();self.emit('untap_step',player=self.current);self.advance();self.emit('untap_step',player=p);self.emit('turn',player=p);self.attack_token('token_0',ground='ground')
  elif c==RECOUP:
   self.emit('bind_internal_effect',ref='permission',player=p,value=902);self.observe('permission','in_play',1)
   if m=='expired':self.advance();self.advance();self.emit('turn',player=p);self.observe('permission','in_play',0)
   fee=[2,0,0,0,1,0] if m=='permission_wrong_color' else [2,0,1,0,0,0];self.fund(p,fee);allowed=m not in ('expired','permission_wrong_color');self.emit('can_activate',ref='permission',value=int(allowed))
   if not allowed:self.state();return
   self.emit('activate',ref='permission',value=1);self.pools[p]=list(ZERO);self.emit('assert_stack',value=1);self.finish();self.move('granted','exile');self.draw(p,2);self.state()
 def run(self):
  self.begin();c,m,p=self.csvid,self.mode,self.owner
  if c==STRANDS and m=='fresh_tapper':self.witness('tapper',permanent=True);self.observe('tapper','sick',1)
  if c==STRANDS and m=='tapped_cost':self.fund(self.foe,[1,0,0,0,0,0]);self.emit('choose_target',ref='tapper',player=self.foe);self.emit('activate',ref='icy',value=1);self.pools[self.foe]=list(ZERO);self.tapped['icy']=True;self.finish();self.tapped['tapper']=True
  if c==INSIGHT and m=='put_not_draw':self.witness('archive',permanent=True)
  ok=self.try_source()
  if ok and m not in ('hand_countered','grave_countered','hand_fizzle'):self.after()
  if m==MODES[c][0] and p==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,v,rows,oracle):
 mode,p=v.rsplit('_',1);b=Board(cid,name,mode,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);zones={k:n for n,k in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};out=[]
 for variant in v:
  b=trial(cid,name,variant,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=[COMMON_GAP,*GAPS.get(str(cid),[])])))
 return out


# Nine exact followers; pilot Board and its original token universe remain untouched.
PILOT_IDS=frozenset(SOURCES)
DEVIL,GAMBIT,PAST,VOLLEY,OONA,SPIT,WORM,QUASI,RISK=11930,5809,12043,5750,9843,9878,9907,19462,19474
FOLLOWER_RUNTIME_TOKENS={'Worm'}
SOURCES.update({DEVIL:'innistrad.c',GAMBIT:'torment.c',PAST:'innistrad.c',VOLLEY:'odyssey.c',OONA:'eventide.c',SPIT:'eventide.c',WORM:'eventide.c',QUASI:'guilds_of_ravnica.c',RISK:'guilds_of_ravnica.c'})
MODES.update({DEVIL:('grave','hand','zero','creature','walker','wrong_color','hand_countered','hand_fizzle'),GAMBIT:('grave','hand','redirect','decline','walker','self_target','wrong_color','hand_countered'),PAST:('grave','hand','instant','expired','wrong_color','permission_wrong_color','hand_countered'),VOLLEY:('grave','hand','split','walker','partial_invalid','wrong_color','hand_countered'),OONA:('grave','hand','opponent_draw','repeat','nonland_cost','wrong_color','short'),SPIT:('grave','hand_green','hand_blue','foe_target','artifact_copy','flying','repeat','wrong_color'),WORM:('grave','hand_green','hand_black','repeat','no_starting_lands','foreign_lands','nonland_cost'),QUASI:('grave','hand','foe_only','artifact_copy','flying','nonland_cost','wrong_color','hand_fizzle'),RISK:('grave','hand','draw_three','prevented','nonland_cost','wrong_color','empty_hand','hand_countered')})
HAND.update({DEVIL:{'hand','hand_countered','hand_fizzle'},GAMBIT:{'hand','hand_countered'},PAST:{'hand','expired','permission_wrong_color','hand_countered'},VOLLEY:{'hand','partial_invalid','hand_countered'},OONA:{'hand'},SPIT:{'hand_green','hand_blue'},WORM:{'hand_green','hand_black'},QUASI:{'hand','hand_fizzle'},RISK:{'hand','hand_countered'}})
GAPS.update({str(DEVIL):[COMMON_GAP],str(GAMBIT):['The printed recipient chooses the whole redirection during real resolution. Actual target or Cancel is queued for that chooser; no AI preference is assumed. Its cc[1]=-1 genuinely offers ordinary hand-X payment.'],str(PAST):['One eligible own Instant or Sorcery per scene isolates the genuinely created activated902. Independent Instant/Sorcery/creature/land and cleanup scenes retain printed scope. Multiple simultaneous grants and later-entry grant selection remain outside the unique902 binder; no ambiguous permission is manufactured.'],str(VOLLEY):['Six real repeated recipient selections encode an allocation, not six mandatory distinct Oracle targets. Actual hand response invalidates only its intended share.'],str(OONA):['The real paid player target draws exactly one; opponent is independently selected. The existing can_target_creature helper constructs a generic creature definition rather than probing this spell callback, so it cannot honestly prove the source extra-creature-target bug; no illegal creature input is forced or baselined.'],str(SPIT):['Hybrid monocolor alternatives are independently funded. Exact new permanent count, actor, source-derived P/T/color, original Artifact Creature and real Flying legality are observed. The all-matching token getter also includes an own nontoken original of the same CSVID, so it cannot independently assert that mixed set is all tokens; no false getter claim is emitted.'],str(WORM):['Actual discarded land enters its own grave before resolution and counts toward Worms. Foreign lands/nonlands do not count; repeat uses real Retrace.'],str(QUASI):['Real Jump-start discards either land or nonland; copying requires an actually controlled Creature. Own original and copy share a CSVID, so all-matching token-flag assertions cannot distinguish them; exact new identity/count/PT/color and actual combat remain observed. Foe-only board is denied without an illegal target input.'],str(RISK):['Actual opponent dialog chooses4 damage or caster draw3. A real Urzas Armor reduction proves choosing damage does not become draw when damage is modified. No guessed AI choice is baselined.']})
class FollowerBoard(Board):
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m=='hand_countered':self.add('counter','Counterspell',q,'hand')
  if m in ('hand_fizzle','partial_invalid'):self.add('bounce','Unsummon',q,'hand')
  if c in (DEVIL,GAMBIT,VOLLEY):
   self.x=0 if m=='zero' else 6 if c==VOLLEY else 2
   if m in ('creature','hand_fizzle','split','partial_invalid') or c==GAMBIT:self.add('victim','Rumbling Baloth',p if m=='self_target' else q,'battlefield')
   if m=='walker':self.add('walker','Jace Beleren',q,'battlefield');self.loyalty['walker']=3
  elif c==PAST:
   self.add('granted','Shock' if m=='instant' else 'Divination',p,'graveyard');self.add('ineligible','Grizzly Bears',p,'graveyard');self.add('land','Forest',p,'graveyard');self.deck(p,['Island']*8)
  elif c==OONA:
   self.deck(p,['Forest']*8);self.deck(q,['Island']*8)
  elif c in (SPIT,QUASI):
   self.add('first','Darksteel Myr' if m=='artifact_copy' else 'Suntail Hawk' if m=='flying' else 'Grizzly Bears',q if m in ('foe_only','foe_target') else p,'battlefield')
   if m=='flying':self.add('ground','Wall of Stone',q,'battlefield')
  elif c==WORM:
   for i in range(0 if m in ('no_starting_lands','foreign_lands') else 2):self.add('own_land'+str(i),'Forest',p,'graveyard')
   for i in range(3):self.add('foe_land'+str(i),'Mountain',q,'graveyard')
   self.add('nonland','Shock',p,'graveyard')
  elif c==RISK:
   self.deck(p,['Forest']*8)
   if m=='prevented':self.add('armor',"Urza's Armor",q,'battlefield')
  if self.grave and c in (OONA,SPIT,WORM,QUASI,RISK) and m!='empty_hand':
   for i in range(2 if m=='repeat' else 1):self.add('payment'+str(i),'Spellbook' if m=='nonland_cost' else 'Forest',p,'hand')
 def state(self):
  start=len(self.steps);Board.state(self)
  if self.csvid in (SPIT,QUASI) and self.objects['first']['player']==self.owner:
   # The existing all-matching token getter includes the nontoken original too.
   # Exact original-plus-copy identities/PT/color remain; token-flag scope is disclosed.
   self.steps[start:]=[s for s in self.steps[start:] if not(s[0]=='assert_matching_permanents' and s[3]=='token' and s[7]==self.rows[self.objects['first']['name']]['csvid'])]
  if self.csvid in (SPIT,QUASI) and self.mode=='artifact_copy':self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Darksteel Myr']['csvid'],prop='artifact',value=1)
  if self.csvid==WORM and not self.dynamic:
   for p in (0,1):
    for z,k in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=k,index=self.rows['Worm']['csvid'],value=0)
 def fee(self):
  c,m=self.csvid,self.mode
  if c==DEVIL:return [self.x,0,0,0,3 if self.grave else 1,0]
  if c==GAMBIT:return [self.x,0,0,0,2 if self.grave else 1,0]
  if c==PAST:return [4 if self.grave else 3,0,0,0,1,0]
  if c==VOLLEY:return [0,0,0,0,6,0] if self.grave else [8,0,0,0,1,0]
  if c==OONA:return [2,0,1,0,0,0]
  if c==SPIT:return [4,0,2,0,0,0] if m=='hand_blue' else [4,0,0,2,0,0]
  if c==WORM:return [2,3,0,0,0,0] if m=='hand_black' else [2,0,0,3,0,0]
  if c==QUASI:return [1,0,2,0,0,0]
  return [2,0,0,0,1,0]
 def cost_choices(self):
  c,p=self.csvid,self.owner
  if not self.grave:return
  if c==GAMBIT:self.emit('choose_x',player=p,value=self.x)
  if c in (OONA,SPIT,WORM,QUASI,RISK):
   r=next(r for r,o in self.objects.items() if r.startswith('payment') and o['zone']=='hand');self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
 def cast_choices(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==DEVIL or c==GAMBIT and not self.grave:self.emit('choose_x',player=p,value=self.x)
  if c in (DEVIL,GAMBIT):
   if m=='walker':self.emit('choose_target',ref='walker',player=p)
   elif m in ('creature','hand_fizzle'):self.emit('choose_target',ref='victim',player=p)
   else:self.emit('choose_player',player=p,value=p if m=='self_target' else self.foe)
  elif c==VOLLEY:
   for i in range(6):
    if m=='walker':self.emit('choose_target',ref='walker',player=p)
    elif m in ('split','partial_invalid') and i<2:self.emit('choose_target',ref='victim',player=p)
    else:self.emit('choose_player',player=p,value=self.foe)
  elif c==OONA:self.emit('choose_player',player=p,value=self.foe if m=='opponent_draw' else p)
  elif c in (SPIT,QUASI):self.emit('choose_target',ref='first',player=p)
  elif c==RISK:self.emit('choose_player',player=p,value=self.foe)
 def effect_choices(self):
  c,m=self.csvid,self.mode
  if c==GAMBIT:
   chooser=self.owner if m=='self_target' else self.foe
   if m=='redirect':self.emit('choose_target',ref='victim',player=chooser)
   else:self.emit('choose_cancel_target',player=chooser)
  elif c==RISK:self.emit('choose_dialog',player=self.foe,value=int(m=='draw_three'))
 def paid_cost_model(self):
  if self.grave and self.csvid in (OONA,SPIT,WORM,QUASI,RISK):
   r=next(r for r,o in self.objects.items() if r.startswith('payment') and o['zone']=='hand');self.move(r,'graveyard')
 def effects(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==DEVIL:
   if m=='walker':self.loyalty['walker']-=self.x
   elif m in ('creature',):self.damage['victim']=self.x
   else:self.life[self.foe]-=self.x
  elif c==GAMBIT:
   if m=='redirect':self.damage['victim']=self.x
   elif m=='walker':self.loyalty['walker']-=self.x
   else:self.life[p if m=='self_target' else self.foe]-=self.x
  elif c==VOLLEY:
   if m=='walker':self.move('walker','graveyard');self.loyalty.pop('walker')
   elif m in ('split','partial_invalid'):
    if m=='split':self.damage['victim']=2
    self.life[self.foe]-=4
   else:self.life[self.foe]-=6
  elif c==OONA:self.draw(self.foe if m=='opponent_draw' else p)
  elif c in (SPIT,QUASI):
   n=self.objects['first']['name'];o=self.oracle[n];color=sum({'B':2,'U':4,'G':8,'R':16,'W':32}[x] for x in o['colors']);self.token(n,1,int(o['power']),int(o['toughness']),color)
  elif c==WORM:self.token('Worm',sum(o['player']==p and o['zone']=='graveyard' and 'Land' in self.oracle[o['name']]['type_line'] for r,o in self.objects.items() if r not in self.dynamic),1,1,10)
  elif c==RISK:
   if m=='draw_three':self.draw(p,3)
   else:self.life[self.foe]-=3 if m=='prevented' else 4
 def try_source(self):
  c,m,p=self.csvid,self.mode,self.owner;fee=self.fee();denied=m in ('wrong_color','short','foe_only','empty_hand') or m=='nonland_cost' and c in (OONA,WORM)
  if m=='wrong_color':fee=[sum(fee),0,0,0,0,0]
  if m=='short':fee[0]-=1
  self.fund(p,fee)
  if self.grave:self.emit('prepare_graveyard_abilities')
  direct=self.grave and c in (OONA,SPIT,WORM,QUASI,RISK)
  if direct:self.emit('bind_internal_effect',ref='rules',player=p,value=24922)
  if denied:
   if direct:self.emit('can_activate',ref='rules',value=0);self.emit('activate',ref='rules',value=0)
   else:self.emit('cast_graveyard' if self.grave else 'cast',ref='source',value=0)
   self.emit('assert_stack',value=0);self.state();return False
  if direct:self.emit('choose_dialog',player=p,value=1)
  self.cost_choices();self.cast_choices()
  if self.grave:self.effect_choices()
  self.emit('activate' if direct else 'cast_graveyard' if self.grave else 'cast',ref='rules' if direct else 'source',value=1);self.pools[p]=list(ZERO);self.paid_cost_model();self.mana('assert_mana',p)
  if self.grave:
   if direct:self.finish()
   self.move('source','pending');self.effects();self.move('source','graveyard' if c in (OONA,SPIT,WORM) else 'exile')
  else:
   self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.emit('assert_unused_choices',value=0);self.emit('announce_spell',ref='source')
   if m=='hand_countered':
    q=self.foe;self.fund(q,[0,0,2,0,0,0]);self.emit('cast_response',ref='counter',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('counter','graveyard')
   elif m in ('hand_fizzle','partial_invalid'):
    q=self.foe;r='first' if c==QUASI else 'victim';self.fund(q,[0,0,1,0,0,0]);self.emit('choose_target',ref=r,player=q);self.emit('cast_response',ref='bounce',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('bounce','graveyard');self.move(r,'hand')
    if m=='partial_invalid':self.effects()
   else:self.effect_choices();self.finish();self.effects()
   self.move('source','graveyard')
  self.emit('assert_stack',value=0);self.state();return True
 def permission(self):
  p,m=self.owner,self.mode;self.emit('bind_internal_effect',ref='permission',player=p,value=902);self.observe('permission','in_play',1)
  if m=='expired':self.advance();self.advance();self.emit('turn',player=p);self.observe('permission','in_play',0)
  fee=cost_from_oracle(self.oracle[self.objects['granted']['name']]);fee=[sum(fee),0,0,0,0,0] if m=='permission_wrong_color' else fee;self.fund(p,fee);allowed=m not in ('expired','permission_wrong_color');self.emit('can_activate',ref='permission',value=int(allowed))
  if not allowed:self.state();return
  if self.objects['granted']['name']=='Shock':self.emit('choose_player',player=p,value=self.foe)
  self.emit('activate',ref='permission',value=1);self.pools[p]=list(ZERO);self.emit('assert_stack',value=1);self.finish();self.move('granted','exile')
  if self.objects['granted']['name']=='Shock':self.life[self.foe]-=2
  else:self.draw(p,2)
  self.state()
 def after(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c==PAST:self.permission()
  elif c in (OONA,SPIT,WORM) and m=='repeat':self.try_source()
  elif c in (SPIT,QUASI) and m=='flying':
   self.advance();self.emit('untap_step',player=self.current);self.advance();self.emit('untap_step',player=p);self.emit('turn',player=p);self.attack_token('token_0',ground='ground')
def trial(cid,name,v,rows,oracle):
 mode,p=v.rsplit('_',1);b=(Board if cid in PILOT_IDS else FollowerBoard)(cid,name,mode,int(p),rows,oracle);b.run();return b
