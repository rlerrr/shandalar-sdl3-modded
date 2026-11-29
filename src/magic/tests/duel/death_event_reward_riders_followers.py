"""Independent Oracle models for the frozen death-reward follower cohort.

The calibrated eight use their original path.  These branches select actual
production choices; expected amounts and scopes come from the pinned Oracle.
"""
from copy import deepcopy
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES

MODES={
571:('marked','unmarked','planeswalker','trample','replay'),
3116:('own_death','opponent_death','wrong_type','shadow','replay'),
3258:('own_death','opponent_death','foreign_host','source_removed','replay'),
5496:('own_death','opponent_death','no_land','replay'),
5832:('own_death','artifact_death','source_removed','last_creature','replay'),
6652:('own_death','opponent_death','own_end','foreign_end','protection','replay'),
6654:('own_death','opponent_death','wrong_type','source_death','replay'),
7492:('own_death','opponent_death','wrong_type','bushido','replay'),
8146:('own_death','opponent_death','wrong_color','activation','short_cost','spirit_flying','replay'),
8295:('own_death','opponent_death','power_lki','planeswalker','haste','replay'),
8371:('marked','unmarked','flying_haste','draw_hit','replay'),
9485:('countered','uncountered','opponent_death','replay'),
10003:('own_death','opponent_death','power_lki','zero_power','replay'),
10095:('own_death','opponent_death','empty_hand','two_cards','replay'),
10364:('marked','unmarked','first_strike','replay'),
10505:('own_death','opponent_death','vampire','unattached','replay'),
11306:('own_death','opponent_death','wrong_type','expiry','trample','replay'),
11376:('own_death','unattached','source_removed','replay'),
11404:('pay_two','pay_zero','opponent_death','replay'),
11518:('own_death','opponent_death','discard','flying','replay'),
11724:('own_death','opponent_death','artifact_death','source_death','no_match','replay'),
11869:('marked','unmarked','toughness_lki','first_strike','replay'),
11978:('own_death','opponent_death','repeat','source_removed','replay'),
12008:('own_death','opponent_death','hexproof','replay'),
12032:('own_death','opponent_death','decline','flying','replay'),
12136:('human','nonhuman','unattached','vigilance','spirit_flying','replay'),
12165:('own_death','opponent_death','wrong_type','deathtouch','replay'),
12221:('own_death','opponent_death','select','empty','repeat_activation','replay'),
12394:('own_death','opponent_death','combat_hit','replay'),
13243:('source_death','opponent_cast','own_cast','foreign_turn','live_count','replay'),
13447:('own_death','opponent_death','source_death','replay'),
14145:('own_death','opponent_death','search','own_search','flying_trample','replay'),
14397:('own_death','opponent_death','entry','flying','replay'),
14437:('marked','unmarked','haste','indestructible_own','destroy_foreign','required_attack','replay'),
15689:('equipped','unattached','opponent_death','replay'),
15959:('human','nonhuman','unattached','spirit_flying','replay'),
16753:('own_death','opponent_death','wrong_type','source_death','replay'),
16800:('own_death','opponent_death','wrong_type','improvise','replay'),
16831:('own_death','opponent_death','indestructible','haste','expiry','replay'),
18194:('own_death','opponent_death','source_death','power_lki','lifelink','replay'),
19454:('greater_death','equal_death','opponent_death','greater_entry','trample','replay')}
EQUIP={10364:(2,3,3),10505:(1,0,0),11376:(1,1,0),12136:(2,1,0),15959:(3,4,2)}
OPTIONAL={7492,10003,10095,11404,11518}
MARKED={571,8371,10364,11869,14437}
SELF_COUNTER={3116,7492,10003,12008,12394,14145,14397,14437,16831,18194,19454}
TOKENS={8146:('Spirit',1,1,32,False,('flying',)),10364:('Zombie',2,2,2,False,()),
12136:('Spirit',1,1,32,False,('flying',)),15959:('Spirit',1,1,32,False,('flying',)),
11978:('Ooze',1,1,8,False,()),13243:('Elemental',1,1,40,False,()),
16800:('Servo',1,1,0,True,()),18194:('Vampire',1,1,32,False,('lifelink',))}
MODELS={c:'whole_death_reward_'+str(c) for c in MODES}
GAPS={c:['Multiplayer and control changes during an already pending trigger are untested. Native optional choices are input policy, separate from printed rules.'] for c in MODES}
GAPS[11978]+=['Slime has no direct counter alias. Real growing Ooze stats, sequential deaths and Source removal observe its amount and dependency without setting counters.']
GAPS[12221]+=['Eyeball has no direct counter alias. Actual one-death look2, remove-all costs and a second zero-depth activation observe the counter effect through library/hand movement.']
for c in TOKENS:GAPS[c]+=['Token characteristics are derived from this complete creator Oracle; native physical identity is pinned. Unavailable direct subtype aliases are not substituted with generic token-name Oracle stats.']

class Board(PaidBoard):
 def __init__(self,c,name,mode,owner,rows,oracle):
  super().__init__(c,name,mode,owner,rows,oracle)
  self.wallet=[[0]*6,[0]*6];self.tapped={};self.plus={};self.minus={};self.buffs={};self.damage={};self.tokens={};self.token_meta=self.tokens;self.bound=set();self.attached=None;self.slime=0;self.eyeballs=0;self.marked=False
  p,q,m=owner,self.foe,mode
  seat=q if m=='opponent_death' or c in MARKED else p
  victim='Sage of Lat-Nam'
  if c==3116 and m!='wrong_type':victim='Dauthi Slayer'
  if c==7492 and m!='wrong_type':victim='Devoted Retainer'
  if c==12165 and m!='wrong_type':victim='Dregscape Zombie'
  if c==16753 and m!='wrong_type':victim='Dhund Operative'
  if c==8146 and m!='wrong_color':victim='Bloodthrone Vampire'
  if c in (6654,11306,16800) and m!='wrong_type':victim='Silver Myr' if c==6654 else 'Spellbook'
  if c==10003 and m=='zero_power':victim='Dazzling Ramparts'
  if c==5832 and m=='artifact_death' or c==11724 and m=='artifact_death':victim='Spellbook'
  if c in (13243,13447,16753) and m=='source_death':victim='Sage of Lat-Nam'
  if c==19454:victim='Elvish Mystic' if m=='equal_death' else 'Wild Mongrel'
  self.add('victim',victim,seat,'hand' if c==19454 and m=='greater_entry' or c==16831 and m in ('indestructible','expiry') else 'battlefield')
  self.add('kill','Naturalize' if c==11724 and m=='source_death' else 'Murder' if 'Creature' in oracle[victim]['type_line'] else 'Naturalize',p,'hand')
  if m=='repeat' or c==19454 and m=='trample':
   self.add('victim2','Wild Mongrel' if c==19454 else 'Sage of Lat-Nam',p,'battlefield');self.add('kill2','Murder',p,'hand')
  if m in ('power_lki','toughness_lki') or c==19454 and m=='trample':self.add('growth','Giant Growth',p,'hand')
  if c in EQUIP or c in (3258,15689):
   host='Bloodthrone Vampire' if c==10505 and m=='vampire' else 'Wild Mongrel' if m=='nonhuman' else 'Sage of Lat-Nam'
   self.add('host',host,q if m=='foreign_host' else p,'battlefield')
   if c==15689:self.add('gear','Bone Saw',p,'hand')
  if m=='source_removed':self.add('remove','Naturalize',p,'hand')
  if c==6654:self.add('recipient','Spellbook',q if m=='opponent_death' else p,'battlefield');self.tapped['recipient']=1
  if c==9485:
   self.add('clasp','Contagion Clasp',p,'hand');self.add('recipient','Dazzling Ramparts',q,'battlefield')
  if c==5496 and m!='no_land':self.add('sacland','Forest',seat,'battlefield')
  if c==11724 and m!='no_match':self.add('sacrifice','Fervor' if m=='source_death' else 'Spellbook' if m=='artifact_death' else 'Sage of Lat-Nam',q,'battlefield')
  if c==5832:
   if m!='last_creature':self.add('survivor','Dazzling Ramparts',q,'battlefield')
   self.add('remove','Naturalize',p,'hand') if 'remove' not in self.objects else None
   if m=='last_creature':self.add('carrier','Shock',p,'hand')
  if c==10095:
   for i in range(0 if m=='empty_hand' else 2 if m=='two_cards' else 1):self.add(f'held{i}','Forest',q,'hand')
  if c in (8371,12032,12221,15689,16753):
   for i in range(4):self.add('deck'+str(i),'Forest',p,'library')
  if c in MARKED or m in ('flying','flying_haste','haste','shadow','bushido','deathtouch','trample','flying_trample','vigilance','combat_hit','lifelink','spirit_flying','draw_hit','required_attack'):
   self.add('blocker','Dazzling Ramparts' if c==11869 and m=='toughness_lki' else 'Furnace Whelp' if m=='flying_trample' else 'Furnace Whelp' if c==8371 and m in ('marked','replay') else 'Dazzling Ramparts' if m=='deathtouch' else 'Elvish Mystic' if m in ('trample','flying_trample') else 'Wild Mongrel',q,'battlefield')
  if m=='planeswalker':self.add('walker','Jace Beleren',p,'hand')
  if c==11518 and m=='discard':self.add('discarder','Ravenous Rats',p,'hand');self.add('held','Forest',q,'hand')
  if c==8146 and m in ('activation','short_cost'):
   for i in range(1 if m=='short_cost' else 2 if p==1 else 3):self.add(f'white{i}','Alabaster Mage',p,'battlefield')
   self.add('target','Wild Mongrel',q,'battlefield')
  if c==16831:self.add('fodder','Sage of Lat-Nam',p,'battlefield')
  if c in (16831,14437):self.add('destroy','Murder',q,'hand')
  if c==12221:self.add('untap','Twiddle',p,'hand')
  if c==13243:
   self.add('foreign_spell','Jump',q,'hand');self.add('own_spell','Jump',p,'hand')
   if m=='live_count':self.add('remove','Murder',p,'hand')
  if c==14145:
   self.add('search','Rampant Growth',p if m=='own_search' else q,'hand');self.add('found','Forest',p if m=='own_search' else q,'library')
   if m=='search':self.add('search_sac','Sage of Lat-Nam',q,'battlefield')
  if c==16800 and m=='improvise':
   for i in range(4):self.add('improvise'+str(i),'Spellbook',p,'battlefield')
   self.add('foreign_artifact','Spellbook',q,'battlefield')
  if c==19454 and m=='trample':
   self.add('victim3','Sage of Lat-Nam',p,'battlefield');self.add('growth2','Giant Growth',p,'hand');self.add('growth3','Giant Growth',p,'hand');self.add('kill3','Murder',p,'hand')
  if c==6652 and m=='protection':self.add('white_spell','Pacifism',q,'hand')
  if c==12008 and m=='hexproof':self.add('foreign_spell','Murder',q,'hand')
  self.setup=[(r,p,z,i,1 if self.tapped.get(r)==1 else 8 if z==1 else s) for r,p,z,i,s in self.setup]
  for r,o in self.objects.items():
   if o['zone']=='battlefield':self.tapped.setdefault(r,0)
 def alive(self,r):return self.objects[r]['zone']=='battlefield'
 def creature(self,r):return r in self.tokens or 'Creature' in self.oracle[self.objects[r]['name']]['type_line']
 def subtype(self,r,t):return t in self.oracle[self.objects[r]['name']]['type_line'].split('—')[-1].split() if r not in self.tokens else t in self.tokens[r].get('subtypes',[])
 def stats(self,r):
  if r in self.tokens:a,b=self.tokens[r]['power'],self.tokens[r]['toughness']
  else:o=self.oracle[self.objects[r]['name']];a,b=int(o['power']),int(o['toughness'])
  x,y=self.buffs.get(r,(0,0));a+=x+self.plus.get(r,0)-self.minus.get(r,0);b+=y+self.plus.get(r,0)-self.minus.get(r,0)
  if r==self.attached:
   x,y=EQUIP.get(self.csvid,(0,1,0))[1:];a+=x;b+=y
   if self.csvid==15689 and self.alive('source'):a+=1;b+=1
  if self.csvid in (12165,16753) and r!='source' and self.alive('source') and self.objects[r]['player']==self.owner and self.subtype(r,'Zombie' if self.csvid==12165 else 'Aetherborn'):a+=1;b+=1
  if r in self.tokens and self.csvid==11978:a=b=self.slime if self.alive('source') else 0
  if r in self.tokens and self.csvid==13243:a=b=sum(self.alive(x) and self.creature(x) and o['player']==self.owner for x,o in self.objects.items())
  return a,b
 def cost(self,r):
  return list(ZERO) if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}' else super().cost(r)
 def fund(self,p,pool):super().fund(p,pool);self.wallet[p]=list(pool)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  for r,o in self.objects.items():
   if not self.alive(r) or r in self.tokens and r not in self.bound:continue
   self.observe(r,'in_play',1)
   if r in self.tapped:self.observe(r,'tapped',self.tapped[r])
   if self.creature(r):
    a,b=self.stats(r);self.observe(r,'power',a);self.observe(r,'toughness',b)
    if r in self.plus:self.emit('assert_counter',ref=r,prop='plus1',value=self.plus[r])
    if r in self.minus:self.emit('assert_counter',ref=r,prop='minus1',value=self.minus[r])
    if r in self.damage:self.observe(r,'damage',self.damage[r])
  # Actual attachment is established by paid Equip, host stats and death effects.
 def finish(self):self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=0)
 def resolve_plain(self):self.emit('resolve');self.emit('refresh')
 def begin_cast(self,r,target=None,pool=None):
  p=self.objects[r]['player'];self.fund(p,self.cost(r) if pool is None else pool)
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=r,value=1);self.wallet[p]=[0]*6;self.emit('assert_stack',value=1);self.mana('assert_mana',p)
 def plain(self,r,target=None):
  self.begin_cast(r,target);self.resolve_plain();self.move(r,'graveyard' if not any(t in self.oracle[self.objects[r]['name']]['type_line'] for t in ('Creature','Artifact','Enchantment','Planeswalker')) else 'battlefield')
 def grow(self,r='victim',spell='growth'):
  self.plain(spell,r);self.buffs[r]=(3,3);self.state();self.finish()
 def start(self):
  p,c,m=self.owner,self.csvid,self.mode
  self.emit('turn',player=p);self.fund(0,ZERO);self.fund(1,ZERO)
  if c in (12032,16800):self.emit('present_ai_dialogs',value=1)
  if c==16800 and m=='improvise':
   self.fund(p,[0,1,0,0,0,0]);self.emit('choose_dialog',player=p,value=0)
   for i in range(4):self.emit('choose_target',ref='improvise'+str(i),player=p)
   self.emit('cast',ref='source',value=1);self.wallet[p]=[0]*6;self.emit('assert_stack',value=1);self.mana('assert_mana',p)
   for i in range(4):self.tapped['improvise'+str(i)]=1
  else:
   if c==16800 and self.objects['victim']['player']==p and 'Artifact' in self.oracle[self.objects['victim']['name']]['type_line']:self.emit('choose_dialog',player=p,value=1)
   self.begin_cast('source','host' if c==3258 else None)
  self.resolve_plain();self.move('source','battlefield');self.tapped['source']=0
  if c==14397:self.plus['source']=2
  self.state();self.finish()
  if m=='planeswalker':self.plain('walker');self.emit('assert_counter',ref='walker',prop='loyalty',value=3);self.state();self.finish()
  if c in EQUIP and m!='unattached':self.equip('source',EQUIP[c][0])
  if c==15689 and m!='unattached':self.plain('gear');self.equip('gear',1)
  if c==9485 and m!='uncountered':
   self.begin_cast('clasp');self.emit('choose_target',ref='victim',player=p);self.resolve_plain();self.move('clasp','battlefield');self.minus['victim']=1;self.state();self.finish()
 def equip(self,ref,fee):
  self.fund(self.owner,[fee,0,0,0,0,0]);self.emit('require_can_activate',ref=ref,value=1);self.emit('choose_target',ref='host',player=self.owner);self.emit('activate',ref=ref,value=1);self.wallet[self.owner]=list(ZERO);self.emit('assert_stack',value=1);self.mana('assert_mana',self.owner);self.resolve_plain();self.attached='host';self.state();self.finish()
 def optional(self):
  if self.owner==0:self.emit('choose_trigger_source',ref='source',player=self.owner)
 def qualifies(self,r):
  c=self.csvid;o=self.objects[r];own=o['player']==self.owner
  if not self.alive('source') and r!='source':return False
  if not self.creature(r):return c in (5832,11306,11724,16800) and (c in (5832,11306) or own) and (c!=11306 or 'Artifact' in self.oracle[o['name']]['type_line'])
  if c in MARKED:return r!='source' and self.marked
  if c==3116:return 'Shadow' in self.oracle[o['name']].get('keywords',[])
  if c in (3258,5496,5832,6652,10003,10095,10505,12008,12394,13447,14145,14397,18194):return r!='source' or c in (3258,5496,6652,10095,10505)
  if c==6654:return 'Artifact' in self.oracle[o['name']]['type_line']
  if c==7492:return own and self.subtype(r,'Samurai')
  if c==8146:return own and r!='source' and 'B' in self.oracle[o['name']].get('colors',[])
  if c==8295:return own and r!='source'
  if c==9485:return self.minus.get(r,0)>0
  if c==11306:return 'Artifact' in self.oracle[o['name']]['type_line']
  if c in (11376,12136,15959):return r==self.attached and (c==11376 or self.subtype(r,'Human'))
  if c in (11404,11978,12221):return own
  if c==11518:return not own
  if c==11724:return own
  if c==12032:return r!='source'
  if c==12165:return own and r!='source' and self.subtype(r,'Zombie')
  if c==13243:return r=='source'
  if c==15689:return own and r==self.attached
  if c==16753:return own and (r=='source' or self.subtype(r,'Aetherborn'))
  if c==16800:return own and 'Artifact' in self.oracle[o['name']]['type_line'] and r not in self.tokens
  if c==16831:return not own
  if c==19454:return own and r!='source' and self.stats(r)[0]>self.stats('source')[0]
  raise AssertionError(c)
 def queue_reward(self,r):
  c,p=self.csvid,self.owner;yes=self.qualifies(r);a,b=self.stats(r) if self.creature(r) else (0,0)
  if yes:
   if c in OPTIONAL:self.optional()
   if c in (571,8295,10095):
    if self.mode=='planeswalker':self.emit('choose_target',ref='walker',player=p)
    else:self.emit('choose_player',player=p,value=self.foe)
   if c in (6654,9485):self.emit('choose_target',ref='recipient',player=p)
   if c==5496 and 'sacland' in self.objects and self.objects['sacland']['player']==0:self.emit('choose_target',ref='sacland',player=0)
   if c==11724 and 'sacrifice' in self.objects and self.foe==0:self.emit('choose_target',ref='sacrifice',player=0)
   if c==10364:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
   if c==12032:
    self.emit('choose_dialog',player=p,value=int(self.mode=='decline'))
    if self.mode!='decline' and p==0:self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid'])
   if c==11404 and self.mode!='pay_zero':self.emit('choose_x',player=p,value=2)
  return yes,a,b
 def spawn(self,n=None,qty=1,power=None,toughness=None):
  c=self.csvid;name,a,b,color,artifact,traits=TOKENS[c];n=n or name
  refs=[]
  for i in range(qty):
   ref=f'token{len(self.tokens)}';refs.append(ref);self.objects[ref]=dict(name=n,player=self.owner,zone='battlefield');self.tokens[ref]=dict(power=a if power is None else power,toughness=b if toughness is None else toughness,color=color,artifact=artifact,traits=traits);self.tapped[ref]=0
  total=sum(o['zone']=='battlefield' and o['name']==n and o['player']==self.owner for o in self.objects.values())
  self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=self.rows[n]['csvid'],value=total);self.emit('assert_unused_choices',value=0)
  for ref in refs:
   index=sum(x in self.bound and self.alive(x) and self.objects[x]['name']==n for x in self.tokens)
   self.emit('bind_permanent_copy',ref=ref,player=self.owner,value=self.rows[n]['csvid'],index=index);self.bound.add(ref)
   for prop,value in (('token',1),('color',color),('artifact',int(artifact))):self.emit('assert_matching_permanents',player=self.owner,index=self.rows[n]['csvid'],prop=prop,value=value)
  return refs
 def apply_reward(self,r,plan):
  yes,a,b=plan;c=self.csvid;p=self.owner
  if not yes:return
  if c in SELF_COUNTER and self.alive('source'):self.plus['source']=self.plus.get('source',0)+(max(a,0) if c==10003 else 1)
  if c==3258:self.plus['host']=self.plus.get('host',0)+1
  if c==571:self.life[p]+=1
  if c==8371 and self.alive('source'):self.plus['source']=self.plus.get('source',0)+1
  if c==10364:self.move(r,'exile');self.spawn()
  if c in (571,8295,10095):
   amount=1 if c==571 else a if c==8295 else sum(o['player']==self.foe and o['zone']=='hand' for o in self.objects.values())
   if self.mode=='planeswalker':self.emit('assert_counter',ref='walker',prop='loyalty',value=3-amount)
   else:self.life[self.foe]-=amount
  if c==5496 and 'sacland' in self.objects:self.move('sacland','graveyard')
  if c==5832:
   for s in (0,1):self.life[s]-=1
   for x in self.objects:
    if self.alive(x) and self.creature(x):self.damage[x]=self.damage.get(x,0)+1
   if not any(self.alive(x) and self.creature(x) for x in self.objects):self.move('source','graveyard')
  if c==6652:self.life[p]+=2
  if c==6654:self.tapped['recipient']=0
  if c==9485:self.minus['recipient']=self.minus.get('recipient',0)+1
  if c==10505 and self.attached:self.plus['host']=self.plus.get('host',0)+(2 if self.subtype('host','Vampire') else 1)
  if c==11306:
   x,y=self.buffs.get('source',(0,0));self.buffs['source']=(x+2,y)
  if c==11376:self.life[p]+=3
  if c==11404 and self.mode!='pay_zero':self.life[p]+=2;self.wallet[p]=list(ZERO)
  if c==11518:self.life[p]+=3
  if c==11724 and 'sacrifice' in self.objects:self.move('sacrifice','graveyard')
  if c==11869:self.life[p]+=b
  if c==11978:self.slime+=1;self.spawn()
  if c==12032 and self.mode!='decline':
   drawn=self.library[p][0];self.move(drawn,'hand');self.move(drawn,'graveyard')
  if c==12165:self.life[self.foe]-=1
  if c==12221:self.eyeballs+=2
  if c==13447:self.tapped['source']=1
  if c in (15689,16753):self.move(self.library[p][0],'hand')
  if c==16753:self.life[p]-=1
  if c in (8146,12136,13243,15959,16800):self.spawn()
 def kill(self,r='victim',spell='kill'):
  self.begin_cast(spell,r)
  if self.csvid==11404 and self.mode!='pay_zero':self.fund(self.owner,[2,0,0,0,0,0])
  plan=self.queue_reward(r);self.resolve_plain();self.move(spell,'graveyard');self.move(r,'graveyard' if r not in self.tokens else 'ceased');self.apply_reward(r,plan)
  if r==self.attached:
   self.attached=None
   if self.csvid==3258:self.move('source','graveyard')
  if r=='source' and self.csvid==18194:self.spawn(qty=max(plan[1],0))
  if self.csvid==5832 and self.mode=='last_creature':
   self.emit('cleanup')
   # A separately declared real spell is a diagnostic carrier, not a phase flush.
   self.emit('choose_player',player=self.owner,value=self.foe);self.begin_cast('carrier');self.resolve_plain();self.move('carrier','graveyard');self.life[self.foe]-=2
  self.state();self.finish()
 def age(self):
  self.emit('advance_turn');self.emit('advance_turn');self.emit('turn',player=self.owner);self.damage={}
 def combat(self,attacker='source',blocked=False,*,fly=False,shadow=False,first=False,trample=False,dt=False,bushido=False,vigilance=False):
  p=self.owner;c=self.csvid
  if not ('Haste' in self.oracle[self.objects[attacker]['name']].get('keywords',[]) if attacker not in self.tokens else False):self.age()
  a,b=self.stats(attacker);target='blocker';ba,bt=self.stats(target) if target in self.objects else (0,0)
  self.emit('begin_required_attackers' if self.mode=='required_attack' else 'begin_attackers')
  self.emit('attack',ref=attacker,value=1);self.emit('require_card',ref=attacker,prop='attacking',value=1);self.tapped[attacker]=0 if vigilance else 1
  self.emit('finish_attackers');self.resolve_plain();self.finish();self.emit('begin_blockers')
  if target in self.objects:
   if blocked or self.mode in ('flying','flying_haste','shadow','spirit_flying'):self.emit('block',ref=target,other=attacker,value=int(blocked))
  self.emit('advance_combat')
  if bushido:a+=1;b+=1;self.buffs[attacker]=(1,1);self.observe(attacker,'power',a);self.observe(attacker,'toughness',b)
  lethal=blocked and (dt or a>=bt)
  if blocked and a>0:self.marked=True
  if lethal:plan=self.queue_reward(target)
  else:plan=None
  if not blocked and c==12032:pass
  self.emit('combat_damage');self.resolve_plain();self.emit('end_combat')
  if blocked:
   if lethal:self.move(target,'graveyard');self.apply_reward(target,plan)
   else:self.damage[target]=a
   received=0 if first and lethal else ba
   if received>=b and not (c==14437 or c==16831 and self.mode=='indestructible'):self.move(attacker,'graveyard' if attacker not in self.tokens else 'ceased')
   elif self.alive(attacker):self.damage[attacker]=received
   if trample:self.life[self.foe]-=max(a-bt,0)
  else:
   self.life[self.foe]-=a
   if c in (8371,):self.move(self.library[p][0],'hand')
   if c==12394:self.plus['source']=self.plus.get('source',0)+1
  if c==18194 or attacker in self.tokens and 'lifelink' in self.tokens[attacker]['traits']:self.life[p]+=a if not blocked or not first or lethal else 0
  self.state();self.finish()
 def rider(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==8146 and m in ('activation','short_cost'):
   self.emit('require_can_activate',ref='source',value=int(m=='activation'))
   if m=='activation':
    if p==0:
     for i in range(3):self.emit('choose_target',ref='white'+str(i),player=p)
    self.emit('choose_target',ref='target',player=p);self.emit('activate',ref='source',value=1)
    for i in range(2 if p==1 else 3):self.move('white'+str(i),'graveyard')
    if p==1:self.move('source','graveyard')
    self.emit('assert_stack',value=1);self.state();self.resolve_plain();self.move('target','exile');self.state();self.finish()
   return True
  if c==6652 and m in ('own_end','foreign_end'):
   self.emit('turn',player=p if m=='own_end' else q);self.emit('cleanup');self.resolve_plain();self.life[p]-=4 if m=='own_end' else 0;self.state();self.finish();return True
  if c in (6652,12008) and m in ('protection','hexproof'):
   self.emit('can_target_creature',ref='white_spell' if c==6652 else 'foreign_spell',other='source',value=0);self.state();self.finish();return True
  if c==11518 and m=='discard':
   self.begin_cast('discarder');self.optional()
   if q==0:self.emit('choose_zone_card',player=q,value=self.rows['Forest']['csvid'])
   self.resolve_plain();self.move('discarder','battlefield');self.move('held','graveyard');self.life[p]+=3;self.state();self.finish();return True
  if c==12221 and m in ('empty','select','repeat_activation'):
   if m!='empty':self.kill()
   def use():
    self.fund(p,[3,0,0,0,0,0]);self.emit('require_can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1);self.wallet[p]=list(ZERO);self.tapped['source']=1;self.emit('assert_stack',value=1);self.state()
    if self.eyeballs:
     self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid']);self.resolve_plain();r=self.library[p][0];self.move(r,'hand');self.library[p].append(self.library[p].pop(0));self.eyeballs=0
    else:self.resolve_plain()
    self.state();self.finish()
   use()
   if m=='repeat_activation':self.begin_cast('untap','source');self.emit('choose_dialog',player=p,value=1);self.resolve_plain();self.move('untap','graveyard');self.tapped['source']=0;use()
   return True
  if c==13243 and m in ('opponent_cast','own_cast','foreign_turn','live_count'):
   foreign=m!='own_cast';self.emit('turn',player=q if m=='foreign_turn' else p);self.begin_cast('foreign_spell' if foreign else 'own_spell','source');self.emit('announce_spell',ref='foreign_spell' if foreign else 'own_spell');self.resolve_plain();self.move('foreign_spell' if foreign else 'own_spell','graveyard')
   if foreign and m!='foreign_turn':self.spawn()
   self.state();self.finish()
   if m=='live_count':self.begin_cast('remove','victim');self.resolve_plain();self.move('remove','graveyard');self.move('victim','graveyard');self.state();self.finish()
   return True
  if c==14145 and m in ('search','own_search'):
   self.begin_cast('search');searcher=q if m=='search' else p
   self.emit('choose_zone_card',player=searcher,value=self.rows['Forest']['csvid'])
   if m=='search' and q==0:self.emit('choose_target',ref='search_sac',player=0)
   self.resolve_plain();self.move('search','graveyard');self.move('found','battlefield');self.tapped['found']=1;self.emit('bind_permanent_copy',ref='found',player=searcher,value=self.rows['Forest']['csvid'],index=0)
   if m=='search':self.move('search_sac','graveyard');self.life[q]-=10;self.plus['source']=self.plus.get('source',0)+1
   self.state();self.finish();return True
  if c==16831 and m in ('indestructible','expiry'):
   self.emit('require_can_activate',ref='source',value=1)
   if p==0:self.emit('choose_target',ref='fodder',player=p)
   self.emit('activate',ref='source',value=1);self.move('fodder','graveyard');self.emit('assert_stack',value=1);self.state();self.resolve_plain();self.state();self.finish()
   if m=='expiry':self.emit('advance_turn')
   self.begin_cast('destroy','source');self.resolve_plain();self.move('destroy','graveyard')
   if m=='expiry':self.move('source','graveyard')
   self.state();self.finish();return True
  if c==14437 and m in ('indestructible_own','destroy_foreign'):
   if m=='destroy_foreign':self.emit('advance_turn');self.emit('turn',player=q)
   self.begin_cast('destroy','source');self.resolve_plain();self.move('destroy','graveyard')
   if m=='destroy_foreign':self.move('source','graveyard')
   self.state();self.finish();return True
  if c==19454 and m=='greater_entry':
   self.begin_cast('victim');self.resolve_plain();self.move('victim','battlefield');self.plus['source']=1;self.tapped['victim']=0;self.state();self.finish();return True
  if c==14397 and m=='entry':return True
  return False
 def main(self):
  c,m=self.csvid,self.mode
  if self.rider():return
  if m in ('power_lki','toughness_lki') and c!=11869:self.grow('source' if c==18194 else 'victim')
  if m=='source_removed':
   if c==11978:self.kill()
   self.begin_cast('remove','source');self.resolve_plain();self.move('remove','graveyard');self.move('source','graveyard');self.attached=None
   if c==11978:
    for ref in self.tokens:self.move(ref,'ceased')
    self.state();self.finish();return
   self.state();self.finish()
   if c==5832:return
  if c in MARKED and m not in ('unmarked','haste','flying_haste','draw_hit','required_attack'):
   self.combat('host' if c==10364 else 'source',True,first=c in (10364,11869),trample=c==571)
   if c==11869 and m=='toughness_lki':self.grow('blocker');self.kill('blocker')
   return
  if m in ('flying','flying_haste','haste','shadow','bushido','deathtouch','trample','flying_trample','vigilance','combat_hit','lifelink','spirit_flying','draw_hit','required_attack'):
   if m=='spirit_flying':self.kill('host' if c in (12136,15959) else 'victim');self.combat('token0',False);return
   if c==19454 and m=='trample':
    self.grow('victim');self.kill();self.grow('victim2','growth2');self.kill('victim2','kill2');self.grow('victim3','growth3');self.kill('victim3','kill3');self.combat(blocked=True,trample=True);return
   self.combat('host' if c in EQUIP else 'source',m in ('bushido','deathtouch','trample','flying_trample'),fly='Flying' in self.oracle[self.name].get('keywords',[]),shadow=m=='shadow',first=c==11869,trample=m in ('trample','flying_trample'),dt=m=='deathtouch',bushido=m=='bushido',vigilance=m=='vigilance');return
  if c==19454 and m=='greater_death':pass
  r='source' if m=='source_death' or c==18194 and m=='power_lki' else 'host' if c in (11376,12136,15689,15959) and m not in ('unattached','opponent_death') else 'victim'
  self.kill(r)
  if m=='repeat':self.kill('victim2','kill2')
  if c==11306 and m=='expiry':self.emit('advance_turn');self.buffs={};self.state();self.finish()
 def run(self):
  self.start();cut=len(self.steps);self.main()
  if self.mode=='replay':
   tail=deepcopy(self.steps[cut:]);self.steps[cut:]=[('capture','','','',0,0,0,0,0)]+tail+[('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]
