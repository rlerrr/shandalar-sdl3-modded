"""Compact real paid control-acquisition controls; broad matrix awaits capture."""
from functools import lru_cache
from pathlib import Path
import json,re
from death_counter_trigger_recipes import exact
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES
from revealed_library_permanent_entry_recipes import _PilotBoard as ReceiptBoard
from modal_selected_effect_sets_recipes import operations
from recipes import cost_from_oracle
FAMILY='permanent_control_acquisition_spells';PREFIX='PermanentControlAcquisitionSpellsRecipe';SEED=9024
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
DOMINATE,MELODY,MASS,EXERT,COUP,GRIP=4685,17408,19675,15321,16323,16609
GERM='Phyrexian Germ'
CONTROLS={DOMINATE:'mv2_0',MELODY:'equal2_0',MASS:'two_creatures_0',EXERT:'one_color_0',COUP:'pay_two_0',GRIP:'germ_0'}
MODES={c:{0:(v[:-2],),1:(v[:-2],) if c in (EXERT,GRIP) else ()} for c,v in CONTROLS.items()}
GAPS={c:[
 'Compact positive control packet only, before complete whole-Oracle pilot. Actual source/effect/payment/target roles require fresh capture; full negative, response, owner-return, cleanup and replay matrix waits root calibration.',
 'All Source spells are physically paid on their actual own main turn. Both default fixture pools are explicitly cleared. No control/counter/color/power/history setter or fake native effect/token creation.',
 'After real control change, bind the physically expected unique-CSVID object under its new controller. Original owners remain independent; later actual owner-zone moves are a full-matrix obligation, not inferred from a controller field.',
 'Only source-backed native choices are queued. No unoffered optional AI outcome, raw preliminary predicate, unused input or generic target-query result becomes a rules Known. Only fresh primary/isolated runtime can qualify a failure.'
 ] for c in MODES}
for c in (DOMINATE,MELODY):GAPS[c]+=['Human declaredX2 on actual MV2 Grizzly Bears, with deliberately overfunded generic12. Correct printed generic fee is3 for DominateX1UU and2 for MelodyXUU; expected leftovers9/10 remain independent of extra native target-MV charges. One existing core X intent only, then actual target. No fee normalization, extra guessed number/menu or independent-X mismatch claim.']
GAPS[MELODY]+=['Actual registry handler is manalinkeh_card_dominate from nemesis.c; the separately compiled named Melody callback is not the active primary. Printed exactMV=X, XUU and Sorcery obligations remain correct.']
GAPS[MASS]+=['Human declaredX2 selects two real distinct creatures. Generic12/4U is intentionally overfunded; printed XX fee4 leavesC8. Existing opt-in numeric-X intents are declared separately for the ordinary core and charge_mana_for_double_x helper; this is source-supported numeric readiness, not a claim two UI dialogs were observed. Native automatic AI chosen-X/target-count strategy is held. No Done after both requested targets. Mixed PW/partial-target/counter variants await calibration.']
GAPS[EXERT]+=['Real printed4U paid with colorless4 plus blue1 means exactly one color SPENT. Actual Sage of Lat-Nam power1 qualifies; colorless does not add a color. Both actors exercise this fixed payment without speculative mixed-color pool clicks. Distinct multicolor/live-power boundaries follow calibration.']
GAPS[COUP]+=['Human actual positiveMV2 selection, then after successful committed cast queue choose_number2 for the real resolution-time full energy payment: receive4/spend2/retain2/gain. No arbitrary partial payment, source-failed-action leftover choice or uncontrolled AI optional outcome. The current AI target predicate is already five-argument typed; no prospective ABI Known.']
GAPS[GRIP]+=['Actual source generates native Phyrexian Germ18741 and callback equips real transferred Vulshok Morningstar. Expected printed0/0 black token becomes2/2 from actual+2/+2 Equipment, token1/Phyrexian/color and physical identity are observed. No seeded Germ or generic spawn. Direct Germ subtype/raw attachment-pointer alias is unobserved; Equipment-derived survival/stats prove attachment effect.']

class Board(ReceiptBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  PaidBoard.__init__(self,c,name,mode,owner,rows,oracle)
  self.wallet=[list(ZERO),list(ZERO)];self.owners={'source':owner};self.tapped={};self.damage={};self.plus={};self.buffs={};self.permanent_buffs={};self.zombies=set();self.token_meta={};self.bound=set();self.athreos_creature=False;self.haunted=False;self.current=owner;self.ordered=[True,True];self.shuffles=[0,0];self.shuffle_known=[True,True];self.energy=[0,0];self.x=2
  self.build()
  for r,o in self.objects.items():
   self.owners.setdefault(r,o['player'])
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
  self.setup=[(r,p,z,i,(1 if self.tapped.get(r) else 8) if z==1 else f) for r,p,z,i,f in self.setup]
 def build(self):
  first='Vulshok Morningstar' if self.csvid==GRIP else 'Sage of Lat-Nam' if self.csvid==EXERT else 'Grizzly Bears'
  self.add('first',first,self.foe,'battlefield');self.tapped['first']=1
  if self.csvid==MASS:self.add('second','Hill Giant',self.foe,'battlefield')
  for p,names in ((self.owner,['Plains','Island','Forest','Mountain']),(self.foe,['Mountain','Forest','Island','Plains'])):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):
  o=self.oracle[self.objects[r]['name']];base=o['mana_cost'].replace('{X}','');fee=cost_from_oracle(dict(o,mana_cost=base))
  if r=='source':fee[0]+=o['mana_cost'].count('{X}')*self.x
  return fee
 def pool(self):
  fee=self.cost('source')
  if self.csvid in (DOMINATE,MELODY,MASS):fee[0]=12
  return fee
 def done(self):
  super().done()
  for p in (0,1):self.emit('assert_energy',player=p,value=self.energy[p])
 def transfer(self,refs):
  for r in refs:self.objects[r]['player']=self.owner
  for r in refs:self.emit('bind_permanent',ref=r,player=self.owner,value=self.rows[self.objects[r]['name']]['csvid'],index=-1)
 def pending(self):
  p,c=self.owner,self.csvid;pool=self.pool();fee=self.cost('source');self.fund(p,pool)
  # All three active metadata rows have fixed core costs, so no core X intent.
  if c==MASS:self.emit('choose_x',player=p,value=self.x)
  self.emit('choose_target',ref='first',player=p)
  if c==MASS:self.emit('choose_target',ref='second',player=p)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[p]=[a-b for a,b in zip(pool,fee)]
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',p,self.wallet[p]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def germ(self):
  p=self.owner;o=self.oracle['Vulshok Morningstar'];m=re.search(r'gets \+(\d+)/\+(\d+)',o['oracle_text']);assert m
  a,b=map(int,m.groups());self.objects['germ']=dict(name=GERM,player=p,zone='battlefield');self.owners['germ']=p;self.token_meta['germ']=dict(power=a,toughness=b,color=2);self.tapped['germ']=0;self.damage['germ']=0
  self.emit('assert_zone_multiplicity',player=p,zone=1,index=self.rows[GERM]['csvid'],value=1);self.emit('bind_permanent',ref='germ',player=p,value=self.rows[GERM]['csvid'],index=-1)
  for prop,value in (('token',1),('color',2),('subtype_Phyrexian',1)):self.emit('assert_matching_permanents',player=p,index=self.rows[GERM]['csvid'],prop=prop,value=value)
  self.observe('germ','sick',1)
 def run(self):
  self.begin();self.done();self.pending()
  if self.csvid==COUP:self.emit('choose_number',player=self.owner,value=2)
  self.resolve_plain();self.move('source','graveyard');self.transfer(['first','second'] if self.csvid==MASS else ['first'])
  if self.csvid==COUP:self.energy[self.owner]=2
  if self.csvid==GRIP:self.germ()
  self.done()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,source_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),model='paid_control_acquisition_typed_cost_and_rider')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in MODES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole normal control-acquisition spell required')
 return parameters(o,c)
def variants(s):return [m+'_'+str(p) for p in (0,1) for m in MODES[s['csvid']][p]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None;v=d.get('variants')
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('Exact explicit acquisition declaration required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  mode,p=v.rsplit('_',1);b=Board(c,name,mode,int(p),rows,oracle);b.run();out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=ids[i],player=p,zone=zones[z],**({'state':['untapped' if f==8 else 'tapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out

# Disjoint full matrix; the eight calibrated controls use their original class.
from copy import deepcopy
_ControlBoard=Board
EARLY={c:{p:tuple(v) for p,v in seats.items()} for c,seats in MODES.items()}
for c in (DOMINATE,MELODY):
 for p in (0,1):MODES[c][p]=(CONTROLS[c][:-2],)+('mv0','mv1','mv4','target_bounced','countered','protected_blue','short_blue','cleanup','replay')+(() if c==MELODY else ('short_generic',))
 MODES[c][0]+=('own_target','own_hexproof')
MODES[DOMINATE][0]+=('offturn_response',);MODES[DOMINATE][1]+=('offturn_response',)
MODES[MASS][0]+=('zero_X','empty_zero','mixed_planeswalker','lost_first','lost_all','countered','short_blue','cleanup','replay')
for p in (0,1):MODES[EXERT][p]+=('five_colors','four_colors','repeated_blue','power_grown','power_reduced','target_bounced','protected_blue','countered','short_blue','short_generic','cleanup','replay')
MODES[EXERT][0]+=('own_target',)
MODES[COUP][0]+=('decline','artifact','pay_five','insufficient_energy','own_target','target_bounced','protected_blue','countered','short_blue','short_generic','cleanup','replay')
MODES[COUP][1]=('countered','short_blue','protected_blue')
for p in (0,1):MODES[GRIP][p]+=('own_equipment','bonesplitter','equipment_bounced','equipment_destroyed','no_equipment','target_bounced','countered','short_blue','short_generic','cleanup','replay')
MODES[GRIP][1]+=('prior_host',);MODES[GRIP][0]+=('reequip',)

class PilotBoard(_ControlBoard):
 def __init__(self,*args,**kwargs):super().__init__(*args,**kwargs);self.basept={}
 def cost(self,r):
  if self.oracle[self.objects[r]['name']]['mana_cost'] in ('','{0}'):return list(ZERO)
  return super().cost(r)
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  first='Vulshok Morningstar' if c==GRIP or c==COUP and k=='artifact' else 'Sage of Lat-Nam' if c==EXERT else 'Grizzly Bears'
  if c in (DOMINATE,MELODY):first={'mv0':'Ornithopter','mv1':'Elvish Mystic','mv4':'Hill Giant','own_hexproof':'Gladecover Scout'}.get(k,first)
  if c==EXERT:first='Durkwood Baloth' if k in ('five_colors','four_colors') else 'Grizzly Bears' if k=='repeated_blue' else 'Hill Giant' if k=='power_reduced' else first
  if c==COUP and k in ('pay_five','insufficient_energy'):first='Air Elemental'
  if k=='protected_blue':first='Voice of Reason'
  if c==GRIP:first='Bonesplitter' if k=='bonesplitter' else 'Spellbook' if k=='no_equipment' else first
  if k!='empty_zero':self.add('first',first,p if k in ('own_target','own_hexproof','own_equipment') else q,'battlefield');self.tapped['first']=1
  self.targets=[] if c==MASS and k in ('zero_X','empty_zero') else ['first']
  if c in (DOMINATE,MELODY):self.x=int(self.oracle[first]['cmc'])
  if c==MASS:
   self.x=0 if k in ('zero_X','empty_zero') else 2
   if k=='mixed_planeswalker':self.add('walker','Jace Beleren',q,'hand');self.targets=['first','walker']
   elif k!='empty_zero':self.add('second','Hill Giant',q,'battlefield');self.targets=[] if k=='zero_X' else ['first','second']
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k in ('target_bounced','lost_first'):self.add('answer','Boomerang',p,'hand')
  if k=='lost_all':self.add('answer','Evacuation',p,'hand')
  if k in ('power_grown','power_reduced'):self.add('answer','Giant Growth' if k=='power_grown' else 'Humble',p,'hand')
  if c==COUP and k=='pay_five':self.add('battery','Thriving Turtle',p,'hand')
  if c==GRIP and k in ('equipment_bounced','equipment_destroyed'):self.add('departure','Boomerang' if k=='equipment_bounced' else 'Disenchant',p,'hand')
  if c==GRIP and k in ('prior_host','reequip'):self.add('host','Grizzly Bears',q if k=='prior_host' else p,'battlefield')
  if k=='offturn_response':self.add('parent','Spellbook',q,'hand')
  if c!=GRIP:self.add('return','Boomerang',p,'hand')
  self.colors=5 if k=='five_colors' else 4 if k=='four_colors' else 1
  self.pay_energy=0 if k in ('decline','insufficient_energy') else int(self.oracle[first]['cmc'])
  for seat,names in ((p,['Plains','Island','Forest','Mountain']),(q,['Mountain','Forest','Island','Plains'])):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def stats(self,r):
  if r in self.basept:
   a,b=self.basept[r];x,y=self.buffs.get(r,(0,0));return a+x+self.plus.get(r,0),b+y+self.plus.get(r,0)
  return super().stats(r)
 def done(self):
  super().done()
  if 'walker' in self.objects and self.alive('walker'):self.emit('assert_counter',ref='walker',prop='loyalty',value=3)
 def pool(self):
  if self.csvid==EXERT:
   if self.mode=='five_colors':return [0,1,1,1,1,1]
   if self.mode=='four_colors':return [0,0,2,1,1,1]
   if self.mode=='repeated_blue':return [0,0,5,0,0,0]
  return super().pool()
 def pending(self):
  p,c=self.owner,self.csvid;pool=self.pool();fee=self.cost('source');self.fund(p,pool)
  if c==MASS:self.emit('choose_x',player=p,value=self.x)
  if c==EXERT and p==0 and self.mode in ('five_colors','four_colors','repeated_blue'):
   for color in range(1,6):
    for _ in range(pool[color]-fee[color]):self.emit('choose_mana',player=p,color=color)
  for r in self.targets:self.emit('choose_target',ref=r,player=p)
  self.emit('cast_response' if self.mode=='offturn_response' else 'cast',ref='source',value=1);self.move('source','stack')
  # Exact colored mixtures pay generic from their remaining colored pool.
  self.wallet[p]=list(ZERO) if c==EXERT and self.mode in ('five_colors','four_colors','repeated_blue') else [a-b for a,b in zip(pool,fee)]
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=2 if self.mode=='offturn_response' else 1);self.mana('assert_mana',p,self.wallet[p]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def reject(self):
  pool=self.pool()
  if self.mode=='short_blue':pool[2]-=1
  if self.mode=='short_generic':pool[0]=0
  self.fund(self.owner,pool);self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.mana('assert_mana',self.owner,pool);self.fund(self.owner,ZERO);self.done()
 def return_owner(self,r):
  p=self.owner;owner=self.owners[r];self.actual_cast('return',r);self.move(r,'hand');self.tapped.pop(r,None);self.emit('bind_hand',ref=r,player=owner,value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',ref=r,prop='in_hand',value=1);self.done()
 def dead_germ(self):
  self.objects['germ']=dict(name=GERM,player=self.owner,zone='gone');self.owners['germ']=self.owner;self.token_meta.pop('germ',None);self.tapped.pop('germ',None);self.damage.pop('germ',None)
  for z in (1,3,4):self.emit('assert_zone_multiplicity',player=self.owner,zone=z,index=self.rows[GERM]['csvid'],value=0)
 def response(self):
  p,k=self.owner,self.mode;self.fund(p,self.cost('answer'))
  if k!='lost_all':self.emit('choose_target',ref='first',player=p)
  self.emit('cast_response',ref='answer',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=2);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move('source','graveyard')
  if k in ('target_bounced','lost_first','lost_all'):
   for r in self.targets if k=='lost_all' else ['first']:
    self.move(r,'hand');self.tapped.pop(r,None);self.emit('bind_hand',ref=r,player=self.owners[r],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',ref=r,prop='in_hand',value=1)
  elif k=='power_grown':self.buffs['first']=(3,3)
  elif k=='power_reduced':self.basept['first']=(0,1)
 def apply_effect(self):
  c,k,p=self.csvid,self.mode,self.owner
  valid=[r for r in self.targets if self.alive(r)]
  if c==COUP:
   if valid:self.energy[p]+=4-self.pay_energy
   if valid and self.pay_energy==int(self.oracle[self.objects['first']['name']]['cmc']):self.transfer(valid)
  elif c==EXERT:
   if valid and self.stats('first')[0]<=self.colors:self.transfer(valid)
  else:self.transfer(valid)
  if c==GRIP and valid:
   if k=='bonesplitter':self.dead_germ()
   else:self.germ()
   if k=='prior_host':self.permanent_buffs.pop('host',None)
 def scene(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode
  if c==COUP and k=='pay_five':
   self.actual_cast('battery');self.move('battery','battlefield',p);self.tapped['battery']=0;self.energy[p]=2;self.emit('bind_permanent',ref='battery',player=p,value=self.rows['Thriving Turtle']['csvid'],index=-1)
  self.done()
  if k in ('protected_blue','short_blue','short_generic','no_equipment'):self.reject();return
  if k=='offturn_response':self.fund(q,self.cost('parent'));self.emit('cast',ref='parent',value=1);self.move('parent','stack');self.wallet[q]=list(ZERO);self.emit('assert_stack',value=1)
  self.pending()
  if k=='countered':self.counter();return
  if 'answer' in self.objects:self.response()
  else:
   if c==COUP:self.emit('choose_number',player=p,value=self.pay_energy)
   if k=='offturn_response':self.emit('resolve_response');self.emit('refresh');self.move('parent','battlefield',q);self.tapped['parent']=0;self.emit('bind_permanent',ref='parent',player=q,value=self.rows['Spellbook']['csvid'],index=-1)
   else:self.resolve_plain()
   self.move('source','graveyard')
  self.apply_effect();self.done()
  if k in ('cleanup','power_grown','power_reduced'):
   # The exact printed fee/residual has already been independently observed.
   # Clear unused probe funding before the driver's real cleanup handoff.
   for seat in (0,1):
    if any(self.wallet[seat]):self.fund(seat,ZERO)
   self.advance();self.basept.clear();self.done()
  if c==GRIP:
   if k in ('equipment_bounced','equipment_destroyed'):
    self.actual_cast('departure','first');self.move('first','hand' if k=='equipment_bounced' else 'graveyard');self.tapped.pop('first',None);self.dead_germ();self.done()
   elif k=='reequip':
    self.fund(p,[2,0,0,0,0,0]);self.emit('choose_target',ref='host',player=p);self.emit('activate',ref='first',value=1);self.wallet[p]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',p);self.resolve_plain();self.permanent_buffs['host']=(2,2);self.dead_germ();self.done()
  else:
   r=next((r for r in self.targets if self.alive(r)),None)
   if r is not None:self.return_owner(r)
 def begin(self):
  self.current=self.foe if self.mode in ('mixed_planeswalker','prior_host','offturn_response') else self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
 def run(self):
  self.begin()
  if self.mode=='mixed_planeswalker':
   self.actual_cast('walker');self.move('walker','battlefield',self.foe);self.tapped['walker']=0;self.emit('bind_permanent',ref='walker',player=self.foe,value=self.rows['Jace Beleren']['csvid'],index=-1);self.emit('assert_counter',ref='walker',prop='loyalty',value=3);self.done();self.advance()
  if self.mode=='prior_host':
   self.fund(self.foe,[2,0,0,0,0,0]);self.emit('choose_target',ref='host',player=self.foe);self.emit('activate',ref='first',value=1);self.wallet[self.foe]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',self.foe);self.resolve_plain();self.permanent_buffs['host']=(2,2);self.done();self.advance()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0);self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()

def Board(c,name,mode,owner,*args,**kwargs):return (_ControlBoard if mode in EARLY[c][owner] else PilotBoard)(c,name,mode,owner,*args,**kwargs)
