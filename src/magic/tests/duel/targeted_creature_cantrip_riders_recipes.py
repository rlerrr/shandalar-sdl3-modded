"""Required-creature-target paid cantrips with complete public rider receipts."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='targeted_creature_cantrip_riders'
PREFIX='TargetedCreatureCantripRidersRecipe'
PROFILE=Path(__file__).parent/'data/targeted_creature_cantrip_riders_wave9_profiles.json'
KINDS={11286:'counter',3274:'shadow',9872:'snake',11380:'protection'}
COMMON=('effect_0','effect_1','unfunded_0','wrong_color_1','countered_0','removed_0','hexproof_0','foreign_1','cleanup_0','replay_0','one_card_0','opponent_target_0')
EXTRA={11286:('zero_toughness_0','indestructible_0','counter_persists_0','plusminus_cancel_0','recast_0','repeat_0'),3274:('ground_attack_0','ground_attack_1','shadow_block_0','normal_defend_0','shadow_defend_1','expiry_0','late_entry_0'),9872:('blue_0','green_1','flying_loss_0','ability_loss_0','ability_loss_1','counter_layer_0','growth_before_0','growth_after_0','expiry_0'),11380:('artifact_block_0','artifact_block_1','colored_artifact_block_0','artifact_damage_0','nonartifact_damage_0','artifact_target_0','detach_0','expiry_0')}
CONTROLS={11286:'effect_0',3274:'ground_attack_0',9872:'flying_loss_0',11380:'detach_0'}
WITNESSES={'Grizzly Bears','Hill Giant','Memnite','Darksteel Myr','Air Elemental','Royal Assassin','Soltari Foot Soldier','Wall of Wood','Tidehollow Strix','Goblin Chariot','Spellbook','Bonesplitter','Rod of Ruin','Plains','Mountain','Island','Swamp','Forest','Counterspell','Unsummon',"Ranger's Guile",'Arbor Armament','Giant Growth'}
STATIC={'Grizzly Bears','Hill Giant','Memnite','Air Elemental','Wall of Wood'}
COLOR_BITS={'B':2,'U':4,'G':8,'R':16,'W':32}
GAPS=['Empty-library terminal-loss drafts remain unselected until a real resolve exit is observed; drawing the actual last card is selected and legal. Never substitute expected no-loss or result-1.','cast_response requires a pending spell, not an activation parent. Artifact damage prevention is exercised by actual combat; no fabricated pending-ability response boundary.','Hybrid Snakeform uses one uniquely affordable colored payment combination, no unoffered choice dialog/AI preference. No raw counter/ability/history setters or illegal artifact target choice.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get((o or {}).get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal' or o.get('type_line')!='Instant':raise ValueError('whole exact creature cantrip required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('unpiloted source')
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],target='one_required_creature',target_controller='either',draw=1,clauses=[o['oracle_text']])
def variants(p):return list(COMMON)+list(EXTRA[p['csvid']])
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('whole exact cantrip declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pins required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC:raise ValueError('source/witness changed: '+n)
   if o[n].get('layout')!='normal':raise ValueError('normal whole records required')
   if group=='sources':classify(o[n])
class Board(Ledger):
 def add(self,*args,**kwargs):
  super().add(*args,**kwargs);self.cards[args[1]].update(minus=0,shadow=False,protection=False,snake=False,was_snake=False,protected=False)
 def stats(self,c,prop):return super().stats(c,prop)-c['minus']+(1-c[prop] if c['snake'] else 0)
 def build(self):
  p,q,m,k=self.owner,self.foe,self.mode,self.p['kind'];self.drawn=0
  name='Royal Assassin' if m=='ability_loss' else 'Air Elemental' if k=='snake' else 'Memnite' if m=='zero_toughness' else 'Darksteel Myr' if m=='indestructible' else 'Grizzly Bears'
  self.add(name,'first',q if m in ('opponent_target','hexproof') else p,foreign=m=='foreign')
  self.add('Hill Giant','other',p);self.add('Soltari Foot Soldier' if m=='shadow_defend' else 'Memnite' if m=='artifact_damage' else 'Hill Giant','enemy',q,tapped=m=='ability_loss');self.add('Spellbook','noncreature',p)
  for pl in (0,1):
   names=('Plains','Mountain','Island') if pl==p else ('Swamp','Forest','Island')
   for i,n in enumerate(names[:1] if m=='one_card' and pl==p else names):self.add(n,'library_'+str(pl)+'_'+str(i),pl,'library')
  if m=='countered':self.add('Counterspell','response',q,'hand')
  if m in ('removed','recast'):self.add('Unsummon','response',p,'hand')
  if m=='hexproof':self.add("Ranger's Guile",'response',q,'hand')
  if m in ('plusminus_cancel','counter_layer'):self.add('Arbor Armament','prelude',p,'hand')
  if m in ('growth_before','growth_after'):self.add('Giant Growth','prelude',p,'hand')
  if m=='repeat':self.add(self.name,'again',p,'hand')
  if m=='late_entry':self.add('Goblin Chariot','late',p,'hand')
  if m=='artifact_target':self.add('Rod of Ruin','artifact_source',p,'hand')
  if m=='detach':self.add('Bonesplitter','equipment',p,'hand')
  if self.attacking():
   blocker='Soltari Foot Soldier' if m=='shadow_block' else 'Wall of Wood' if m=='flying_loss' or k=='snake' and m=='expiry' else 'Tidehollow Strix' if m=='colored_artifact_block' else 'Memnite' if k=='protection' or m=='late_entry' else 'Hill Giant'
   self.add(blocker,'blocker',q)
  self.seen={(self.zone_player(c),c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values()}
 def attacking(self):return self.mode in ('ground_attack','shadow_block','flying_loss','artifact_block','colored_artifact_block','expiry','late_entry')
 def defending(self):return self.mode in ('normal_defend','shadow_defend','artifact_damage','nonartifact_damage')
 def age(self):
  for _ in range(2):self.active=1-self.active;self.emit('advance_scheduled_turn',value=self.active)
  self.emit('untap_step',player=self.owner);self.emit('turn',player=self.owner,value=0)
  for pl in (0,1):self.fund(pl,[0]*6)
  for c in self.cards.values():
   if c['zone']=='battlefield' and c['player']==self.owner:c['tapped']=False
 def source_price(self):
  if self.p['kind']=='snake':return [2,0,int(self.mode=='blue' or self.owner==1 and self.mode!='green'),int(not(self.mode=='blue' or self.owner==1 and self.mode!='green')),0,0]
  return price(self.o[self.name])
 def cast_source(self,ref='source',allowed=True):
  due=self.source_price();pool=list(due)
  if self.mode=='unfunded':pool=[0]*6
  if self.mode=='wrong_color':
   colored=next(i for i in range(1,6) if pool[i]);pool[4 if colored!=4 else 2]+=pool[colored];pool[colored]=0
  self.fund(self.owner,pool)
  if allowed:self.emit('require_can_cast',ref=ref,value=1);self.emit('choose_target',player=self.owner,ref='first')
  self.emit('cast',ref=ref,value=int(allowed));self.emit('assert_choices_consumed')
  if allowed:self.cards[ref]['zone']='stack';self.stack=1;self.pools[self.owner]=[a-b for a,b in zip(pool,due)]
  self.emit('assert_stack',value=self.stack);self.money()
 def apply(self):
  c=self.cards['first']
  if c['zone']!='battlefield' or c['protected']:return
  k=self.p['kind']
  if k=='counter':
   c['minus']+=1;cancel=min(c['counters'],c['minus']);c['counters']-=cancel;c['minus']-=cancel
  elif k=='shadow':c['shadow']=True
  elif k=='snake':c['snake']=c['was_snake']=True
  else:
   c['protection']=True
   if 'equipment' in self.cards:self.cards['equipment']['attached']=None
  self.cards['library_'+str(self.owner)+'_'+str(self.drawn)]['zone']='hand';self.drawn+=1
  if self.stats(c,'toughness')<=0:c['zone']='graveyard'
 def receipts(self):
  super().receipts()
  for ref,c in self.cards.items():
   if c['zone']!='battlefield' or not self.typ(c,'Creature'):continue
   self.emit('assert_counter',ref=ref,counter_kind='minus1',value=c['minus'])
   if c['was_snake']:
    color=8 if c['snake'] else sum(COLOR_BITS[x] for x in self.o[c['name']]['colors']);self.emit('assert_card',ref=ref,property='color',value=color);self.emit('assert_matching_permanents',player=c['player'],index=self.rows[c['name']]['csvid'],property='subtype_Snake',value=int(c['snake']))
    oldtype='Human' if c['name']=='Royal Assassin' else 'Elemental';self.emit('assert_matching_permanents',player=c['player'],index=self.rows[c['name']]['csvid'],property='subtype_'+oldtype,value=int(not c['snake']))
  if self.mode=='artifact_target' and self.cards['artifact_source']['zone']=='battlefield':self.emit('can_target_creature',ref='artifact_source',other='first',value=int(not self.cards['first']['protection']));self.emit('can_target_creature',ref='artifact_source',other='other',value=1)
  if self.mode=='detach' and self.cards['equipment']['zone']=='battlefield':self.emit('can_target_creature',ref='equipment',other='first',value=int(not self.cards['first']['protection']))
  if self.mode=='ability_loss':self.emit('can_activate',ref='first',value=int(not self.cards['first']['snake']))
 def cleanup(self):
  self.emit('cleanup');self.emit('refresh')
  for c in self.cards.values():c.update(shadow=False,protection=False,snake=False,boost=0,damage=0)
 def prepare(self):
  if self.attacking() or self.defending() or self.mode=='ability_loss':self.age()
  if self.defending():self.active=1-self.active;self.emit('advance_scheduled_turn',value=self.active);self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe,value=0);self.cards['enemy']['tapped']=False
  if 'prelude' in self.cards and self.mode!='growth_after':
   self.play('prelude',target='first')
   if self.mode=='growth_before':self.cards['first']['boost']+=3
   else:self.cards['first']['counters']+=1
  if self.mode=='artifact_target':self.play('artifact_source',destination='battlefield')
  if self.mode=='detach':
   self.play('equipment',destination='battlefield');self.fund(self.owner,[1,0,0,0,0,0]);self.emit('choose_target',player=self.owner,ref='first');self.emit('activate',ref='equipment',value=1);self.emit('assert_choices_consumed');self.stack=1;self.pools[self.owner]=[0]*6;self.emit('assert_stack',value=1);self.settle();self.cards['equipment']['attached']='first'
 def combat(self):
  defending=self.defending();attack_ref='enemy' if defending else 'late' if self.mode=='late_entry' else 'first';block_ref='first' if defending else 'blocker';a=self.cards[attack_ref];d=self.cards[block_ref]
  self.emit('begin_attackers');self.emit('attack',ref=attack_ref,value=1);a['tapped']=True;self.emit('finish_attackers');self.settle();self.emit('begin_blockers')
  keys=lambda c:[] if c['snake'] else self.o[c['name']].get('keywords',[])
  ashadow=a['shadow'] or 'Shadow' in keys(a);dshadow=d['shadow'] or 'Shadow' in keys(d);allowed=ashadow==dshadow
  if 'Flying' in keys(a) and not('Flying' in keys(d) or 'Reach' in keys(d)):allowed=False
  if a['protection'] and self.typ(d,'Artifact'):allowed=False
  self.emit('block',ref=block_ref,other=attack_ref,value=int(allowed));self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat')
  if allowed:
   da=0 if d['protection'] and self.typ(a,'Artifact') else self.stats(a,'power');dd=0 if a['protection'] and self.typ(d,'Artifact') else self.stats(d,'power');a['damage']+=dd;d['damage']+=da
   if a['damage']>=self.stats(a,'toughness'):a['zone']='graveyard'
   if d['damage']>=self.stats(d,'toughness'):d['zone']='graveyard'
  else:self.life[1-a['player']]-=self.stats(a,'power')
 def run(self):
  self.emit('turn',player=self.owner,value=0)
  for pl in (0,1):self.fund(pl,[0]*6)
  self.prepare();self.receipts();denied=self.mode in ('unfunded','wrong_color');self.cast_source(allowed=not denied)
  if denied:self.receipts();return
  cut=len(self.steps);self.emit('announce_spell',ref='source')
  if self.mode=='countered':self.cast('response',response=True);self.settle(response=True);self.finish('response');self.finish('source')
  elif self.mode in ('removed','hexproof'):
   self.cast('response',target='first',response=True);self.settle(response=True);self.finish('response')
   if self.mode=='removed':self.cards['first'].update(zone='hand',counters=0,minus=0,boost=0,damage=0,shadow=False,snake=False,protection=False)
   else:self.cards['first']['protected']=True;self.cards['first']['boost']+=1
   self.apply();self.finish('source')
  else:self.settle();self.apply();self.finish('source')
  self.receipts()
  if self.mode=='repeat':self.cast_source('again');self.emit('announce_spell',ref='again');self.settle();self.apply();self.finish('again');self.receipts()
  if self.mode=='growth_after':self.play('prelude',target='first');self.cards['first']['boost']+=3;self.receipts()
  if self.mode=='late_entry':self.play('late',destination='battlefield');self.receipts()
  if self.mode=='recast':
   self.play('response',target='first');c=self.cards.pop('first');c.update(zone='hand',counters=0,minus=0,boost=0,damage=0,shadow=False,snake=False,protection=False);self.cards['returned']=c;self.emit('bind_hand_copy',ref='returned',player=c['owner'],index=0,value=self.rows[c['name']]['csvid']);self.play('returned',destination='battlefield');self.emit('begin_attackers');self.emit('attack',ref='returned',value=0);self.receipts()
  if self.mode in ('cleanup','counter_persists','ability_loss','counter_layer','growth_before','growth_after','expiry'):
   self.cleanup()
   if self.mode in ('counter_persists','ability_loss','expiry'):self.age()
   self.receipts()
  if self.attacking() or self.defending():self.combat();self.receipts()
  if self.mode=='replay':
   suffix=self.steps[cut:];self.steps=self.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct supported rider cases required')
 validate_witnesses(o,rows);out=[]
 for v in selected:
  mode,seat=v.rsplit('_',1);b=Board(name,p,mode,int(seat),rows,o);b.run();out.append(dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS)))
 return out
