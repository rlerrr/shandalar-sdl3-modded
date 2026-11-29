"""Actual own-artifact generic payments and independent whole printed riders."""
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from buyback_remaining_compositions_recipes import Board as PaidBoard
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from activated_graveyard_retrieval_recipes import setup_record,action
from recipes import cost_from_oracle
FAMILY='improvise_paid_creature_and_grant_riders';PREFIX='ImprovisePaidCreatureAndGrantRidersRecipe';SEED=9020
PROFILE=Path(__file__).with_name('data')/'improvise_paid_creature_and_grant_riders_wave9_profiles.json'
GIANT,FEN,ASSEMBLER,STATUARY,BRAWLER,RAIDERS=16697,16701,16703,16734,16806,16827
SOURCES=(GIANT,FEN,ASSEMBLER,STATUARY,BRAWLER,RAIDERS)
VARIANTS={c:('paid_0',) for c in SOURCES}
GAPS=['Actual own untapped artifacts pay generic1 each after mana abilities; no synthetic discount/tap/flags or forced unoffered AI strategy. Controls calibrate actual option0 and unique artifact targets before wider inputs.','Initial source-only controls prove paid entry and real artifact taps, plus Statuary actual paid own nonartifact grant. Complete printed combat/owner/timing/normal-cost contrasts will follow in a separately generated pilot matrix preserving captured controls. No arbitrary nested resolution window is claimed.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
 p=profiles()['sources'].get(r.get('name',''))
 if c not in SOURCES or not p or p['registry']['csvid']!=c or not exact(p['oracle'],r) or r['layout']!='normal':raise ValueError('whole pinned Improvise creature/grant record required')
 if c==STATUARY:
  if r['type_line']!='Artifact' or r['oracle_text']!=p['oracle']['oracle_text']:raise ValueError('exact own nonartifact grant required')
 elif 'Improvise' not in r['keywords'] or 'Creature' not in r['type_line']:raise ValueError('printed Improvise creature required')
 return dict(csvid=c,model='own_nonartifact_grant' if c==STATUARY else 'intrinsic_improvise',printed_cost=r['mana_cost'],payment=cost_from_oracle(r),power=r.get('power'),toughness=r.get('toughness'),keywords=r['keywords'],oracle_text=r['oracle_text'])
def variants(s):return list(VARIANTS[s['csvid']])
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('exact Improvise scene scope required')
def spec(d,r):
 p=profiles()['sources'].get(r.get('name','')) if r else None
 if not p:raise ValueError('source pin required')
 s=classify(r,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(s,d.get('params')) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact Improvise declaration required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('all6 whole profile records required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(v,dict(oracle=oracle.get(n),registry=rows.get(n))) or rows[n]['kind']!='card' or oracle[n]['layout']!='normal':raise ValueError('whole source/witness drift '+n)
  if n in p['sources']:classify(oracle[n],rows[n]['csvid'])

class Board(PaidBoard):
 def build(self):
  for p in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain','Plains')*2):self.add(f'deck_{p}_{i}',n,p,'library')
  for i in range(2):self.add('artifact'+str(i),'Spellbook',self.owner,'battlefield')
  self.add('foe_artifact','Spellbook',self.foe,'battlefield');self.add('nonartifact','Grizzly Bears',self.owner,'battlefield')
  if self.csvid==STATUARY:self.add('granted','Hill Giant',self.owner,'hand')
 def cast_paid(self,r,arts):
  p=self.objects[r]['player'];fee=self.cost(r);wallet=list(fee);wallet[0]=max(0,wallet[0]-len(arts));self.fund(p,wallet)
  if arts:
   self.emit('choose_dialog',player=p,value=0)
   for a in arts:self.emit('choose_target',ref=a,player=p)
  self.emit('cast',ref=r,value=1);self.pools[p]=list(ZERO);self.move(r,'pending')
  for a in arts:self.tapped[a]=True
  self.emit('assert_stack',value=1);self.observe(r,'in_hand',0);self.mana('assert_mana',p,ZERO);self.emit('announce_spell',ref=r);self.state();self.settle();self.move(r,'battlefield');self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid']);self.state()
 def run(self):
  self.begin()
  if self.csvid==STATUARY:self.cast_paid('source',[]);self.cast_paid('granted',['artifact0','artifact1','source'])
  else:self.cast_paid('source',['artifact0','artifact1'])
def trial(c,n,v,rows,oracle):
 mode,p=v.rsplit('_',1);b=Board(c,n,mode,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v0 in v:
  b=trial(cid,name,v0,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{v0}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v0,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS))))
 return out


# Complete matrix is additive; paid0 stays the exact six captured controls.
_CONTROL_TRIAL=trial
COMMON=('paid_0','paid_1','normal_0','short_0','wrong_color_0','tapped_artifacts_0','foe_artifacts_0','nonartifacts_0','counter_0','fresh_artifact_0','floor_0')
VARIANTS={c:COMMON for c in SOURCES}
VARIANTS[ASSEMBLER]=tuple(v for v in COMMON if v!='wrong_color_0')
VARIANTS[GIANT]+=('fresh_combat_0','trample_0')
VARIANTS[FEN]+=('artifact_block_0','normal_block_0')
VARIANTS[BRAWLER]+=('menace_single_0','menace_two_0')
VARIANTS[RAIDERS]+=('ground_block_0','air_block_0')
VARIANTS[STATUARY]=('paid_0','paid_1','normal_0','short_0','wrong_color_0','tapped_artifacts_0','foe_artifacts_0','nonartifacts_0','counter_0','artifact_negative_0','opponent_negative_0','source_removed_0')

class MatrixBoard(Board):
 def cost(self,r):
  if self.objects[r]['name']=='Memnite':
   if self.oracle['Memnite']['mana_cost']!='{0}':raise ValueError('exact printed zero-cost artifact witness required')
   return list(ZERO)
  return super().cost(r)
 def change(self,r,*,name=None,player=None,zone=None,tapped=False):
  o=self.objects[r];o.update(name=name or o['name'],player=o['player'] if player is None else player,zone=zone or o['zone']);self.true_owner[r]=o['player'];self.tapped[r]=tapped
  self.setup=[(s[0],o['player'],ZONES[o['zone']],self.rows[o['name']]['csvid'],1 if tapped else 0) if s[0]==r else s for s in self.setup]
 def build(self):
  super().build();m,p,q=self.mode,self.owner,self.foe
  if m in ('tapped_artifacts','foe_artifacts','nonartifacts'):
   for i in range(2):self.change('artifact'+str(i),tapped=m=='tapped_artifacts',player=q if m=='foe_artifacts' else p,name='Grizzly Bears' if m=='nonartifacts' else None)
  if m=='fresh_artifact':self.change('artifact1',name='Memnite',zone='hand')
  if m=='floor':
   for i in range(2,7):self.add('artifact'+str(i),'Spellbook',p,'battlefield')
  if m=='counter':self.add('answer','Counterspell',q,'hand')
  if self.csvid==STATUARY:
   if m=='artifact_negative':self.change('granted',name='Juggernaut')
   if m=='opponent_negative':self.change('granted',player=q)
   if m=='source_removed':self.add('remove','Disenchant',q,'hand')
  if m in ('trample','artifact_block','normal_block','ground_block','air_block','menace_single','menace_two'):
   self.add('blocker','Memnite' if m=='artifact_block' else 'Air Elemental' if m=='air_block' else 'Wall of Stone' if m.startswith('menace_') else 'Runeclaw Bear',q,'battlefield')
   if m=='menace_two':self.add('blocker2','Wall of Stone',q,'battlefield')
 def matrix_cast(self,r,arts,*,normal=False,reject=False,counter=False):
  p=self.objects[r]['player'];base=self.cost(r);wallet=list(base);wallet[0]=max(0,base[0]-len(arts))
  if normal:wallet=list(base)
  if reject:
   if self.mode=='short':wallet[next(i for i in range(6) if wallet[i])]-=1
   elif self.mode=='wrong_color':i=next(i for i in range(1,6) if wallet[i]);wallet[i]-=1;wallet[0]+=1
  self.fund(p,wallet)
  if reject:
   self.emit('cast',ref=r,value=0);self.emit('assert_stack',value=0);self.observe(r,'in_hand',1);self.state();return False
  if arts or normal:
   self.emit('choose_dialog',player=p,value=1 if normal else 0)
   if not normal:
    for a in arts:self.emit('choose_target',ref=a,player=p)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.move(r,'pending')
  if not normal:
   for a in arts:self.tapped[a]=True
  self.emit('assert_stack',value=1);self.mana('assert_mana',p,ZERO);self.emit('announce_spell',ref=r);self.state()
  if counter:
   q=1-p;self.fund(q,self.cost('answer'));self.emit('cast_response',ref='answer',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('answer','graveyard');self.move(r,'graveyard');self.emit('assert_stack',value=0)
  else:self.settle();self.move(r,'battlefield');self.emit('bind_permanent_copy',ref=r,player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  self.state();return not counter
 def age(self):
  for _ in range(2):self.turn_next()
  self.emit('turn',player=self.owner);self.state()
 def combat(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c!=GIANT:self.age()
  self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.tapped['source']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  blocked=m in ('trample','normal_block','air_block','menace_two');offered=m!='fresh_combat'
  if offered:self.emit('block',ref='blocker',other='source',value=0 if m in ('artifact_block','ground_block','menace_single') else 1)
  if m=='menace_two':self.emit('block',ref='blocker2',other='source',value=1)
  self.emit('advance_combat');self.observe('source','blocked',int(blocked))
  if m.startswith('menace_'):
   # Final native declaration proves the one-vs-two requirement. No guessed
   # multi-block damage distribution is asserted in this boundary control.
   self.state();return
  self.emit('combat_damage');self.settle();self.emit('end_combat')
  power=int(self.oracle[self.name]['power'])
  if m=='trample':self.move('blocker','graveyard');self.damage['source']=2;self.life[q]-=power-2
  elif m=='normal_block':self.move('blocker','graveyard');self.damage['source']=2
  elif m=='air_block':self.move('source','graveyard');self.move('blocker','graveyard')
  else:self.life[q]-=power
  self.state()
 def grant(self):
  p,q,m=self.owner,self.foe,self.mode;self.cast_paid('source',[])
  if m=='source_removed':
   self.fund(q,self.cost('remove'));self.emit('choose_target',ref='source',player=q);self.emit('cast',ref='remove',value=1);self.pools[q]=list(ZERO);self.settle();self.move('source','graveyard');self.move('remove','graveyard');self.state()
  if m=='opponent_negative':self.emit('turn',player=q)
  reject=m in ('short','wrong_color','tapped_artifacts','foe_artifacts','nonartifacts','artifact_negative','opponent_negative','source_removed')
  self.matrix_cast('granted',['artifact0','artifact1','source'],normal=m=='normal',reject=reject,counter=m=='counter')
 def run(self):
  self.begin();m=self.mode
  if self.csvid==STATUARY:self.grant();return
  if m=='fresh_artifact':self.witness('artifact1');self.emit('bind_permanent_copy',ref='artifact1',player=self.owner,value=self.rows['Memnite']['csvid']);self.observe('artifact1','sick',1);self.state()
  arts=['artifact0','artifact1']
  if m=='floor':arts=['artifact'+str(i) for i in range(self.cost('source')[0])]
  reject=m in ('short','wrong_color','tapped_artifacts','foe_artifacts','nonartifacts')
  entered=self.matrix_cast('source',arts,normal=m=='normal',reject=reject,counter=m=='counter')
  if entered and m in ('fresh_combat','trample','artifact_block','normal_block','ground_block','air_block','menace_single','menace_two'):self.combat()

def trial(c,n,v,rows,oracle):
 if v=='paid_0':return _CONTROL_TRIAL(c,n,v,rows,oracle)
 mode,p=v.rsplit('_',1);b=MatrixBoard(c,n,mode,int(p),rows,oracle);b.run();return b
def matrix_setup(row,zones,names):
 if row[4]==1:return dict(ref=row[0],player=row[1],zone=zones[row[2]],name=names[row[3]],state=['tapped'])
 return setup_record(row,zones,names)
def expand(name,cid,d,s,v,rows,oracle):
 require_variants(s,v);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={i:z for z,i in ZONES.items()};out=[]
 for v0 in v:
  b=trial(cid,name,v0,rows,oracle);out.append(dict(name=f'{PREFIX}_{cid}_{v0}',card=name,fixture='empty_main',seed=SEED,setup=[matrix_setup(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v0,params=d['params'],oracle_text=d['oracle_text'],untested_components=list(GAPS))))
 return out
