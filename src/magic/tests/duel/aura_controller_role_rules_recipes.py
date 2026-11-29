"""Paid controller-role Aura pilots with explicit remaining rider obligations."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations
FAMILY='aura_controller_role_rules'
PREFIX='AuraControllerRoleRulesRecipe'
SEED=9034
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
TAKE,CLUTCHES,VOW,GRASP,CONSULATE=9037,18429,11737,16528,16310
CONTROLS={c:'paid_role_0' for c in (TAKE,CLUTCHES,VOW,GRASP,CONSULATE)}
GAPS={c:[
 'Actual paid Human0 Aura control pilot, not whole-card enrollment. Complete pinned Oracle retained; source entry, host native controller rebinding, exact payment and physical owner/controller zones observed independently.',
 'Take Possession split second response denial and countering by a real triggered ability remain mandatory matrix obligations. A control-only pilot does not claim those clauses or accept the native uncounterable approximation.',
 'Clutches legendary host is tested through native Days Destiny +2/+2 on legendary creatures rather than an unsupported subtype getter; Aura legend-rule interactions remain a matrix obligation.',
 'Vow intimidate blocker colors/artifacts, Spectral block restrictions, Consulate actual opponent single-target redirection, relative role/control changes, walkers, paid removal, short fees, countering and replay remain explicit matrix obligations.',
 'No attachment, control, legend, keyword, counter, token or history setter. Seeded ordinary aged witnesses allow real attack-denial checks; raw turn selection is only the fixture combat context.'
 ] for c in CONTROLS}
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),control_model='paid_aura_controller_roles')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact normal controller-role Aura required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit Aura control required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
class Board(Ledger):
 def build(self):
  self.add('host','Hill Giant',1,'battlefield')
  if self.csvid==CLUTCHES:
   self.add('legend_witness',"Day of Destiny",0,'hand');self.add('legend_positive',"Isamaru, Hound of Konda",0,'battlefield');self.add('legend_negative','Grizzly Bears',0,'battlefield')
  for p,n in ((0,'Island'),(1,'Forest')):self.add('deck'+str(p),n,p,'library')
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def run(self):
  c=self.csvid;self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.observe('host','power',3);self.observe('host','toughness',3);self.done()
  self.cast_paid('source',targets=('host',));self.settle();self.move('source','battlefield');self.tapped['source']=0
  self.emit('bind_permanent',ref='source',player=0,value=c,index=-1);self.observe('source','in_play',1)
  if c in (TAKE,CLUTCHES):self.objects['host']['player']=0
  self.emit('bind_permanent',ref='host',player=0 if c in (TAKE,CLUTCHES) else 1,value=self.rows['Hill Giant']['csvid'],index=-1)
  self.observe('host','in_play',1);self.observe('host','power',5 if c==VOW else 3);self.observe('host','toughness',5 if c==VOW else 3);self.done()
  if c==CLUTCHES:
   self.observe('legend_positive','power',2);self.observe('legend_positive','toughness',2);self.observe('legend_negative','power',2);self.observe('legend_negative','toughness',2)
   self.cast_paid('legend_witness');self.settle();self.move('legend_witness','battlefield');self.tapped['legend_witness']=0
   self.emit('bind_permanent',ref='legend_witness',player=0,value=self.rows['Day of Destiny']['csvid'],index=-1)
   self.observe('legend_positive','power',4);self.observe('legend_positive','toughness',4);self.observe('legend_negative','power',2);self.observe('legend_negative','toughness',2)
   self.observe('host','power',5);self.observe('host','toughness',5);self.done()
  if c in (VOW,GRASP,CONSULATE):
   self.emit('turn',player=1);self.emit('begin_attackers');self.emit('attack',ref='host',value=0);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.emit('refresh');self.emit('end_combat');self.done()

def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Actual paid Aura and native controller-role entry; additional rider obligations in gaps'],untested_components=GAPS[c])))
 return out

from copy import deepcopy
_PilotBoard=Board
EXTRA=('split_spell','split_ability','split_mana','trigger_counter','remove_aura','short_blue','replay')
def variants(s):return [CONTROLS[s['csvid']]]+([m+'_0' for m in EXTRA] if s['csvid']==TAKE else [])
class TakeBoard(_PilotBoard):
 def build(self):
  self.add('host','Hill Giant',1,'battlefield')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add('deck'+str(p)+'_'+str(i),n,p,'library')
  if self.mode=='split_spell':
   self.add('before','Reach Through Mists',1,'hand');self.add('forbidden','Reach Through Mists',1,'hand')
  if self.mode=='split_ability':
   self.add('before','Jayemdae Tome',1,'battlefield');self.add('forbidden','Jayemdae Tome',1,'battlefield')
  if self.mode=='split_mana':self.add('mana_source','Forest',1,'battlefield')
  if self.mode=='trigger_counter':
   self.add('decree','Decree of Silence',1,'battlefield');self.add('prelude','Reach Through Mists',0,'hand')
  if self.mode=='remove_aura':self.add('answer','Naturalize',0,'hand')
 def scene(self):
  k=self.mode
  if k=='short_blue':
   pool=self.cost('source');pool[2]-=1;self.fund(0,pool);self.wallet[0]=pool
   self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done();return
  if k=='split_spell':
   self.cast_paid('before');self.settle();self.move('before','graveyard');self.draw(1,1);self.done()
  if k=='split_ability':
   self.fund(1,[4,0,0,0,0,0]);self.emit('activate',ref='before',value=1);self.stack=1;self.wallet[1]=list(ZERO);self.tapped['before']=1
   self.emit('assert_stack',value=1);self.mana('assert_mana',1);self.settle();self.draw(1,1);self.observe('before','tapped',1);self.observe('forbidden','tapped',0);self.done()
  if k=='trigger_counter':
   self.cast_paid('prelude');self.settle();self.move('prelude','graveyard');self.emit('require_card',ref='prelude',prop='in_hand',value=0);self.done()
  self.cast_paid('source',targets=('host',))
  if k in ('split_spell','split_ability','split_mana'):self.emit('announce_spell',ref='source')
  if k=='split_spell':
   fee=self.cost('forbidden');self.fund(1,fee);self.wallet[1]=fee
   self.emit('cast_response',ref='forbidden',value=0);self.emit('require_card',ref='forbidden',prop='in_hand',value=1);self.emit('assert_stack',value=1);self.mana('assert_mana',1,fee)
  if k=='split_ability':
   fee=[4,0,0,0,0,0];self.fund(1,fee);self.wallet[1]=fee
   self.emit('activate_response',ref='forbidden',value=0);self.emit('require_card',ref='forbidden',prop='tapped',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',1,fee)
  if k=='split_mana':
   self.emit('activate_response',ref='mana_source',value=1);self.wallet[1]=[0,0,0,1,0,0];self.tapped['mana_source']=1
   self.emit('assert_stack',value=1);self.observe('mana_source','tapped',1);self.mana('assert_mana',1,self.wallet[1])
  self.settle()
  if k=='trigger_counter':
   self.move('source','graveyard');self.emit('require_card',ref='source',prop='in_play',value=0);self.observe('host','in_play',1);self.done();return
  self.move('source','battlefield');self.tapped['source']=0;self.objects['host']['player']=0
  self.emit('bind_permanent',ref='source',player=0,value=TAKE,index=-1);self.emit('bind_permanent',ref='host',player=0,value=self.rows['Hill Giant']['csvid'],index=-1)
  self.observe('source','in_play',1);self.observe('host','in_play',1);self.observe('host','power',3);self.observe('host','toughness',3);self.done()
  if k=='remove_aura':
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.objects['host']['player']=1
   self.emit('bind_permanent',ref='host',player=1,value=self.rows['Hill Giant']['csvid'],index=-1);self.observe('host','in_play',1);self.done()
  if any(self.wallet[1]):self.fund(1,ZERO);self.wallet[1]=list(ZERO);self.done()
 def run(self):
  self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.mode=='replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0)
   self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()
def Board(c,name,mode,owner,rows,oracle):return (TakeBoard if c==TAKE and mode in EXTRA else _PilotBoard)(c,name,mode,owner,rows,oracle)

_inherited_operations=operations
def operations(raw):
 for x in raw:
  if x[0]=="activate_response":yield dict(op=x[0],ref=x[1],value=x[5])
  else:yield from _inherited_operations([x])

_EarlierBoard=Board
_earlier_variants=variants
RIDER_CONTROLS={VOW:('intimidate_blue',),GRASP:('block_foe',),CONSULATE:('retarget_shock',),CLUTCHES:('legendary_cast',)}
def variants(s):return _earlier_variants(s)+[m+'_0' for m in RIDER_CONTROLS.get(s['csvid'],())]
class RiderBoard(_PilotBoard):
 def build(self):
  c=self.csvid
  self.add('host','Hill Giant',0 if c==VOW else 1,'battlefield')
  if c==VOW:self.add('blocker','Armored Cancrix',1,'battlefield')
  if c==GRASP:self.add('attacker','Grizzly Bears',0,'battlefield')
  if c==CONSULATE:self.add('away','Armored Cancrix',1,'battlefield');self.add('probe','Shock',1,'hand')
  if c==CLUTCHES:self.add('reki','Reki, the History of Kamigawa',0,'battlefield')
  for p,ns in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(ns):self.add('deck'+str(p)+'_'+str(i),n,p,'library')
 def run(self):
  c=self.csvid;self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.cast_paid('source',targets=('host',));self.settle();self.move('source','battlefield');self.tapped['source']=0
  if c==CLUTCHES:self.draw(0,1);self.objects['host']['player']=0
  self.emit('bind_permanent',ref='source',player=0,value=c,index=-1);self.observe('source','in_play',1)
  self.emit('bind_permanent',ref='host',player=self.objects['host']['player'],value=self.rows['Hill Giant']['csvid'],index=-1)
  self.observe('host','power',5 if c==VOW else 3);self.observe('host','toughness',5 if c==VOW else 3);self.done()
  if c in (VOW,GRASP):
   attacker='host' if c==VOW else 'attacker';blocker='blocker' if c==VOW else 'host'
   self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1);self.tapped[attacker]=1;self.emit('finish_attackers');self.emit('begin_blockers')
   self.emit('block',ref=blocker,other=attacker,value=0);self.emit('advance_combat');self.emit('require_card',ref=attacker,prop='blocked',value=0)
   self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.life[1]-=5 if c==VOW else 2;self.emit('end_combat');self.done()
  elif c==CONSULATE:
   self.cast_paid('probe',targets=('away',));self.settle();self.move('probe','graveyard')
   self.observe('host','damage',2);self.observe('away','damage',0);self.done()
  else:self.observe('reki','power',int(self.oracle['Reki, the History of Kamigawa']['power']));self.observe('reki','toughness',int(self.oracle['Reki, the History of Kamigawa']['toughness']));self.done()
def Board(c,name,mode,owner,rows,oracle):return (RiderBoard if mode in RIDER_CONTROLS.get(c,()) else _EarlierBoard)(c,name,mode,owner,rows,oracle)

_CalibratedBoard=Board
_calibrated_variants=variants
COMMON_NEW=('short_generic','short_color','buffer','shroud_rejected','hexproof_rejected','host_bounced','host_killed','cleanup','aura_control_change')
COMMON_MATRIX={c:COMMON_NEW+('own_host','artifact_host','land_host','enchantment_host') if c==TAKE else COMMON_NEW+('own_host','aura_lifecycle','countered','lost_target','entry_replay')+ (('artifact_host','land_host','enchantment_host') if c==CLUTCHES else ()) for c in CONTROLS}
RIDER_MATRIX={VOW:('intimidate_red','intimidate_artifact','intimidate_black','intimidate_green','intimidate_white','removed_intimidate'),GRASP:('block_own',),CONSULATE:('retarget_player','own_spell_unchanged','untargeted','two_targets','illegal_new_target','removed_before_spell','ability_unchanged','retarget_aura','retarget_pump')}
def variants(s):
 c=s['csvid'];return _calibrated_variants(s)+[m+'_0' for m in COMMON_MATRIX[c]+RIDER_MATRIX.get(c,())]
MATRIX_GAPS=[
 'Real paid entry, source and host lifecycle, source-controller changes, exact deficient fees, counters where legal, retained continuous effects and replay. Old sixteen calibrated cases remain BODY/FULL exact.',
 'Additional intimidate colors/artifact exception, own-versus-opposing blocking, and opponent single-target versus own-spell/ability/zero-target/two-target/cannot-retarget contrasts use actual production casts and declarations. No raw characteristic, controller, attachment, token or history setters.',
 'Two-player gameplay only. A distinct planeswalker attack recipient and multiplayer relative-role permutations lack a public declaration observer and remain explicit holds. Arbitrary copied/transformed names, layered timestamp/control effects, interposed priority within mandatory inline cast triggers and simultaneous legend-rule survivor selection are untested.',
 'No ordinary spell response is accepted during Take Possession split second. Its independent announced response probes and actual mandatory counter-trigger case preserve the printed restrictions and exception. Optional source-loss tails are limited by reached real guards, never inferred from old observer failures.'
]
class CommonBoard(_PilotBoard):
 def build(self):
  c,k=self.csvid,self.mode
  n='Spellbook' if k in ('artifact_host','noncreature_rejected') else 'Mountain' if k=='land_host' else 'Telepathy' if k=='enchantment_host' else 'Deadly Insect' if k=='shroud_rejected' else 'Gladecover Scout' if k=='hexproof_rejected' else 'Hill Giant'
  hp=0 if k=='own_host' or k=='aura_control_change' and c in (VOW,GRASP) else 1
  self.add('host',n,hp,'battlefield')
  if k in ('aura_lifecycle',):self.add('answer','Naturalize',0,'hand')
  if k in ('host_bounced','lost_target'):self.add('answer','Unsummon',0,'hand')
  if k=='host_killed':self.add('answer','Murder',0,'hand')
  if k=='countered':self.add('answer','Counterspell',1,'hand')
  if k=='aura_control_change':self.add('offering','Harmless Offering',0,'hand')
  for p,ns in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(ns):self.add('deck'+str(p)+'_'+str(i),n,p,'library')
 def stats(self,r='host'):
  n=self.objects[r]['name'];bonus=2 if r=='host' and self.csvid==VOW and self.objects['source']['zone']=='battlefield' else 0
  if 'Creature' in self.oracle[n]['type_line']:
   self.observe(r,'power',int(self.oracle[n]['power'])+bonus);self.observe(r,'toughness',int(self.oracle[n]['toughness'])+bonus)
 def bind(self,r):
  o=self.objects[r];self.emit('bind_permanent',ref=r,player=o['player'],value=self.rows[o['name']]['csvid'],index=-1)
 def controller_receipt(self,r):
  o=self.objects[r]
  for p in (0,1):self.emit('assert_zone_multiplicity',player=p,zone=1,index=self.rows[o['name']]['csvid'],value=int(o['zone']=='battlefield' and o['player']==p))
 def attack_denied(self,r,seat):
  self.emit('turn',player=seat);self.emit('begin_attackers');self.emit('attack',ref=r,value=0);self.emit('require_card',ref=r,prop='attacking',value=0)
  self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.emit('refresh');self.emit('end_combat');self.done()
 def scene(self):
  c,k=self.csvid,self.mode
  rejected=k in ('short_generic','short_color','shroud_rejected','hexproof_rejected') or c==CONSULATE and k=='own_host'
  if rejected:
   fee=self.cost('source')
   if k.startswith('short_'):fee[0 if k=='short_generic' else next(i for i in range(1,6) if fee[i])]-=1
   self.fund(0,fee);self.wallet[0]=fee;self.emit('cast',ref='source',value=0);self.emit('require_card',ref='source',prop='in_hand',value=1);self.done();return
  fee=self.cost('source');pool=list(fee)
  if k=='buffer':pool[0]+=2
  self.fund(0,pool);self.emit('choose_target',ref='host',player=0);self.emit('cast',ref='source',value=1);self.move('source','stack');self.stack=1;self.wallet[0]=[a-b for a,b in zip(pool,fee)]
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',0,self.wallet[0]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if k in ('countered','lost_target'):
   self.cast_paid('answer',response=True,targets=('host',) if k=='lost_target' else ());self.settle(response=True);self.move('answer','graveyard');self.move('source','graveyard')
   if k=='lost_target':self.move('host','hand')
   self.controller_receipt('host');self.done();return
  self.settle();self.move('source','battlefield');self.tapped['source']=0
  if c in (TAKE,CLUTCHES):self.objects['host']['player']=0
  self.controller_receipt('source');self.controller_receipt('host');self.bind('source');self.bind('host');self.observe('source','in_play',1);self.stats();self.done()
  if k=='buffer':self.fund(0,ZERO);self.wallet[0]=list(ZERO);self.done()
  elif k in ('aura_lifecycle','host_bounced','host_killed'):
   r='source' if k=='aura_lifecycle' else 'host';self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard')
   self.move('source','graveyard')
   if r=='host':self.move('host','hand' if k=='host_bounced' else 'graveyard')
   elif c in (TAKE,CLUTCHES):self.objects['host']['player']=self.owners['host']
   self.controller_receipt('source');self.controller_receipt('host')
   if self.objects['host']['zone']=='battlefield':self.bind('host');self.stats()
   self.done()
  elif k=='cleanup':self.emit('cleanup');self.emit('resolve');self.emit('refresh');self.stats();self.controller_receipt('host');self.done()
  elif k=='aura_control_change':
   self.cast_paid('offering',targets=('source',));self.settle();self.move('offering','graveyard')
   if c==CONSULATE:self.move('source','graveyard')
   else:self.objects['source']['player']=1
   if c in (TAKE,CLUTCHES):self.objects['host']['player']=1
   self.controller_receipt('source');self.controller_receipt('host')
   if c!=CONSULATE:self.bind('source')
   self.bind('host');self.done()
   if c in (VOW,GRASP):self.attack_denied('host',0)
 def run(self):
  self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if self.mode=='entry_replay':
   cut=len(self.steps);self.scene();tail=deepcopy(self.steps[cut:]);blank=('','','',0,0,0,0,0)
   self.steps[cut:]=[('capture',*blank),*tail,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(tail),('assert_recorded_state',*blank)]
  else:self.scene()

class FullRiderBoard(RiderBoard):
 def build(self):
  c,k=self.csvid,self.mode
  if c==VOW:
   self.add('host','Watchwolf' if k in ('intimidate_green','intimidate_white') else 'Hill Giant',0,'battlefield')
   n={'intimidate_red':'Wall of Stone','intimidate_artifact':'Wall of Tanglecord','intimidate_black':'Wall of Bone','intimidate_green':'Giant Spider','intimidate_white':'Wall of Swords','removed_intimidate':'Armored Cancrix'}[k]
   self.add('blocker',n,1,'battlefield')
   if k=='removed_intimidate':self.add('answer','Naturalize',0,'hand')
  elif c==GRASP:self.add('host','Hill Giant',0,'battlefield');self.add('attacker','Grizzly Bears',1,'battlefield')
  else:
   self.add('host','Thermal Glider' if k=='illegal_new_target' else 'Hill Giant',1,'battlefield');self.add('away','Armored Cancrix',1,'battlefield')
   n='Reach Through Mists' if k=='untargeted' else 'Arc Trail' if k=='two_targets' else 'Prodigal Pyromancer' if k=='ability_unchanged' else 'Holy Strength' if k=='retarget_aura' else 'Giant Growth' if k=='retarget_pump' else 'Shock'
   self.add('probe',n,0 if k=='own_spell_unchanged' else 1,'battlefield' if k=='ability_unchanged' else 'hand')
   if k=='removed_before_spell':self.add('answer','Naturalize',0,'hand')
  for p,ns in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(ns):self.add('deck'+str(p)+'_'+str(i),n,p,'library')
 def base(self,r,prop):return int(self.oracle[self.objects[r]['name']][prop])
 def run(self):
  c,k=self.csvid,self.mode;self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.cast_paid('source',targets=('host',));self.settle();self.move('source','battlefield');self.tapped['source']=0
  self.emit('bind_permanent',ref='source',player=0,value=c,index=-1);self.observe('source','in_play',1)
  if c==VOW:
   bonus=2
   for prop in ('power','toughness'):self.observe('host',prop,self.base('host',prop)+bonus)
   if k=='removed_intimidate':
    self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');bonus=0
    for prop in ('power','toughness'):self.observe('host',prop,self.base('host',prop))
   legal=k!='intimidate_black';a,b='host','blocker';ap=0
  elif c==GRASP:legal=True;a,b='attacker','host';ap=1;self.emit('turn',player=1)
  else:
   self.consulate();return
  self.done();self.emit('begin_attackers');self.emit('attack',ref=a,value=1);self.tapped[a]=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block',ref=b,other=a,value=int(legal));self.emit('advance_combat');self.emit('require_card',ref=a,prop='blocked',value=int(legal))
  self.emit('combat_damage');self.emit('resolve');self.emit('refresh')
  aa=self.base(a,'power')+(bonus if c==VOW else 0);ab=self.base(b,'power');ta=self.base(a,'toughness')+(bonus if c==VOW else 0);tb=self.base(b,'toughness')
  if legal:
   if aa>=tb:self.move(b,'graveyard')
   else:self.observe(b,'damage',aa)
   if ab>=ta:self.move(a,'graveyard')
   else:self.observe(a,'damage',ab)
  else:self.life[1-ap]-=aa
  self.emit('end_combat');self.done()
 def consulate(self):
  k=self.mode
  if k=='removed_before_spell':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done()
  if k in ('two_targets','retarget_aura'):self.emit('turn',player=1)
  if k=='ability_unchanged':
   self.emit('choose_target',ref='away',player=1);self.emit('activate',ref='probe',value=1);self.stack=1;self.tapped['probe']=1;self.emit('assert_stack',value=1);self.settle()
   self.observe('host','damage',0);self.observe('away','damage',1);self.done();return
  targets=() if k in ('untargeted','retarget_player') else ('away',)
  self.cast_paid('probe',targets=targets,player_target=0 if k in ('two_targets','retarget_player') else None);self.settle()
  self.move('probe','battlefield' if k=='retarget_aura' else 'graveyard')
  if k=='retarget_aura':
   self.tapped['probe']=0;self.emit('bind_permanent',ref='probe',player=1,value=self.rows['Holy Strength']['csvid'],index=-1)
   self.observe('host','power',self.base('host','power')+1);self.observe('host','toughness',self.base('host','toughness')+2)
   self.observe('away','power',self.base('away','power'));self.observe('away','toughness',self.base('away','toughness'))
  elif k=='retarget_pump':
   for prop in ('power','toughness'):self.observe('host',prop,self.base('host',prop)+3);self.observe('away',prop,self.base('away',prop))
   self.done();self.emit('cleanup');self.emit('resolve');self.emit('refresh')
   for prop in ('power','toughness'):self.observe('host',prop,self.base('host',prop));self.observe('away',prop,self.base('away',prop))
  elif k=='untargeted':self.draw(1,1)
  else:
   redirected=k=='retarget_player'
   self.observe('host','damage',2 if redirected else 0);self.observe('away','damage',0 if redirected else 2)
   if k=='two_targets':self.life[0]-=1
  self.done()
def Board(c,name,mode,owner,rows,oracle):
 cls=CommonBoard if mode in COMMON_MATRIX[c] else FullRiderBoard if mode in RIDER_MATRIX.get(c,()) else _CalibratedBoard
 return cls(c,name,mode,owner,rows,oracle)
_earlier_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_earlier_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'] not in _calibrated_variants({'csvid':c}):
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines();row['_recipe']['untested_components']=MATRIX_GAPS
 return out
