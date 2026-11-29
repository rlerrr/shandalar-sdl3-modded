"""Actual paid hybrid Auras with independently sourced live color conditions."""
from functools import lru_cache
from pathlib import Path
from copy import deepcopy
import json
from counter_condition_recurrence_recipes import exact
from aura_damage_and_lifecycle_riders_recipes import Board as AuraBoard
from activated_pump_discard_counter_costs_recipes import ZERO
from recipes import cost_from_oracle,COLORS
FAMILY='aura_recipient_color_conditions'
PROFILE=Path(__file__).with_name('data')/'aura_recipient_color_conditions_wave9_profiles.json'
CLOUT,FAVOR,HELM,BOON=9754,9782,9561,2329
EDGE=9776
COMMON=('own','foreign','remove_aura','leave_host','countered','unfunded','short','wrong_color','lost_target','replay')
MODES={CLOUT:(*COMMON,'pay_alternate','blue_only','red_only','both_colors','neither_color','colorless','blue_spell_probe','red_spell_probe','blue_ability_probe','red_fresh_attack','blue_fresh_attack','both_fresh_attack','color_change','color_restore','remove_restores_target'),
 FAVOR:(*COMMON,'pay_alternate','green_only','blue_only','both_colors','neither_color','colorless','green_attack','blue_block','both_attack','green_block','color_change','color_restore','green_color_change','green_color_restore','removed_block'),
 HELM:(*COMMON,'pay_alternate','blue_only','black_only','both_colors','neither_color','colorless','blue_hit','black_hit','both_hit','foreign_hit','noncombat_player','foreign_noncombat','noncombat_creature','other_damage','prevented_player','two_packets','color_change','color_restore','removed_hit'),
 BOON:(*COMMON,'black_only','nonblack','both_colors','colorless','lethal_small','color_change','color_restore','combat','foreign_combat')}
MODES[EDGE]=(*COMMON,'pay_alternate','white_only','black_only','both_colors','neither_color','colorless','color_change','color_restore','combat','foreign_combat')
MODELS={CLOUT:'blue_shroud_red_haste_independent_plus1',FAVOR:'green_vigilance_blue_Flying_independent_plus1',HELM:'blue_draw_black_opponent_discard_independent_plus1',BOON:'black_plus2plus1_otherwise_minus1minus2'}
MODELS[EDGE]='white_plus1plus2_black_plus2plus1'
PAYMENTS={CLOUT:((0,0,1,0,0,0),(0,0,0,0,1,0)),FAVOR:((1,0,0,1,0,0),(1,0,1,0,0,0)),HELM:((3,0,1,0,0,0),(3,1,0,0,0,0)),BOON:((2,1,0,0,0,0),)}
PAYMENTS[EDGE]=((0,0,0,0,0,1),(0,1,0,0,0,0))
WITNESSES=frozenset(('Counterspell', 'Darkest Hour', 'Dimir Guildmage', 'Evacuation', 'Forest', "Gaea's Skyfolk", 'Grizzly Bears', 'Hill Giant', 'Island', 'Mountain', 'Naturalize', 'Orzhov Guildmage', 'Phyrexian Hulk', 'Plains', 'Prodigal Pyromancer', 'Prodigal Sorcerer', 'Razorfin Hunter', 'Scaled Wurm', 'Scathe Zombies', 'Shock', 'Squire', 'Swamp', 'Twiddle', 'Unsummon', "Urza's Armor"))
GAPS=(
 'Only actually funded single-color hybrid alternatives are exercised; mixed-color alternative payment menu permutations are outside scope. No raw CAN_CAST preflight substitutes for actual casting.',
 'Recipient color is independently printed and observed; actual paid Darkest Hour and actual Naturalize change and restore color without targeting a shrouded host. No color/keyword/history/state/counter setters.',
 'Helm grants mandatory damage triggers to the recipient controller. Foreign-controller expectations follow that printed scope, not Aura ownership; source-only player-variable leads are not preassigned known results.',
 'Actual native pending-spell target validation and an actual offered activation-target definition query prove shroud availability. They do not claim execution of an illegally forced target. Fatal query mismatch stops any dependent tail.',
 'Phyrexian Boon negative branch uses independently printed3/3 Hill Giant for nonnegative exact2/1 arithmetic and1/2 Squire for actual lethal0/0 zones. Direct numeric negative-power observation remains a held draft because the legacy getter clamps.',
 'No multiplayer, arbitrary mid-wrapper response priority, hidden callback ordering, optional AI strategy or guessed discard identity. Mandatory discards use actual engine discard policy with homogeneous Forest hands; protocol/unused-choice/budget results are never known rules failures.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal color Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid],mana_options=[list(x)for x in PAYMENTS[csvid]])
def variants(shape):return[f'{m}_{p}'for p in(0,1)for m in MODES[shape['csvid']]]
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('distinct supported variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'}or set(p['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in p['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in p.items():
        for n,v in pins.items():
            if not exact(oracle.get(n),v['oracle'])or not exact(rows.get(n),v['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('normal implemented card required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    result=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        result.append(dict(name=f'AuraRecipientColorConditionsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9017,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return result

class Board(AuraBoard):
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode;hp=q if m in('foreign','foreign_hit','foreign_noncombat','foreign_combat')else p
        host={CLOUT:'Prodigal Sorcerer',FAVOR:'Prodigal Sorcerer',HELM:'Prodigal Sorcerer',BOON:'Scathe Zombies',EDGE:'Orzhov Guildmage'}[self.id]
        if self.id==CLOUT:
            if m in('red_only','red_spell_probe','red_fresh_attack'):host='Hill Giant'
            if m in('both_colors','both_fresh_attack','color_change','color_restore'):host='Razorfin Hunter'
            if m=='neither_color':host='Grizzly Bears'
        if self.id==FAVOR:
            if m in('green_only','green_attack','green_block','green_color_change','green_color_restore'):host='Grizzly Bears'
            if m in('both_colors','both_attack'):host="Gaea's Skyfolk"
            if m=='neither_color':host='Hill Giant'
        if self.id==HELM:
            if m in('black_only','black_hit'):host='Scathe Zombies'
            if m in('both_colors','both_hit','foreign_hit','color_change','color_restore'):host='Dimir Guildmage'
            if m=='neither_color':host='Hill Giant'
        if self.id==BOON:
            if m in('nonblack','color_change','color_restore'):host='Hill Giant'
            if m=='both_colors':host='Orzhov Guildmage'
            if m=='lethal_small':host='Squire'
        if self.id==EDGE:
            if m=='white_only':host='Squire'
            if m=='black_only':host='Scathe Zombies'
            if m=='neither_color':host='Hill Giant'
        if m=='colorless':host='Phyrexian Hulk'
        fresh=self.id==CLOUT and m in('red_fresh_attack','blue_fresh_attack','both_fresh_attack','color_change','color_restore')
        self.add('host',host,hp,'hand'if fresh else'battlefield');self.add('other','Scaled Wurm',hp);self.add('away','Hill Giant',1-hp)
        if m in('remove_aura','replay','remove_restores_target','removed_block','removed_hit'):self.add('removal','Naturalize',p,'hand')
        if m in('color_change','color_restore','green_color_change','green_color_restore'):
            self.add('hour','Darkest Hour',p,'hand')
            if m.endswith('restore'):self.add('hour_removal','Naturalize',p,'hand')
        if m=='leave_host':self.add('bounce','Evacuation'if self.id==CLOUT else'Unsummon',p,'hand')
        if m=='lost_target':self.add('bounce','Unsummon',q,'hand')
        if self.id==CLOUT and m in('blue_spell_probe','red_spell_probe','remove_restores_target'):self.add('spell','Shock',p,'hand')
        if self.id==CLOUT and m=='blue_ability_probe':self.add('pinger','Prodigal Pyromancer',p)
        if self.id==HELM:
            for seat in(0,1):
                for i in range(2 if m=='two_packets'else 1):self.add(f'discard{seat}_{i}','Forest',seat,'hand')
            if m=='other_damage':self.add('pinger','Prodigal Pyromancer',hp)
            if m=='two_packets':self.add('untap','Twiddle',hp,'hand')
            if m=='prevented_player':self.add('player_armor',"Urza's Armor",1-hp,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def price(self,ref):
        if ref=='source':return list(PAYMENTS[self.id][int(self.mode=='pay_alternate')])
        r=self.oracle[self.objects[ref]['name']]
        if r['name']=='Dimir Guildmage':return[0,0,2,0,0,0]
        return cost_from_oracle(r)
    def colors(self,r):return{'B'}if'hour'in self.objects and self.live('hour')and self.creature(r)else set(self.oracle[self.objects[r]['name']]['colors'])
    def bonus(self,r):
        shift=self.plus.get(r,0)-self.minus.get(r,0);b=[x+shift for x in self.temp.get(r,[0,0])]
        if self.enhanced(r):
            c=self.colors(r)
            if self.id in(CLOUT,FAVOR,HELM):
                a,d={CLOUT:('U','R'),FAVOR:('G','U'),HELM:('U','B')}[self.id];n=int(a in c)+int(d in c);b=[x+n for x in b]
            elif self.id==BOON:b=[b[0]+(2 if'B'in c else-1),b[1]+(1 if'B'in c else-2)]
            elif self.id==EDGE:b=[b[0]+int('W'in c)+2*int('B'in c),b[1]+2*int('W'in c)+int('B'in c)]
        return b
    def haste(self,r):return'Haste'in self.oracle[self.objects[r]['name']]['keywords']or(self.enhanced(r)and self.id==CLOUT and'R'in self.colors(r))
    def vigilance(self,r):return'Vigilance'in self.oracle[self.objects[r]['name']]['keywords']or(self.enhanced(r)and self.id==FAVOR and'G'in self.colors(r))
    def flying(self,r):return'Flying'in self.oracle[self.objects[r]['name']]['keywords']or(self.enhanced(r)and self.id==FAVOR and'U'in self.colors(r))
    def shroud(self,r):return self.enhanced(r)and self.id==CLOUT and'U'in self.colors(r)
    def state(self):
        super().state()
        for r,o in self.objects.items():
            if self.live(r)and self.creature(r):self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='color',value=sum(1<<COLORS[c]for c in sorted(self.colors(r))))
    def attach_source(self):
        self.cast('source','battlefield');self.attached='host';self.deaths()
        if self.live('source'):
            self.emit('require_card','source',prop='in_play',value=1);self.emit('require_card','source',prop='csvid',value=self.id)
        self.state()
    def replay(self,action):
        self.emit('capture');self.emit('record_state')
        names=('objects','life','mana','tapped','attached','minus','plus','marks','temp','armor','plate','equipment','caltrops','player_armor','damage_history','active')
        saved=deepcopy([getattr(self,n)for n in names]);action();self.emit('restore');self.emit('assert_recorded_state')
        for n,v in zip(names,deepcopy(saved)):setattr(self,n,v)
        action()
    def switch_color(self,restore=False):
        self.cast('hour','battlefield');self.deaths();self.state()
        if restore:self.cast('hour_removal','graveyard',target='hour');self.move('hour','graveyard');self.deaths();self.state()
    def grant_reward(self,source,target,n):
        if self.id!=HELM or not self.enhanced(source)or not isinstance(target,int)or n<=0:return
        hp=self.objects[source]['player']
        if target!=1-hp:return
        colors=self.colors(source)
        if'U'in colors:
            ref=next(r for r,o in self.objects.items()if o['player']==hp and o['zone']=='library');self.move(ref,'hand')
        if'B'in colors:
            refs=[r for r,o in self.objects.items()if o['player']==target and o['zone']=='hand']
            if refs:
                assert all(self.objects[r]['name']=='Forest'for r in refs),'discard identity must be strategy-independent'
                self.move(refs[0],'graveyard')
    def packet(self,target,n,source,*,combat=False):
        actual=max(0,n-1)if isinstance(target,int)and self.player_armor==target else n
        super().packet(target,n,source,combat=combat);self.grant_reward(source,target,actual)
    def combat(self,*,block=False,fresh=False,attacker='host'):
        ap=self.objects[attacker]['player']
        if not fresh:self.age_for(ap)
        allowed=not fresh or self.haste(attacker)
        self.emit('begin_attackers');self.emit('attack',attacker,value=int(allowed))
        if allowed:self.tapped[attacker]=not self.vigilance(attacker)
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        legal=block and allowed and not self.flying(attacker)
        if block and allowed:self.emit('block','away',other=attacker,value=int(legal))
        self.emit('advance_combat');self.choices()
        if allowed:self.observe(attacker,'blocked',int(legal))
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if allowed:
            if legal:self.packet('away',max(0,self.stat(attacker,'power')),attacker,combat=True);self.packet(attacker,self.stat('away','power'),'away',combat=True)
            else:self.packet(1-ap,max(0,self.stat(attacker,'power')),attacker,combat=True)
        self.deaths();self.damage_receipts();self.emit('end_combat');self.state()
    def ping(self,ref='host',target=None):
        hp=self.objects[ref]['player'];target=1-hp if target is None else target
        if isinstance(target,int):self.emit('choose_player',player=hp,value=target)
        else:self.emit('choose_target',target,player=hp)
        self.emit('activate',ref,value=1);self.tapped[ref]=True;self.choices();self.emit('assert_stack',value=1);self.settle()
        self.packet(target,1,ref);self.deaths();self.damage_receipts();self.state()
    def spell_query(self):
        self.pending('spell',target='other');self.emit('can_target_creature','spell',other='host',value=int(not self.shroud('host')));self.emit('can_target_creature','spell',other='other',value=1)
        self.settle();self.move('spell','graveyard');self.packet('other',2,'spell');self.deaths();self.state()
    def negative(self):
        funds=self.price('source')
        if self.mode=='unfunded':funds=ZERO.copy()
        elif self.mode=='short':funds[next(i for i,n in enumerate(funds)if n)]-=1
        else:
            funds=ZERO.copy();allowed={i for pool in PAYMENTS[self.id]for i in range(1,6)if pool[i]};funds[next(i for i in range(1,6)if i not in allowed)]=sum(self.price('source'))
        self.pool(self.owner,funds,fund=True);self.emit('cast','source',value=0);self.choices();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.emit('discard_policy',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode;hp=self.objects['host']['player']
        if m in('unfunded','short','wrong_color'):self.negative();return
        if m=='countered':self.countered();self.state();return
        if m=='lost_target':self.lose_pending_target();return
        if self.objects['host']['zone']=='hand':self.cast('host','battlefield')
        self.attach_source()
        if m in('own','foreign','pay_alternate','blue_only','red_only','green_only','black_only','both_colors','neither_color','colorless','nonblack','lethal_small','white_only'):return
        if m=='remove_aura':self.remove_aura();return
        if m=='replay':self.replay(self.remove_aura);return
        if m=='leave_host':
            if self.id==CLOUT:
                self.cast('bounce','graveyard')
                for r in list(self.objects):
                    if self.live(r)and self.creature(r):self.remove_from_field(r,'hand')
            else:self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand')
            self.state();return
        if m in('color_change','color_restore','green_color_change','green_color_restore'):self.switch_color(m.endswith('restore'))
        if self.id==CLOUT:
            if m in('blue_spell_probe','red_spell_probe','remove_restores_target'):
                if m=='remove_restores_target':self.remove_aura()
                self.spell_query()
            elif m=='blue_ability_probe':
                self.age_for(self.owner);self.emit('probe_activation_target','pinger',other='host',index=-1,value=0);self.emit('probe_activation_target','pinger',other='other',index=-1,value=1);self.ping('pinger','other')
            else:self.combat(fresh=True)
        elif self.id==FAVOR:
            if m=='removed_block':self.remove_aura()
            self.combat(block=m in('blue_block','green_block','color_change','color_restore','removed_block'))
        elif self.id==HELM:
            if m=='removed_hit':self.remove_aura()
            if m in('noncombat_player','foreign_noncombat','noncombat_creature','other_damage','prevented_player','two_packets'):
                if m=='prevented_player':self.player_armor_cast()
                self.age_for(hp);self.ping('pinger'if m=='other_damage'else'host','other'if m=='noncombat_creature'else 1-hp)
                if m=='two_packets':
                    self.pending('untap',target='host');self.emit('choose_dialog',player=hp,value=1);self.settle();self.move('untap','graveyard');self.tapped['host']=False;self.state();self.ping()
            else:self.combat()
        elif self.id in(BOON,EDGE):
            if m in('combat','foreign_combat'):self.combat(block=True)
