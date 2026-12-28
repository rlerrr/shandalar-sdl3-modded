"""Actual damage-window redirection and independently asserted prearming legality."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json,re
from recipes import card,cost_from_oracle,step
from counter_condition_recurrence_recipes import exact
from activated_pump_discard_counter_costs_recipes import PilotBoard as PaidBoard
FAMILY='activated_damage_redirection'
PROFILE=Path(__file__).with_name('data')/'activated_damage_redirection_wave9_profiles.json'
AEGIS,BEACON,JADE,STORY=5464,6339,129,1163
MODES={AEGIS:('instant','sorcery','own_spell','creature_damage','second_packet','expiry','preemptive','unused_expiry','countered'),
 BEACON:('spell','combat','repeat','foreign_player','sick','preemptive','replay','countered'),
 JADE:('own_creature','foreign_creature','combat','repeat','player_unchanged','preemptive','replay','countered'),
 STORY:('red','blue_choice','wrong_color','creature_source','repeat','preemptive','replay','countered')}
GAPS=['Expiry of an unused shield before its first damage is untested.',
 'Planeswalker source/recipient combinations and independent activation counterspells remain untested.']
WITNESSES=frozenset(('Counterspell', 'Forest', 'Giant Spider', 'Grizzly Bears', 'Hill Giant', 'Lava Spike', 'Prodigal Pyromancer', 'Prodigal Sorcerer', 'Shock', "Soul's Fire", 'Twiddle', 'Wastes'))
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,csvid):
 if csvid not in MODES or record.get('layout')!='normal' or record.get('card_faces') or record.get('selected_face'):
  raise ValueError('whole normal implemented damage redirection primary required')
 text=record['oracle_text'];kind=None
 if re.fullmatch(r'\{1\}: The next time an instant or sorcery spell would deal damage to you this turn, that spell deals that damage to its controller instead\.',text):kind='spell_reflect'
 if re.fullmatch(r'\{T\}: The next time a source of your choice would deal damage to you this turn, that damage is dealt to this creature instead\.',text):kind='self_redirect'
 if re.fullmatch(r'\{1\}: The next time a source of your choice would deal damage to target creature this turn, that source deals that damage to you instead\.',text):kind='creature_to_you'
 if re.fullmatch(r'As this enchantment enters, choose a color\.\n\{W\}: The next time a source of your choice of the chosen color would deal damage to you this turn, prevent that damage\.',text):kind='color_prevent'
 if kind is None:raise ValueError('complete calibrated Oracle mechanism required')
 return dict(csvid=csvid,printed_cost=record['mana_cost'],kind=kind)
def variants(shape):return [f'{mode}_{seat}' for seat in (0,1) for mode in MODES[shape['csvid']]]
def spec(declaration,record):
 pin=profiles()['sources'].get(record.get('name'))
 if not pin or not exact(pin['oracle'],record):raise ValueError('complete pinned redirection source required')
 shape=classify(record,pin['registry']['csvid']);chosen=declaration.get('variants')
 if declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2 or not exact(declaration.get('params'),shape) or declaration.get('oracle_text')!=record['oracle_text']:
  raise ValueError('exact typed redirection declaration required')
 if type(chosen) is not list or not chosen or any(type(v) is not str for v in chosen) or len(set(chosen))!=len(chosen) or set(chosen)-set(variants(shape)):
  raise ValueError('distinct calibrated redirection variants required')
 return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or set(p['witnesses'])!=WITNESSES or {r['registry']['csvid'] for r in p['sources'].values()}!=MODES.keys():raise ValueError('complete source/witness set required')
 for name,pin in (p['sources']|p['witnesses']).items():
  row=rows.get(name,{})
  if not exact(pin['oracle'],oracle.get(name)) or not exact(pin['registry'],row) or row.get('kind')!='card' or row.get('handler') in (None,'NULL','0') or oracle[name].get('layout')!='normal':raise ValueError('Oracle/registry changed: '+name)
  if name in p['sources'] and row['handler']=='card_dummy':raise ValueError('implemented primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
 validate_witnesses(oracle,rows)
 if csvid!=shape['csvid'] or profiles()['sources'][name]['registry']['csvid']!=csvid or set(chosen)-set(variants(shape)):raise ValueError('exact source/variants required')
 cases=[]
 for variant in chosen:
  mode,seat=variant.rsplit('_',1);b=Board(rows[name],int(seat),mode,rows,oracle);b.run()
  cases.append(dict(name=f'ActivatedDamageRedirectionRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9005,setup=b.setup,steps=b.steps,
   _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS[1:] if csvid==AEGIS else GAPS))))
 return cases

class Board(PaidBoard):
 def witnesses(self):
  self.damage={};p,q,m=self.owner,self.foe,self.mode
  self.add('recipient','Grizzly Bears',q if m=='foreign_creature' else p)
  self.add('attacker','Grizzly Bears',q)
  if m in ('repeat','creature_source','wrong_color','blue_choice'):
   self.add('pinger','Prodigal Sorcerer' if m in ('wrong_color','blue_choice') else 'Prodigal Pyromancer',q)
   if m=='repeat':self.add('untap','Twiddle',q,'hand')
  else:self.add('pinger','Prodigal Pyromancer',q)
  self.add('hit','Lava Spike' if m=='sorcery' else 'Shock',p if m=='own_spell' else q,'hand')
  if m in ('second_packet','expiry') or (self.id==AEGIS and m=='preemptive'):self.add('hit2','Shock',q,'hand')
  self.damage.update({r:0 for r,o in self.objects.items() if 'Creature' in self.oracle[o['name']]['type_line']})

 def fee(self):return [1,0,0,0,0,0] if self.id in (AEGIS,JADE) else [0,0,0,0,0,1] if self.id==STORY else [0]*6
 def emit(self,op,ref='',other='',prop='',*,player=0,value=0,zone=0,index=0,color=0):
  if op in ('choose_trigger_source','choose_optional_target'):
   self.steps.append(step(op,ref=ref,player=player));return
  super().emit(op,ref,other,prop,player=player,value=value,zone=zone,index=index,color=color)
 def play_source(self):
  self.pending('source')
  if self.id==STORY:self.emit('choose_color',player=self.owner,value=2 if self.mode=='blue_choice' else 4)
  self.settle();self.move('source','battlefield')
  if self.id==BEACON:self.stats('source')
 def ready(self):
  if self.id==BEACON and self.mode!='sick':self.go(self.foe);self.go(self.owner);self.observe('source','sick',0)
 def observe_damage(self):
  for r,n in self.damage.items():
   if self.objects[r]['zone']=='battlefield':self.observe(r,'damage',n)
 def mark_damage(self,recipient,amount):
  if isinstance(recipient,int):self.life[recipient]-=amount;return
  self.damage[recipient]+=amount
  if self.damage[recipient]>=int(self.oracle[self.objects[recipient]['name']]['toughness']):self.move(recipient,'graveyard')
 def prearm(self):
  self.pool(self.owner,self.fee(),fund=True)
  self.emit('can_activate','source',value=1)
  if self.id in (DESPAIR,MARTYR):
   if self.owner==0:self.emit('choose_target','cost',player=self.owner)
   self.emit('choose_player',player=self.owner,value=self.owner)
  if self.id==ALCHEMIST and self.owner==0:self.emit('choose_zone_card',player=self.owner,value=self.rows['Forest']['csvid'])
  if self.mode=='prearm_take':self.emit('choose_dialog',player=self.owner,value=1)
  if self.id in (JADE,REGALIA,SHAMAN):self.emit('choose_target','recipient',player=self.owner)
  self.emit('activate','source',value=1);self.choices();self.emit('assert_stack',value=1)
  if self.id not in (AEGIS,SHAMAN) or self.mode=='prearm_take':self.emit('choose_target','pinger',player=self.owner)
  self.settle()
  if self.id in (DESPAIR,MARTYR):self.move('cost','graveyard')
  if self.id==ALCHEMIST:self.move('discard','graveyard')
  self.receipt()
  if self.mode=='unused_expiry':
   self.go(self.foe);self.go(self.owner);self.spell(protect=False)
  elif self.mode=='prearm_take':Board.ping(self,True)
  elif self.id==AEGIS:
   self.spell();self.spell('hit2',protect=False)
  else:self.ping(True)
 def plan_window(self,recipient):
  if self.mode in ('preemptive','prearm_take'):return
  self.pool(self.owner,self.fee(),fund=True)
  # Pass the earlier response to the spell or ability to wait for its damage.
  if self.owner==0 and self.mode!='combat':self.emit('choose_priority',player=self.owner,value=-2)
  self.emit('choose_priority','source')
  if isinstance(recipient,int):self.emit('choose_damage_player',player=self.owner,value=recipient)
  else:self.emit('choose_damage_target',recipient,player=self.owner)
 def outcome(self,recipient,amount,caster,protect):
  if not protect:self.mark_damage(recipient,amount);return
  if self.id==AEGIS:self.mark_damage(caster,amount)
  elif self.id==BEACON:self.mark_damage('source',amount)
  elif self.id==JADE:self.mark_damage(self.owner,amount)
  # Story Circle prevents the chosen matching-color packet completely.
 def spell(self,ref='hit',*,protect=True,recipient=None):
  caster=self.objects[ref]['player'];name=self.objects[ref]['name'];amount=3 if name=='Lava Spike' else 2
  if recipient is None:recipient='recipient' if self.id==JADE and self.mode!='player_unchanged' else self.foe if self.mode=='foreign_player' else self.owner
  if name=='Lava Spike' and caster!=self.active:self.go(caster)
  self.pool(caster,cost_from_oracle(self.oracle[name]),fund=True)
  if isinstance(recipient,int):self.emit('choose_player',player=caster,value=recipient)
  else:self.emit('choose_target',recipient,player=caster)
  self.emit('cast',ref,value=1);self.choices();self.emit('assert_stack',value=1);self.pool(caster)
  if protect:self.plan_window(recipient)
  self.settle();self.move(ref,'graveyard');self.outcome(recipient,amount,caster,protect)
  if protect and self.id==BEACON:self.observe('source','tapped',1)
  self.observe_damage();self.receipt()
 def ping(self,protect):
  recipient='recipient' if self.id==JADE or self.mode=='prearm_take' else self.owner
  self.emit('can_activate','pinger',value=1)
  if isinstance(recipient,int):self.emit('choose_player',player=self.foe,value=recipient)
  else:self.emit('choose_target',recipient,player=self.foe)
  self.emit('activate','pinger',value=1);self.choices();self.emit('assert_stack',value=1);self.observe('pinger','tapped',1)
  if protect:self.plan_window(recipient)
  self.settle();self.outcome(recipient,1,self.foe,protect)
  if protect and self.id==BEACON:self.observe('source','tapped',1)
  self.observe_damage();self.receipt()
 def combat(self,protect):
  if self.active!=self.foe:self.go(self.foe)
  self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  blocked=self.id==JADE
  if blocked:self.emit('block','recipient','attacker',value=1)
  self.emit('advance_combat')
  recipient='recipient' if blocked else self.owner
  if protect:self.plan_window(recipient)
  self.emit('combat_damage');self.settle();self.outcome(recipient,2,self.foe,protect)
  if blocked:self.mark_damage('attacker',2)
  if protect and self.id==BEACON:self.observe('source','tapped',1)
  self.emit('end_combat_step');self.settle();self.observe_damage();self.receipt()
 def replay_action(self,action):
  state=deepcopy((self.objects,self.life,self.active,self.damage));self.emit('capture');action();self.emit('record_state');self.emit('restore');self.emit('ai_roundtrip')
  self.objects,self.life,self.active,self.damage=deepcopy(state);action();self.emit('assert_recorded_state')
 def run(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,fund=True)
  self.receipt()
  if self.mode=='countered':self.countered();return
  self.play_source();self.ready();m=self.mode
  if m in ('preemptive','unused_expiry'):self.prearm();return
  if m in ('combat','creature_damage'):self.combat(m=='combat');return
  if m in ('repeat','creature_source','wrong_color','blue_choice'):
   self.ping(m!='wrong_color')
   if m=='repeat':
    self.pending('untap',target='pinger');self.emit('choose_dialog',player=self.foe,value=1);self.settle();self.move('untap','graveyard');self.observe('pinger','tapped',0);self.ping(False)
   return
  if m=='replay':self.replay_action(lambda:self.spell());return
  if m=='sick':self.observe('source','sick',1);self.emit('can_activate','source',value=0)
  self.spell(protect=m not in ('foreign_player','player_unchanged','sick'))
  if m in ('second_packet','expiry'):
   if m=='expiry':self.go(self.foe);self.go(self.owner)
   self.spell('hit2',protect=False)

ALCHEMIST,DESPAIR,REGALIA,MARTYR,NOVA,RHYSTIC,SHAMAN,DANCER=4425,2433,4477,4018,735,4872,3417,4887
PILOT_IDS=frozenset(MODES)
FOLLOWERS={ALCHEMIST:('spell','creature_source','repeat','sick','no_hand','preemptive','replay','countered'),
 DESPAIR:('player','creature','foreign_player','combat','no_fodder','preemptive','replay','countered'),
 MARTYR:('player','creature','foreign_player','combat','no_fodder','preemptive','replay','countered'),
 REGALIA:('spell','combat','repeat','expiry','preemptive','replay','countered'),
 NOVA:('spell','opponent_creature','combat','repeat','preemptive','replay','countered'),
 RHYSTIC:('unpaid','paid_opponent','decline_pay','creature_source','preemptive','replay','countered'),
 SHAMAN:('pass_one','take_own','take_opponent','prearm_take','repeat','combat','preemptive','replay','countered'),
 DANCER:('blocked','unblocked','other_attacker','noncombat','expiry','no_attacker','replay','countered')}
MODES.update(FOLLOWERS)
FOLLOW_GAPS={c:list(GAPS) for c in FOLLOWERS}
FOLLOW_GAPS[RHYSTIC]+= ['Engine UI omission: the production handler exposes only opponent payment, with no printed controller-payment choice. That optional path is explicitly unobserved; full Oracle is retained and no payment intent is invented.','Actual optional mana-source cancellation is tested for the human payer only; AI payment preferences are not forced.']
FOLLOW_GAPS[DANCER]=['Independent activation counters and multiplayer attack choices remain untested.']
_pilot_classify=classify
def classify(record,csvid):
 if csvid in PILOT_IDS:return _pilot_classify(record,csvid)
 if csvid not in FOLLOWERS or record.get('layout')!='normal' or record.get('card_faces') or record.get('selected_face'):raise ValueError('whole normal follower required')
 text=record['oracle_text'];kind=None
 tests=(
  ('prevent_gain',r'\{1\}\{W\}\{W\}, \{T\}, Discard a card: The next time a source of your choice would deal damage to you this turn, prevent that damage\. You gain life equal to the damage prevented this way\.'),
  ('sac_prevent',r'(?:\{1\}, )?Sacrifice a creature: The next time a source of your choice would deal damage to any target this turn, prevent that damage\.'),
  ('redirect_own',r'\{3\}: The next time a source of your choice would deal damage to you this turn, that damage is dealt to target creature you control instead\.'),
  ('opponent_choose',r'\{3\}, \{T\}: The next time a source of your choice would deal damage to you this turn, that damage is dealt to target creature of an opponent\'s choice instead\.'),
  ('rhystic',r'\{1\}: Any player may pay \{1\}\. If no one does, the next time a source of your choice would deal damage to you this turn, prevent that damage\.'),
  ('enkor_modal',r'\{0\}: The next 1 damage that would be dealt to this creature this turn is dealt to target creature you control instead\.\n\{1\}\{W\}: The next time a source of your choice would deal damage to target creature this turn, that damage is dealt to this creature instead\.'),
  ('attacker_reflect',r'\{2\}\{W\}: The next time target attacking creature would deal combat damage to this creature this turn, that creature deals that damage to itself instead\.'))
 for name,pattern in tests:
  if re.fullmatch(pattern,text):kind=name;break
 if kind is None:raise ValueError('complete follower Oracle mechanism required')
 return dict(csvid=csvid,printed_cost=record['mana_cost'],kind=kind)
def variants(shape):
 card=shape['csvid']
 return [f'{mode}_{seat}' for seat in (0,1) for mode in MODES[card] if not(card==RHYSTIC and mode=='decline_pay' and seat==0)]
_pilot_expand=expand
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
 out=_pilot_expand(name,csvid,declaration,shape,chosen,rows,oracle)
 if csvid in FOLLOWERS:
  for c in out:c['_recipe']['untested_components']=list(FOLLOW_GAPS[csvid])
 return out

class ExpandedBoard(Board):
 def witnesses(self):
  if self.id in PILOT_IDS:return super().witnesses()
  p,q,m=self.owner,self.foe,self.mode;self.damage={}
  self.add('attacker','Hill Giant' if self.id==DANCER else 'Grizzly Bears',q)
  self.add('recipient','Giant Spider',q if self.id in (DESPAIR,MARTYR) or m in ('opponent_creature','take_opponent') else p)
  if self.id==NOVA and m=='opponent_creature':self.add('own_option','Giant Spider',p)
  self.add('pinger','Prodigal Pyromancer',q)
  self.add('hit','Shock',q,'hand')
  if m=='repeat':self.add('untap','Twiddle',q,'hand')
  if m=='expiry' and self.id!=DANCER:self.add('hit2','Shock',q,'hand')
  if self.id==ALCHEMIST and m!='no_hand':self.add('discard','Forest',p,'hand')
  if self.id in (DESPAIR,MARTYR) and m!='no_fodder':self.add('cost','Grizzly Bears',p)
  if self.id==RHYSTIC and m=='decline_pay':self.add('payment_land','Wastes',q)
  if self.id==DANCER:
   if m=='other_attacker':self.add('other_attacker','Grizzly Bears',q)
   if m=='noncombat':self.add('noncombat','Soul\'s Fire',q,'hand')
  self.damage.update({r:0 for r,o in self.objects.items() if 'Creature' in self.oracle[o['name']]['type_line']})
 def fee(self):
  if self.id in PILOT_IDS:return super().fee()
  if self.id==ALCHEMIST:return [1,0,0,0,0,2]
  if self.id in (DESPAIR,RHYSTIC):return [1,0,0,0,0,0]
  if self.id in (REGALIA,NOVA):return [3,0,0,0,0,0]
  if self.id==SHAMAN:return [1,0,0,0,0,1] if self.mode in ('take_own','take_opponent','prearm_take') else [0]*6
  if self.id==DANCER:return [2,0,0,0,0,1]
  return [0]*6
 def play_source(self):
  super().play_source()
  if self.id in (ALCHEMIST,SHAMAN,DANCER):self.stats('source')
 def ready(self):
  if self.id==ALCHEMIST and self.mode!='sick':self.go(self.foe);self.go(self.owner);self.observe('source','sick',0)
  else:super().ready()
 def go(self,seat,**kwargs):
  super().go(seat,**kwargs)
  # This follows a real production cleanup/turn visit, which heals marked damage.
  for r in self.damage:self.damage[r]=0
 def plan_window(self,recipient):
  if self.mode in ('preemptive','prearm_take'):return
  if self.id in PILOT_IDS:return super().plan_window(recipient)
  self.pool(self.owner,self.fee(),fund=True)
  if self.id==RHYSTIC and self.mode=='paid_opponent':self.pool(self.foe,[1,0,0,0,0,0],fund=True)
  if self.id in (REGALIA,ALCHEMIST,RHYSTIC,DESPAIR,MARTYR,SHAMAN) and self.owner==0 and self.mode!='combat':self.emit('choose_priority',player=self.owner,value=-2)
  if self.id==NOVA and self.owner==0 and self.mode in ('spell','opponent_creature','repeat','replay'):
   # A real pass declines the ordinary parent spell/ability response. Nova's
   # legacy predicate offers prematurely without an existing damage target;
   # the next ordinary callback is the actual prevention window used below.
   self.emit('choose_priority',player=self.owner,value=-2)
  self.emit('choose_priority','source')
  # The sacrifice helper actually chooses its sole real own creature first.
  if self.id in (DESPAIR,MARTYR) and self.owner==0:self.emit('choose_target','cost',player=self.owner)
  if isinstance(recipient,int):self.emit('choose_damage_player',player=self.owner,value=recipient)
  else:self.emit('choose_damage_target',recipient,player=self.owner)
  if self.id==ALCHEMIST and self.owner==0:self.emit('choose_zone_card',player=self.owner,value=self.rows['Forest']['csvid'])
  if self.id in (REGALIA,NOVA) or self.id==SHAMAN and self.mode not in ('take_own','take_opponent'):
   self.emit('choose_target','recipient',player=self.foe if self.id==NOVA else self.owner)
  if self.id==RHYSTIC and self.mode=='decline_pay':self.emit('choose_cancel_mana',player=self.foe)
 def outcome(self,recipient,amount,caster,protect):
  if self.id in PILOT_IDS:return super().outcome(recipient,amount,caster,protect)
  if not protect:self.mark_damage(recipient,amount);return
  if self.id==ALCHEMIST:
   if self.mode!='preemptive':self.move('discard','graveyard')
   self.life[self.owner]+=amount;self.observe('source','tapped',1)
  elif self.id in (DESPAIR,MARTYR):
   if self.mode!='preemptive':self.move('cost','graveyard')
  elif self.id in (REGALIA,NOVA):
   self.mark_damage('recipient',amount)
   if self.id==NOVA:self.observe('source','tapped',1)
  elif self.id==RHYSTIC:
   if self.mode=='paid_opponent':self.mark_damage(recipient,amount)
   if self.mode=='decline_pay':self.observe('payment_land','tapped',0)
  elif self.id==SHAMAN:
   if self.mode in ('take_own','take_opponent','prearm_take'):self.mark_damage('source',amount)
   else:self.mark_damage('source',amount-1);self.mark_damage('recipient',1)
 def default_recipient(self):
  if self.id in (DESPAIR,MARTYR) and self.mode in ('creature','replay'):return 'recipient'
  if self.id==SHAMAN:return 'recipient' if self.mode in ('take_own','take_opponent','prearm_take') else 'source'
  return self.foe if self.mode=='foreign_player' else self.owner
 def spell(self,ref='hit',*,protect=True,recipient=None):
  if self.id in PILOT_IDS:return super().spell(ref,protect=protect,recipient=recipient)
  return super().spell(ref,protect=protect,recipient=self.default_recipient() if recipient is None else recipient)
 def ping(self,protect):
  if self.id!=SHAMAN:return super().ping(protect)
  self.emit('can_activate','pinger',value=1);self.emit('choose_target','source',player=self.foe);self.emit('activate','pinger',value=1)
  self.choices();self.emit('assert_stack',value=1);self.observe('pinger','tapped',1)
  if protect:self.plan_window('source')
  self.settle();self.outcome('source',1,self.foe,protect);self.observe_damage();self.receipt()
 def combat(self,protect):
  if self.id in PILOT_IDS:return super().combat(protect)
  if self.active!=self.foe:self.go(self.foe)
  self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  blocked=self.id==SHAMAN
  if blocked:self.emit('block','source','attacker',value=1)
  self.emit('advance_combat');recipient='source' if blocked else self.owner
  if protect:self.plan_window(recipient)
  self.emit('combat_damage');self.settle();self.outcome(recipient,2,self.foe,protect)
  if blocked:self.mark_damage('attacker',1)
  self.emit('end_combat_step');self.settle();self.observe_damage();self.receipt()
 def shield_round(self,*,activate=True,blocked=True,other=False,noncombat=False):
  if self.active!=self.foe:self.go(self.foe)
  self.emit('begin_attackers');self.emit('attack','attacker',value=1)
  if other:self.emit('attack','other_attacker',value=1)
  self.emit('finish_attackers');self.emit('begin_blockers')
  if blocked:self.emit('block','source','attacker',value=1)
  self.emit('advance_combat')
  if activate:
   self.pool(self.owner,self.fee(),fund=True);self.emit('can_activate','source',value=1)
   self.emit('choose_target','other_attacker' if other else 'attacker',player=self.owner);self.emit('activate','source',value=1)
   self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle()
  if noncombat:
   self.pool(self.foe,cost_from_oracle(self.oracle["Soul's Fire"]),fund=True)
   self.emit('choose_target','attacker',player=self.foe);self.emit('choose_target','source',player=self.foe)
   self.emit('cast','noncombat',value=1);self.choices();self.emit('assert_stack',value=1);self.pool(self.foe);self.settle()
   self.move('noncombat','graveyard');self.mark_damage('source',3);self.observe_damage();self.receipt()
  self.emit('combat_damage');self.settle()
  if blocked:
   if self.objects['source']['zone']=='battlefield':
    if activate and not other:self.mark_damage('attacker',3)
    else:self.mark_damage('source',3)
    self.mark_damage('attacker',1)
   # A blocked attacker stays blocked if the blocker died to the prior instant.
  else:self.mark_damage(self.owner,3)
  if other:self.mark_damage(self.owner,2)
  self.emit('end_combat_step');self.settle();self.observe_damage();self.receipt()
 def run(self):
  if self.id in PILOT_IDS:return super().run()
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,fund=True)
  self.receipt()
  if self.mode=='countered':self.countered();return
  self.play_source();self.ready();m=self.mode
  if m in ('preemptive','prearm_take') and self.id!=NOVA:self.prearm();return
  if m in ('preemptive','no_fodder','sick','no_hand','no_attacker'):
   fee=self.fee();self.pool(self.owner,fee,fund=True);self.emit('can_activate','source',value=int(m=='preemptive'))
   self.receipt(mana=[fee if p==self.owner else [0]*6 for p in (0,1)]);return
  if self.id==DANCER:
   if m=='replay':self.replay_action(lambda:self.shield_round());return
   self.shield_round(blocked=m not in ('unblocked','expiry'),other=m=='other_attacker',noncombat=m=='noncombat')
   if m=='expiry':self.go(self.owner);self.go(self.foe);self.shield_round(activate=False)
   return
  if m=='combat':self.combat(True);return
  if m in ('repeat','creature_source'):
   self.ping(True)
   if m=='repeat':
    self.pending('untap',target='pinger');self.emit('choose_dialog',player=self.foe,value=1);self.settle();self.move('untap','graveyard');self.observe('pinger','tapped',0);self.ping(False)
   return
  if m=='replay':self.replay_action(lambda:self.spell());return
  self.spell()
  if m=='expiry':self.go(self.foe);self.go(self.owner);self.spell('hit2',protect=False)

Board=ExpandedBoard
