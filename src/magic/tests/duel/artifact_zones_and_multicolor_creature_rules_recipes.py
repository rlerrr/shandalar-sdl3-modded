"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='artifact_zones_and_multicolor_creature_rules';PREFIX='ArtifactZonesAndMulticolorCreatureRulesRecipe';SEED=9662
PROFILE=Path(__file__).parent/'data/artifact_zones_and_multicolor_creature_rules_wave9_profiles.json'
IDS={6745:'own_artifact_power_printed_one',6748:'own_artifact_power_printed_zero_flying',10196:'own_artifact_grave_cards_power_only',10299:'other_own_multicolor_creatures_by_color_count'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed') for p in (0,1)]

def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole conditional mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned conditional mana source/witness '+n)



















class Board(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.source_damage=0
  if c in (6745,6748):
   for i in range(2):self.add(f'own{i}','Spellbook',p,'battlefield');self.add(f'foreign{i}','Spellbook',q,'battlefield')
   self.add('myr','Darksteel Myr',p,'battlefield');self.add('grave_artifact','Spellbook',p,'graveyard');self.add('nonartifact','Seal of Fire',p,'battlefield')
   if c==6748:self.add('ground','Hill Giant',q,'battlefield')
  elif c==10196:
   self.add('own0','Spellbook',p,'battlefield');self.add('grave0','Spellbook',p,'graveyard');self.add('grave1','Spellbook',p,'graveyard');self.add('grave2','Darksteel Myr',p,'graveyard');self.add('grave_nonartifact','Shock',p,'graveyard')
   for i in range(3):self.add(f'foreign{i}','Spellbook',q,'graveyard')
  else:
   self.add('three','Woolly Thoctar',p,'battlefield');self.add('two','Qasali Ambusher',p,'battlefield');self.add('mono','Grizzly Bears',p,'battlefield');self.add('colorless','Darksteel Myr',p,'battlefield');self.add('foreign_three','Woolly Thoctar',q,'battlefield')
  if k=='count_changed':self.add('change','Boomerang' if c==10299 else 'Naturalize',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def stats(self,ref='source'):
  o=self.objects[ref];p=self.objects['source']['player'];a,b=(int(self.oracle[o['name']][k]) for k in ('power','toughness'))
  if ref=='source' and self.csvid in (6745,6748,10196):
   zone='graveyard' if self.csvid==10196 else 'battlefield';a+=sum(x['zone']==zone and x['player']==p and 'Artifact' in self.oracle[x['name']]['type_line'] for x in self.objects.values())
  if self.csvid==10299 and self.objects['source']['zone']=='battlefield' and ref!='source' and o['player']==p:
   colors=self.oracle[o['name']]['colors'];n=len(colors)
   if n>1:a+=n;b+=n
  return a,b
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;o=self.objects[r];count=sum(x['zone']=='battlefield' and x['player']==o['player'] and x['name']==o['name'] for x in self.objects.values());self.emit('bind_permanent_copy' if count>1 else 'bind_permanent',r,player=o['player'],value=self.rows[o['name']]['csvid'],index=count-1 if count>1 else -1);self.emit('require_card',r,prop='in_play',value=1)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and 'Creature' in self.oracle[o['name']]['type_line']:
    for prop,v in zip(('power','toughness'),self.stats(r)):self.observe(r,prop,v)
  if self.objects['source']['zone']=='battlefield':self.observe('source','tapped',self.tapped.get('source',0));self.observe('source','damage',self.source_damage)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.source_damage=0
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.enter('source');self.done()
  if k=='count_changed':
   r='source' if c==10299 else 'own0';self.cast_paid('change',targets=(r,));self.settle();self.move('change','graveyard');self.move(r,'hand' if c==10299 else 'graveyard');self.done()
  self.next_turn();self.next_turn();attacker='three' if c==10299 else 'source';power=self.stats(attacker)[0];self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  if c==6748:self.emit('block','ground',other='source',value=0)
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=power;self.done()

def operations(raw):
 for s in raw:
  if s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  elif s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Pilot independently computes printed P/T, own battlefield versus own grave artifact counts, card/artifact-creature once, foreign/nonartifact exclusions. Shared Nim callback retains true printed1/1 or0/1 Flying, proven by ground-block denial. Real Naturalize removes own artifact from battlefield or adds it to own grave; true fees/zones tracked. Knight excludes itself and mono/colorless/foreign while actual own3-color Thoctar becomes8/7 and2-color Ambusher4/5; paid sourcebounce removes both boosts and actual Thoctar attack drops8to5.'],untested_components=['Full batch062 expansion-plan obligations before enrollment. Pilot only; no synthetic rules state.'])))
 return out


# Embedded into each independent staged recipe; no shared live support file.
class MatrixLifecycle:
 def matrix_init(self):
  self.counter_bonus=0;self.pump_bonus=0;self.humility=False;self.valid_ref=True;self.source_damage=0;self.color_overrides={};self.type_overrides={};self.no_abilities=set();self.shadow_added=set();self.animated_lands=False
 def drop(self,r):
  self.objects.pop(r);self.setup=[s for s in self.setup if s[0]!=r];self.tapped.pop(r,None)
 def protected_source(self):return 'Hexproof' in self.oracle[self.name]['keywords']
 def setup_common(self):
  k,p,q=self.mode,self.owner,self.foe
  if k in ('source_bounced','source_replayed','source_destroyed'):self.add('answer','Murder' if k=='source_destroyed' else 'Boomerang',p if self.protected_source() else q,'hand')
  if k=='source_exiled':self.add('answer','Final Judgment',p,'hand')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('counter_layer','pump_expiry'):self.add('layer','Burst of Strength' if k=='counter_layer' else 'Giant Growth',p,'hand')
  if k in ('humility','humility_before','humility_zero','keyword_lost','keyword_restored'):self.add('blank','Humility',p,'hand')
  if k=='keyword_restored':self.add('restore','Disenchant',p,'hand')
  if k.startswith('control_'):
   if self.protected_source():self.add('donation','Donate',p,'hand');self.add('return','Gruul Charm',p,'hand')
   else:self.add('theft','Confiscate',q,'hand');self.add('return','Disenchant',p,'hand')
  if k=='multiple_sources':self.add('source2',self.name,p,'hand')
  if k.startswith('short_'):
   for r,o in self.objects.items():
    if o['player']==p and o['zone']=='battlefield' and any(t in self.oracle[o['name']]['type_line'] for t in ('Land','Creature')):self.tapped[r]=1
 def type_line(self,r):return self.oracle[self.objects[r]['name']]['type_line']
 def creature(self,r):return 'Creature' in self.type_line(r) or self.animated_lands and 'Land' in self.type_line(r)
 def subtype(self,r,t):
  o=self.objects[r]
  card=self.oracle[o['name']];line=card['type_line'];printed=line.split(' — ',1)[1].split() if ' — ' in line else [];land_type=t in ('Plains','Island','Swamp','Mountain','Forest')
  if o['zone']=='battlefield' and r in self.type_overrides and not land_type:return t in self.type_overrides[r] or 'ALL' in self.type_overrides[r]
  return ('Changeling' in card['keywords'] and not land_type) or t in printed
 def shadow(self,r):return self.creature(r) and not self.humility and r not in self.no_abilities and ('Shadow' in self.oracle[self.objects[r]['name']]['keywords'] or r in self.shadow_added)
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;n=self.objects[r]['name'];p=self.objects[r]['player'];count=sum(o['name']==n and o['player']==p and o['zone']=='battlefield' for o in self.objects.values());self.emit('bind_permanent_copy' if count>1 else 'bind_permanent',r,player=p,value=self.rows[n]['csvid'],index=count-1 if count>1 else -1);self.emit('require_card',r,prop='in_play',value=1)
 def account_death(self):
  if self.objects['source']['zone']=='battlefield' and self.stats()[1]<=0:self.move('source','graveyard')
 def source_resolved(self):
  self.move('source','battlefield');self.tapped['source']=0;self.account_death()
  if self.objects['source']['zone']!='battlefield':self.done();return False
  self.emit('bind_permanent','source',player=self.owner,value=self.csvid,index=-1);self.done();return True
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=ZONES['battlefield'],value=sum(o['player']==p and o['zone']=='battlefield' for o in self.objects.values()))
  if self.objects['source']['zone']=='battlefield':
   for prop,v in zip(('power','toughness','tapped','damage','plus1_counters'),(*self.stats(),self.tapped['source'],self.source_damage,self.counter_bonus)):
    if self.valid_ref:self.emit('require_card','source',prop='in_play',value=1);self.observe('source',prop,v)
    else:self.emit('assert_matching_permanents',player=self.objects['source']['player'],index=self.csvid,prop=prop,value=v)
  if self.objects.get('source2',{}).get('zone')=='battlefield':
   for prop,v in zip(('power','toughness'),self.stats()):self.observe('source2',prop,v-self.counter_bonus-self.pump_bonus)
 def cleanup_model(self):self.pump_bonus=0;self.source_damage=0;self.shadow_added.clear()
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.cleanup_model()
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.account_death();self.done()
 def give_source(self):
  p,q=self.owner,self.foe;self.fund(p,self.cost('donation'));self.emit('choose_player',player=p,value=q);self.emit('choose_target','source',player=p);self.emit('cast','donation',value=1);self.move('donation','stack');self.wallet[p]=list(ZERO);self.stack+=1;self.emit('require_card','donation',prop='in_hand',value=0);self.emit('assert_stack',value=self.stack);self.mana('assert_mana',p);self.emit('assert_choices_consumed');self.settle();self.move('donation','graveyard');self.objects['source']['player']=q;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=self.csvid,index=-1);self.valid_ref=True
 def control_extra(self):pass
 def before_source(self):pass
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k in ('humility_before','humility_zero'):self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
  if k.startswith('short_'):
   fee=self.cost('source');fee[0 if k=='short_generic' else next(i for i in range(1,6) if fee[i])]-=1;self.fund(p,fee);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  self.before_source();self.cast_paid('source');self.state()
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  if k=='pending_add':self.add_count(response=True)
  elif k=='pending_remove':self.remove_count(response=True)
  else:self.settle()
  if not self.source_resolved():return
  if k=='late_add':self.add_count();return
  if k=='late_remove':self.remove_count();return
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):
   self.cast_paid('answer',targets=() if k=='source_exiled' else ('source',));self.settle();self.move('answer','graveyard')
   if k=='source_exiled':
    for r,o in self.objects.items():
     if o['zone']=='battlefield' and self.creature(r):self.move(r,'exile')
   else:self.move('source','graveyard' if k=='source_destroyed' else 'hand')
   self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.source_resolved()
   return
  if k in ('counter_layer','pump_expiry'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k=='counter_layer':self.counter_bonus=1
   else:self.pump_bonus=3
   self.done();self.emit('cleanup');self.cleanup_model();self.account_death();self.done();return
  if k=='humility':self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done();return
  if k.startswith('control_'):
   if self.protected_source():self.give_source()
   else:
    self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.objects['source']['player']=q;self.enter('theft');self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True
   self.control_extra()
   if self.protected_source():self.emit('choose_dialog',player=p,value=1)
   self.cast_paid('return',targets=() if self.protected_source() else ('theft',));self.settle();self.move('return','graveyard')
   if not self.protected_source():self.move('theft','graveyard')
   self.objects['source']['player']=p;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=p,value=c,index=-1);self.valid_ref=True;return
  if k=='multiple_sources':self.cast_paid('source2');self.settle();self.enter('source2');self.done();return
  self.extra_run()



_ArtifactPilotBoard=Board
_ArtifactPilotExpand=expand
COMMON=('zero','one','many','late_add','late_remove','pending_add','pending_remove','source_bounced','source_replayed','source_destroyed','source_exiled','source_countered','short_generic','short_color','counter_layer','pump_expiry','humility','humility_before','humility_zero','control_return','control_other_count','multiple_sources','lignify_source','combat_unblocked','combat_blocked')
MATRIX_MODES={c:COMMON for c in IDS}
for c in (6745,6748):MATRIX_MODES[c]+=('artifact_land','artifact_creature','artifact_added','artifact_token','token_dies','animated_land_dies','hand_grave_exile','opponent_change','own_control_loss')
MATRIX_MODES[6748]+=('keyword_lost','keyword_restored','flying_attack','flying_defense')
MATRIX_MODES[10196]+=('grave_exile','foreign_grave_exile','grave_return','reanimate','mill','discard','artifact_token','token_dies','animated_land_dies','grave_multitype','hand_battlefield_exile','opponent_change')
MATRIX_MODES[10299]+=('short_other_color','two_colors','four_colors','five_colors','colorless','mono','multicolor_noncreature','recolor_other','recolor_source','recolor_expiry','color_added','color_added_removed','type_removed','animated_lands','ally_control_loss','ally_control_gain','ally_pump','ally_lignify','ally_humility_restore')

def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[s['csvid']]) for p in (0,1)]

class ArtifactMatrix(MatrixLifecycle,_ArtifactPilotBoard):
 def build(self):
  _ArtifactPilotBoard.build(self);self.matrix_init();self.artifact_added=set();self.lignified=set();self.damage={};self.painter_color=None;self.ally_bonus=0;c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==10299:
   members=['three','two']
  else:members=[r for r in self.objects if r!='source' and self.qualifies(r)]
  if k in ('zero','one','humility_zero'):
   for r in members[int(k=='one'):]:self.drop(r)
  if k in ('many','control_other_count'):
   for i in range(3):self.add(f'extra{i}',self.member(),q if k=='control_other_count' else p,'graveyard' if c==10196 else 'battlefield')
  if k in ('late_add','pending_add'):
   n='Naturalize' if c==10196 else 'Shimmer Myr' if c!=10299 else 'Winged Coatl';self.add('addition',n,p,'hand')
  if k in ('late_remove','pending_remove'):self.add('removal','Boomerang',p,'hand') if c!=10196 else self.add('crypt',"Tormod's Crypt",p,'battlefield')
  if k=='opponent_change':self.add('other_change','Naturalize',p,'hand') if c!=10196 else self.add('crypt',"Tormod's Crypt",q,'battlefield')
  if k in ('artifact_land','animated_land_dies'):self.add('artifact_land','Seat of the Synod',p,'battlefield')
  if k=='artifact_creature':self.add('extra_myr','Darksteel Myr',p,'battlefield')
  if k=='artifact_added':self.add('coating','Liquimetal Coating',p,'battlefield')
  if k in ('artifact_token','token_dies'):self.add('sire','Myr Sire',p,'battlefield');self.add('kill_sire','Murder',p,'hand')
  if k=='token_dies':self.add('kill_token','Murder',p,'hand')
  if k=='animated_land_dies':self.add('animate','Natural Affinity',p,'hand');self.add('kill_land','Murder',p,'hand')
  if k in ('own_control_loss','ally_control_loss','ally_control_gain'):self.add('ally_theft','Confiscate',q if k!='ally_control_gain' else p,'hand');self.add('ally_return','Disenchant',p,'hand')
  if k=='hand_grave_exile':
   for zone in ('hand','graveyard','exile'):self.add('ignored_'+zone,'Spellbook',p,zone)
  if k=='hand_battlefield_exile':
   for zone in ('hand','battlefield','exile'):self.add('ignored_'+zone,'Spellbook',p,zone)
  if k=='grave_multitype':self.add('land_card','Seat of the Synod',p,'graveyard');self.add('creature_card','Darksteel Myr',p,'graveyard')
  if k in ('grave_exile','foreign_grave_exile'):self.add('crypt',"Tormod's Crypt",q if k=='foreign_grave_exile' else p,'battlefield')
  if k in ('grave_return','reanimate'):self.add('retrieval','Reconstruction' if k=='grave_return' else 'Reanimate',p,'hand')
  if k=='mill':
   self.add('millstone','Millstone',p,'battlefield');self.add('millcard','Spellbook',p,'library');s=self.setup.pop();i=next(i for i,z in enumerate(self.setup) if z[1]==p and z[2]==ZONES['library']);self.setup.insert(i,s);self.library[p].remove('millcard');self.library[p].insert(0,'millcard')
  if k=='discard':self.add('discard0','Spellbook',p,'hand');self.add('discard1','Darksteel Myr',p,'hand');self.add('discarder','Mind Rot',q,'hand')
  if k=='lignify_source':self.add('lignify','Lignify',p,'hand')
  if c==10299:
   if k in ('two_colors','four_colors','five_colors','colorless','mono'):
    self.drop('three');self.add('three',{'two_colors':'Qasali Ambusher','four_colors':'Dune-Brood Nephilim','five_colors':'Fusion Elemental','colorless':'Darksteel Myr','mono':'Grizzly Bears'}[k],p,'battlefield')
   if k=='multicolor_noncreature':self.add('noncreature','Veinfire Borderpost',p,'battlefield')
   if k in ('recolor_other','recolor_source'):self.add('lace','Thoughtlace',p,'hand')
   if k=='recolor_expiry':self.add('lens','Distorting Lens',p,'battlefield')
   if k in ('color_added','color_added_removed'):self.add('painter',"Painter's Servant",p,'hand')
   if k=='color_added_removed':self.add('remove_painter','Murder',p,'hand')
   if k=='type_removed':self.add('amoeboid','Amoeboid Changeling',p,'battlefield')
   if k=='animated_lands':self.add('animate','Natural Affinity',p,'hand');self.add('own_land','Dryad Arbor',p,'battlefield');self.add('other_land','Seat of the Synod',q,'battlefield')
   if k=='ally_pump':self.add('ally_pump','Giant Growth',p,'hand')
   if k=='ally_lignify':self.add('ally_blank','Lignify',p,'hand')
   if k=='ally_humility_restore':self.add('blank','Humility',p,'hand');self.add('restore','Disenchant',p,'hand')
  if k in ('combat_blocked','flying_attack','flying_defense'):self.add('wall','Wall of Tanglecord',q,'battlefield')
  if k=='flying_defense':self.add('flying_attacker','Wydwen, the Biting Gale',q,'battlefield')
  self.setup_common()
 def member(self):return 'Woolly Thoctar' if self.csvid==10299 else 'Spellbook'
 def qualifies(self,r,ref='source'):
  o=self.objects[r];p=self.objects[ref]['player'];typ=self.type_line(r)
  return o['player']==p and 'Artifact' in typ and o['zone']==('graveyard' if self.csvid==10196 else 'battlefield') and (self.csvid!=10196 or r not in self.token_meta) if self.csvid!=10299 else o['zone']=='battlefield' and o['player']==p and r!=ref and self.creature(r) and len(self.colors(r))>1
 def type_line(self,r):return ('Artifact ' if r in self.artifact_added else '')+super().type_line(r)
 def creature(self,r):return r not in self.no_creatures and super().creature(r)
 @property
 def no_creatures(self):return {r for r,t in self.type_overrides.items() if t=={'NO_CREATURE'}}
 def colors(self,r):
  colors=set(self.color_overrides.get(r,self.oracle[self.objects[r]['name']]['colors']))
  if r in self.lignified:colors=set(self.oracle[self.objects[r]['name']]['colors'])
  if self.painter_color and self.objects.get('painter',{}).get('zone')=='battlefield' and not self.humility:colors.add(self.painter_color)
  return colors
 def stats(self,ref='source'):
  o=self.objects[ref];data=self.oracle[o['name']];a,b=(int(data[k]) for k in ('power','toughness')) if 'power' in data else (2,2)
  if self.humility:a=b=1
  elif ref in self.lignified:a,b=0,4
  elif self.animated_lands and 'Land' in self.type_line(ref):a=b=2
  if ref in ('source','source2') and not self.humility and ref not in self.no_abilities and self.csvid!=10299:a+=sum(bool(self.qualifies(r,ref)) for r in self.objects)
  if self.csvid==10299 and not self.humility:
   for lord in ('source','source2'):
    if self.objects.get(lord,{}).get('zone')=='battlefield' and lord not in self.no_abilities and self.qualifies(ref,lord):a+=len(self.colors(ref));b+=len(self.colors(ref))
  if ref=='source':a+=self.counter_bonus+self.pump_bonus;b+=self.counter_bonus+self.pump_bonus
  if ref=='three' and self.mode=='ally_pump':a+=self.ally_bonus;b+=self.ally_bonus
  return a,b
 def cost(self,r):return list(ZERO) if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}' else super().cost(r)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']!='battlefield' or not self.creature(r):continue
   vals=dict(zip(('power','toughness'),self.stats(r)))
   if r=='source':vals.update(tapped=self.tapped[r],damage=self.source_damage,plus1_counters=self.counter_bonus)
   for prop,v in vals.items():
    if r=='source' and not self.valid_ref:self.emit('assert_matching_permanents',player=o['player'],index=self.csvid,prop=prop,value=v)
    else:self.observe(r,prop,v)
 def cleanup_model(self):
  super().cleanup_model();self.artifact_added.clear();self.ally_bonus=0
  if self.mode=='recolor_expiry':self.color_overrides.clear()
 def before_source(self):
  self.ally_bonus=0
  if self.mode=='type_removed':self.next_turn();self.next_turn()
 def add_count(self,*,response=False):
  if self.csvid==10196:self.cast_paid('addition',targets=('own0',),response=response);self.settle(response=response);self.move('addition','graveyard');self.move('own0','graveyard')
  else:self.cast_paid('addition',response=response);self.settle(response=response);self.enter('addition')
  if not response:self.done()
 def crypt(self,*,response=False):
  p=self.objects['crypt']['player'];self.emit('choose_player',player=p,value=p);self.emit('activate_response' if response else 'activate','crypt',value=1);self.stack+=1;self.emit('assert_stack',value=self.stack);self.emit('assert_choices_consumed');self.settle(response=response);self.move('crypt','graveyard')
  for r,o in self.objects.items():
   if o['player']==p and o['zone']=='graveyard':self.move(r,'exile')
 def remove_count(self,*,response=False):
  if self.csvid==10196:self.crypt(response=response)
  else:
   r='three' if self.csvid==10299 else 'own0';self.cast_paid('removal',targets=(r,),response=response);self.settle(response=response);self.move('removal','graveyard');self.move(r,'hand')
  if not response:self.done()
 def combat(self,*,blocked=False,flying=False):
  self.next_turn();self.next_turn();p,q=self.owner,self.foe;r='three' if self.csvid==10299 else 'source';power=self.stats(r)[0];self.emit('begin_attackers');self.emit('attack',r,value=1);self.tapped[r]=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');legal=blocked and not flying
  if blocked:self.emit('block','wall',other=r,value=int(legal))
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if legal:
   if power>=self.stats('wall')[1]:self.move('wall','graveyard')
   else:self.observe('wall','damage',power)
  else:self.life[q]-=power
  self.done()
 def bind_current_copy(self,r):
  o=self.objects[r];count=sum(x['zone']=='battlefield' and x['player']==o['player'] and x['name']==o['name'] for x in self.objects.values());self.emit('bind_permanent_copy' if count>1 else 'bind_permanent',r,player=o['player'],value=self.rows[o['name']]['csvid'],index=0 if count>1 else -1)
 def extra_run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe
  if k in ('combat_unblocked','combat_blocked','flying_attack'):self.combat(blocked=k!='combat_unblocked',flying=c==6748 and not self.humility);return
  if k in ('keyword_lost','keyword_restored'):
   self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done()
   if k=='keyword_restored':self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done()
   self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','ground',other='source',value=int(k=='keyword_lost'));self.emit('advance_combat');power=self.stats()[0];self.emit('combat_damage');self.settle();self.emit('end_combat')
   if k=='keyword_lost':self.move('source','graveyard');self.move('ground','graveyard')
   else:self.life[q]-=power
   self.done();return
  if k=='flying_defense':
   self.next_turn();self.emit('begin_attackers');self.emit('attack','flying_attacker',value=1);self.tapped['flying_attacker']=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block','source',other='flying_attacker',value=1);self.emit('advance_combat');power=self.stats()[0];self.emit('combat_damage');self.settle();self.emit('end_combat');self.move('source','graveyard')
   if power>=self.stats('flying_attacker')[1]:self.move('flying_attacker','graveyard')
   else:self.observe('flying_attacker','damage',power)
   self.done();return
  if k=='lignify_source':self.cast_paid('lignify',targets=('source',));self.settle();self.enter('lignify');self.lignified.add('source');self.no_abilities.add('source');self.done();return
  if k=='artifact_added':
   self.emit('choose_target','nonartifact',player=p);self.emit('activate','coating',value=1);self.tapped['coating']=1;self.emit('assert_stack',value=1);self.settle();self.artifact_added.add('nonartifact');self.done();self.emit('cleanup');self.cleanup_model();self.done();return
  if k in ('artifact_token','token_dies'):
   self.cast_paid('kill_sire',targets=('sire',));self.settle();self.move('kill_sire','graveyard');self.move('sire','graveyard');self.objects['created_myr']=dict(name='Myr',player=p,zone='battlefield');self.owners['created_myr']=p;self.tapped['created_myr']=0;self.token_meta['created_myr']=dict(power=1,toughness=1,color=0);self.emit('bind_permanent','created_myr',player=p,value=self.rows['Myr']['csvid'],index=-1)
   for prop,v in (('token',1),('artifact',1),('color',0),('power',1),('toughness',1)):self.emit('assert_matching_permanents',player=p,index=self.rows['Myr']['csvid'],prop=prop,value=v)
   self.done()
   if k=='token_dies':self.cast_paid('kill_token',targets=('created_myr',));self.settle();self.move('kill_token','graveyard');self.move('created_myr','ceased');self.done()
   return
  if k=='animated_land_dies':self.cast_paid('animate');self.settle();self.move('animate','graveyard');self.animated_lands=True;self.done();self.cast_paid('kill_land',targets=('artifact_land',));self.settle();self.move('kill_land','graveyard');self.move('artifact_land','graveyard');self.done();self.emit('cleanup');self.animated_lands=False;self.done();return
  if k in ('grave_exile','foreign_grave_exile'):self.crypt();self.done();return
  if k in ('grave_return','reanimate'):
   ref='grave0' if k=='grave_return' else 'grave2';self.emit('choose_zone_card',player=p,value=self.rows[self.objects[ref]['name']]['csvid']);self.cast_paid('retrieval');self.settle();self.move('retrieval','graveyard')
   if k=='grave_return':self.move(ref,'hand')
   else:self.enter(ref);self.life[p]-=3
   self.done();return
  if k=='mill':self.fund(p,[2,0,0,0,0,0]);self.emit('choose_player',player=p,value=p);self.emit('activate','millstone',value=1);self.wallet[p]=list(ZERO);self.tapped['millstone']=1;self.emit('assert_stack',value=1);self.settle();self.move('millcard','graveyard');self.move(f'deck{p}_0','graveyard');self.done();return
  if k=='discard':self.next_turn();self.emit('discard_policy',value=1);self.cast_paid('discarder',player_target=p);self.settle();self.move('discarder','graveyard');self.move('discard0','graveyard');self.move('discard1','graveyard');self.done();return
  if k=='opponent_change':
   if c==10196:self.crypt();self.done();return
   self.cast_paid('other_change',targets=('foreign0',));self.settle();self.move('other_change','graveyard');self.move('foreign0','graveyard')
   self.done();return
  if k in ('own_control_loss','ally_control_loss','ally_control_gain'):
   r='own0' if c!=10299 else 'foreign_three' if k=='ally_control_gain' else 'three';actor=self.objects['ally_theft']['player']
   if self.current!=actor:self.next_turn()
   self.cast_paid('ally_theft',targets=(r,));self.settle();self.enter('ally_theft');self.objects[r]['player']=actor;self.bind_current_copy(r);self.done();self.cast_paid('ally_return',targets=('ally_theft',));self.settle();self.move('ally_return','graveyard');self.move('ally_theft','graveyard');self.objects[r]['player']=self.owners[r];self.bind_current_copy(r);self.done();return
  if k in ('recolor_other','recolor_source'):r='source' if k=='recolor_source' else 'three';self.cast_paid('lace',targets=(r,));self.settle();self.move('lace','graveyard');self.color_overrides[r]={'U'};self.done();return
  if k=='recolor_expiry':self.emit('choose_target','three',player=p);self.emit('activate','lens',value=1);self.tapped['lens']=1;self.emit('assert_stack',value=1);self.emit('choose_color',player=p,value=2);self.settle();self.color_overrides['three']={'U'};self.done();self.emit('cleanup');self.cleanup_model();self.done();return
  if k in ('color_added','color_added_removed'):
   self.cast_paid('painter');self.emit('choose_color',player=p,value=2);self.settle();self.enter('painter');self.painter_color='U';self.done()
   if k=='color_added_removed':self.cast_paid('remove_painter',targets=('painter',));self.settle();self.move('remove_painter','graveyard');self.move('painter','graveyard');self.done()
   return
  if k=='type_removed':self.emit('choose_target','three',player=p);self.emit('choose_dialog',player=p,value=1);self.emit('activate','amoeboid',value=1);self.tapped['amoeboid']=1;self.emit('assert_stack',value=1);self.settle();self.type_overrides['three']=set();self.done();self.emit('cleanup');self.type_overrides.clear();self.done();return
  if k=='animated_lands':self.cast_paid('animate');self.settle();self.move('animate','graveyard');self.animated_lands=True;self.done();self.emit('cleanup');self.animated_lands=False;self.done();return
  if k=='ally_pump':self.cast_paid('ally_pump',targets=('three',));self.settle();self.move('ally_pump','graveyard');self.ally_bonus=3;self.done();self.emit('cleanup');self.cleanup_model();self.done();return
  if k=='ally_lignify':self.cast_paid('ally_blank',targets=('three',));self.settle();self.enter('ally_blank');self.lignified.add('three');self.no_abilities.add('three');self.done();return
  if k=='ally_humility_restore':self.cast_paid('blank');self.settle();self.enter('blank');self.humility=True;self.done();self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.done();return
 def run(self):
  if self.mode=='short_other_color':
   p=self.owner;self.emit('turn',player=p);self.fund(0,ZERO);self.fund(1,ZERO);fee=self.cost('source');fee[5]-=1;self.fund(p,fee);self.done();self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  MatrixLifecycle.run(self)

def Board(c,name,mode,owner,rows,oracle):return (ArtifactMatrix if mode in MATRIX_MODES[c] else _ArtifactPilotBoard)(c,name,mode,owner,rows,oracle)

def expand(name,c,d,s,selected,rows,oracle):
 out=_ArtifactPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:
   row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Independent own battlefield artifacts versus own grave artifact CARDS, fixed printed1/1 or0/1Flying, actual type/token/animated-land/destruction/exile/return/mill/discard/current-controller/count changes. Knight other-own-multicolor CREATURES, source excluded, unique2/3/4/5 colors, actual replacement/addition/expiry, noncreatures/land/type/foreign controls. True paid casts and pending responses, source lifecycle/Humility/counters/pump/layers/multiple sources and actual Flying attack/defense.']
   row['_recipe']['untested_components']=['All16 pilot001 literal BODY/FULL rows preserved. Moonlace/Prismatic Lace/Cerulean Wisps absent pinned Oracle and Scuttlemutt unimplemented; skipped. No synthetic type/color/count/token/history/life. Arbitrary multiplayer and discretionary AI block allocations outside scope.']
 return out

_ArtifactOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _ArtifactOperations([s])
