"""Whole pinned conditional Auras with actual paid attachment and combat."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json,re
from recipes import step,cost_from_oracle,COLORS
from counter_condition_recurrence_recipes import exact
from defensive_creature_recipes import reviewed_payment
from activated_pump_discard_counter_costs_recipes import PaidBoard,ZERO,ZONES,ZONE_NAMES

FAMILY='aura_conditional_stats_and_keywords'
PROFILE=Path(__file__).with_name('data')/'aura_conditional_stats_and_keywords_wave9_profiles.json'
CORONET,FISTS,JESKAI,BONDS,MASK,GUISE,ASCENSION,WREATH=8912,9534,14575,11889,4383,8742,9469,12129
COMMON=('own','foreign','remove_aura','leave_host','countered','unfunded','short','wrong_color','lost_target','replay','cleanup')
MODES={
 CORONET:(*COMMON,'unqualified','support_removed','two_supports','first_strike','vigilance','lifelink','foreign_lifelink'),
 FISTS:(*COMMON,'pay_red','black','red','both','neither','first_strike','both_first_strike','wither_persists','recolor','removed_wither'),
 JESKAI:(*COMMON,'white_flag','foreign_flag','other_color','no_flag','noncreature_flag','condition_added','condition_removed','reach_blocker','flying_blocker','foreign_host_color'),
 BONDS:(*COMMON,'human_attack','human_block','nonhuman_attack','nonhuman_block','foreign_nonhuman','removed_restriction'),
 MASK:(*COMMON,'source_only','foreign_enchantment','two_enchantments','enchantment_creature','artifact_not_enchantment','other_aura','foreign_aura','enter_enchantment','remove_enchantment'),
 GUISE:(*COMMON,'source_only','extra_own_aura','extra_foreign_aura','aura_on_other','equipment_not_aura','nonAura_enchantment','remove_extra','vigilance','removed_vigilance'),
 ASCENSION:(*COMMON,'no_plains','two_plains','foreign_plains','nonbasic_plains','wrong_basic','add_plains','remove_plains','ground_block','reach_blocker','flying_blocker'),
 WREATH:(*COMMON,'no_grave','two_creatures','foreign_grave','noncreature_grave','artifact_creature','creature_dies','foreign_creature_dies','player_hit')}
MODELS={CORONET:'other_attached_Aura_and_three_keywords',FISTS:'host_black_wither_red_first_strike',JESKAI:'own_red_or_white_permanent_flying',
 BONDS:'Human_boost_else_no_combat',MASK:'other_enchantments_global',GUISE:'attached_Auras_any_and_vigilance',ASCENSION:'own_Plains_and_flying',WREATH:'own_graveyard_creatures'}
WITNESSES=frozenset(('Bonesplitter', 'Chaoslace', 'Coral Merfolk', 'Counterspell', 'Dimir Guildgate', 'Elite Vanguard', 'Forest', 'Fusion Elemental', 'Giant Spider', 'Glory Seeker', 'Goblin Piker', 'Goldmeadow Harrier', 'Grasp of Darkness', 'Grizzly Bears', 'Hill Giant', 'Holy Strength', 'Island', 'Mass of Ghouls', "Militia's Pride", 'Mountain', 'Murder', 'Naturalize', 'Nyxborn Shieldmate', 'Ornithopter', 'Phyrexian Hulk', 'Phyrexian Walker', 'Pillarfield Ox', 'Plains', 'Purelace', 'Rakdos Shred-Freak', 'Scaled Wurm', 'Scrubland', 'Seal of Cleansing', 'Seal of Fire', 'Seal of Primordium', 'Seal of Removal', 'Shock', "Soul's Fire", 'Spined Wurm', 'Squire', 'Stone Rain', 'Streetbreaker Wurm', 'Swamp', 'Thoughtlace', 'Tundra', 'Unholy Strength', 'Unsummon', 'Vassal Soul', 'Walking Corpse', 'Wall of Stone', 'Wall of Wood', 'Watchwolf', 'Weakness'))
GAPS=(
 'Every ordinary positive uses an actual paid Aura cast and real recipient. Raw local can_cast is not a global legality observer; Coronet unqualified only checks its local native target-availability predicate without forcing an illegal cast/selection.',
 'Only offered legal targets are scripted. No unoffered optional AI choice, mana-source cancellation, multiplayer or planeswalker combat is claimed.',
 'Both players seeded pools are explicitly cleared. Short/wrong-color/unfunded scenes contain no battlefield mana producer; counted-land positives are separate and preserve real entry/tap states.',
 'Combat uses one blocker and complete real declaration/damage wrappers. No priority is invented during declaration and no positive-power multi-block allocation is claimed.',
 'P/T, colors, types, quantities and keyword expectations derive from whole pinned Oracle records and actual actions, never runtime output. Static foreign Aura attachment does not claim foreign granted-ability execution.',
 'Hybrid positives offer only one fully funded printed alternative at a time; competing-option UI policy and mana-source cancellation are outside this pilot.',
 'Graveyard count reduction by a separate exile/reanimation action and temporary type-changing effects are outside this pilot; independent initial count contrasts and actual deaths/entries/removals are tested.')

@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid])
def variants(shape):return[f'{m}_{p}'for p in(0,1)for m in MODES[shape['csvid']]]
def validate_variants(shape,chosen):
    if(type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape))):raise ValueError('distinct supported variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if(d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']):raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for n,pin in pins.items():
            if not exact(oracle.get(n),pin['oracle'])or not exact(rows.get(n),pin['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card':raise ValueError('normal active card/vanilla witness required')
            if group=='sources'and rows[n]['handler']in(None,'NULL','0','card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact identity required')
    cases=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        cases.append(dict(name=f'AuraConditionalStatsAndKeywordsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9012,setup=b.setup,steps=b.steps,
            _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return cases

class Board(PaidBoard):
    def __init__(self,*a):
        self.mana=[ZERO.copy(),ZERO.copy()];self.tapped={};self.attached={};self.colors={};self.minus={};self.marks={};self.equipment=False
        super().__init__(*a)
    def emit(self,op,ref='',other='',prop='',*,player=None,value=None,zone=None,index=None,color=None):
        d={k:v for k,v in(('player',player),('value',value),('index',index),('color',color))if v is not None}
        if ref:d['ref']=ref
        if other:d['other']=other
        if prop:d['counter_kind'if op=='assert_counter'else'property']=prop
        if zone is not None:d['zone']=ZONE_NAMES.get(zone,zone)
        self.steps.append(step(op,**d))
    def add(self,ref,name,seat,zone='battlefield'):
        super().add(ref,name,seat,zone);self.tapped[ref]=False;self.colors[ref]=set(self.oracle[name]['colors'])
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        hp=q if m in('foreign','foreign_lifelink','foreign_nonhuman','foreign_host_color')else p
        host='Squire'if self.id==BONDS else'Hill Giant'
        if self.id==BONDS and m in('nonhuman_attack','nonhuman_block','foreign_nonhuman','removed_restriction'):host='Grizzly Bears'
        if self.id==FISTS:host='Hill Giant'if m in('red','first_strike')else'Rakdos Shred-Freak'if m in('both','both_first_strike')else'Grizzly Bears'if m=='neither'else'Walking Corpse'
        if self.id==JESKAI:host='Hill Giant'if m=='foreign_host_color'else'Grizzly Bears'
        self.add('host',host,hp);self.add('other','Grizzly Bears',p)
        away='Hill Giant'if m in('human_block','nonhuman_block','first_strike','both_first_strike')else'Spined Wurm'if self.id==CORONET and m=='first_strike'else'Giant Spider'if m=='reach_blocker'else'Ornithopter'if m=='flying_blocker'else'Wall of Stone'
        if m=='foreign_host_color':away='Wall of Wood'
        self.add('away',away,1-hp)
        if self.id==CORONET and m!='unqualified':self.add('support','Holy Strength',p,'hand')
        if self.id==CORONET and m=='two_supports':self.add('support2','Unholy Strength',p,'hand')
        if self.id==JESKAI and m not in('no_flag','foreign_host_color'):
            name='Squire'if m=='white_flag'else'Seal of Fire'if m=='noncreature_flag'else'Walking Corpse'if m=='other_color'else'Hill Giant'
            self.add('flag',name,q if m=='foreign_flag'else p,'hand'if m=='condition_added'else'battlefield')
        if self.id==MASK:
            if m not in('source_only','other_aura','foreign_aura'):
                name='Nyxborn Shieldmate'if m=='enchantment_creature'else'Ornithopter'if m=='artifact_not_enchantment'else'Seal of Fire'
                self.add('flag',name,q if m=='foreign_enchantment'else p,'hand'if m=='enter_enchantment'else'battlefield')
            if m=='two_enchantments':self.add('flag2','Seal of Cleansing',q)
        if self.id==GUISE and m=='nonAura_enchantment':self.add('flag','Seal of Fire',p)
        if self.id in(MASK,GUISE)and m in('other_aura','foreign_aura','extra_own_aura','extra_foreign_aura','aura_on_other','remove_extra'):
            self.add('support','Holy Strength',q if m in('foreign_aura','extra_foreign_aura')else p,'hand')
        if self.id==GUISE and m=='equipment_not_aura':self.add('equipment','Bonesplitter',p,'hand')
        if self.id==ASCENSION and m not in('unfunded','short','wrong_color','no_plains','add_plains'):
            self.add('land','Tundra'if m=='nonbasic_plains'else'Forest'if m=='wrong_basic'else'Plains',q if m=='foreign_plains'else p)
            if m=='two_plains':self.add('land2','Plains',p)
        if self.id==ASCENSION and m=='add_plains':self.add('land','Plains',p,'hand')
        if self.id==WREATH and m not in('no_grave','noncreature_grave','artifact_creature','creature_dies','foreign_creature_dies'):
            self.add('grave_creature','Grizzly Bears',q if m=='foreign_grave'else p,'graveyard')
            if m=='two_creatures':self.add('grave_creature2','Hill Giant',p,'graveyard')
        if self.id==WREATH and m=='noncreature_grave':
            self.add('grave_spell','Shock',p,'graveyard');self.add('grave_artifact','Bonesplitter',p,'graveyard')
        if self.id==WREATH and m=='artifact_creature':self.add('grave_artifact_creature','Ornithopter',p,'graveyard')
        if self.id==WREATH and m in('creature_dies','foreign_creature_dies'):
            if m=='foreign_creature_dies':self.objects['other']['player']=q;self.setup[next(i for i,s in enumerate(self.setup)if s['ref']=='other')]['player']=q
            self.add('murder','Murder',p,'hand')
        if m in('remove_aura','removed_wither','removed_vigilance','removed_restriction','support_removed','two_supports','remove_extra','remove_enchantment'):
            self.add('removal','Naturalize',p,'hand')
        if m in('leave_host','condition_removed'):self.add('bounce','Unsummon',p,'hand')
        if m=='lost_target':self.add('bounce','Unsummon',q,'hand')
        if m=='recolor':self.add('lace','Chaoslace',p,'hand')
        if m=='remove_plains':self.add('land_removal','Stone Rain',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def pool(self,p,vals=None,*,fund=False):
        if vals is None:vals=self.mana[p]
        super().pool(p,vals,fund=fund)
        if fund:self.mana[p]=list(vals)
    def price(self,ref):
        record=self.oracle[self.objects[ref]['name']]
        pairs=re.findall(r'\{([WUBRG])/([WUBRG])\}',record['mana_cost'])
        choices=['R'if ref=='source'and self.mode=='pay_red'else pair[0]for pair in pairs]
        return reviewed_payment(record,dict(payment_colors=choices)if pairs else{})[0]
    def pending(self,ref,*,response=False,target=None):
        p=self.objects[ref]['player'];fee=self.price(ref);self.pool(p,fee,fund=True)
        if ref=='source'and target is None:target='host'
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else'cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(p)
    def live(self,r):return self.objects[r]['zone']=='battlefield'
    def creature(self,r):return'Creature'in self.oracle[self.objects[r]['name']]['type_line']
    def enchantment(self,r):return'Enchantment'in self.oracle[self.objects[r]['name']]['type_line']
    def is_aura(self,r):return'Aura'in self.oracle[self.objects[r]['name']]['type_line']
    def enhanced(self,r):return self.live('source')and self.attached.get('source')==r
    def human(self,r):return'Human'in self.oracle[self.objects[r]['name']]['type_line'].split()
    def condition(self):
        return any(self.live(r)and o['player']==self.owner and bool(self.colors[r]&{'R','W'})for r,o in self.objects.items())
    def bonus(self,r):
        minus=self.minus.get(r,0);out=[-minus,-minus]
        for aura,target in self.attached.items():
            if target!=r or not self.live(aura):continue
            if aura!='source':
                pair=(1,2)if self.objects[aura]['name']=='Holy Strength'else(2,1)
            elif self.id==CORONET:pair=(3,3)
            elif self.id==FISTS:pair=(int('B'in self.colors[r])+int('R'in self.colors[r]),)*2
            elif self.id==JESKAI:pair=(2,2)
            elif self.id==BONDS:pair=(2,2)if self.human(r)else(0,0)
            elif self.id==MASK:
                n=sum(ref!='source'and self.live(ref)and self.enchantment(ref)for ref in self.objects);pair=(2*n,2*n)
            elif self.id==GUISE:
                n=sum(self.live(ref)and self.is_aura(ref)and target==r for ref,target in self.attached.items());pair=(2*n,2*n)
            elif self.id==ASCENSION:
                n=sum(self.live(ref)and o['player']==self.owner and'Plains'in self.oracle[o['name']]['type_line'].split()for ref,o in self.objects.items());pair=(n,n)
            else:
                n=sum(o['zone']=='graveyard'and o['player']==self.owner and self.creature(ref)for ref,o in self.objects.items());pair=(n,n)
            out=[a+b for a,b in zip(out,pair)]
        if self.equipment and r=='host':out[0]+=2
        return out
    def stat(self,r,prop):return int(self.oracle[self.objects[r]['name']][prop])+self.bonus(r)[0 if prop=='power'else 1]
    def keywords(self,r):
        result=set(self.oracle[self.objects[r]['name']]['keywords'])
        if not self.enhanced(r):return result
        if self.id==CORONET:result|={'First strike','Vigilance','Lifelink'}
        if self.id==FISTS:
            if'B'in self.colors[r]:result.add('Wither')
            if'R'in self.colors[r]:result.add('First strike')
        if self.id==JESKAI and self.condition():result.add('Flying')
        if self.id==GUISE:result.add('Vigilance')
        if self.id==ASCENSION:result.add('Flying')
        return result
    def state(self):
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for z,num in ZONES.items():
                counts=Counter(o['name']for o in self.objects.values()if o['zone']==z and o['player']==p)
                self.emit('assert_zone',player=p,zone=num,value=counts.total())
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=num,index=self.rows[n]['csvid'],value=c)
        for r,o in self.objects.items():
            if not self.live(r):continue
            self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
            if self.creature(r)or r=='source'or(self.id==JESKAI and r=='flag'):self.observe(r,'color',sum(1<<COLORS[c]for c in self.colors[r]))
            if self.creature(r):
                for prop in('power','toughness'):self.observe(r,prop,self.stat(r,prop))
                self.count(r,self.minus.get(r,0),'minus1')
        if self.id==BONDS and self.live('host'):
            self.emit('assert_matching_permanents',prop='subtype_Human',player=self.objects['host']['player'],index=self.rows[self.objects['host']['name']]['csvid'],value=int(self.human('host')))
    def attach_cast(self,ref='source',target='host'):
        p=self.objects[ref]['player']
        if p!=self.active:self.go(p)
        self.cast(ref,'battlefield',target=target);self.attached[ref]=target;self.state()
    def go(self,p,**kw):
        assert all(m==ZERO for m in self.mana);PaidBoard.go(self,p,**kw);self.marks.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
    def age_for(self,p):
        if self.active==p:self.go(1-p)
        self.go(p)
    def remove_from_field(self,ref,zone):
        self.move(ref,zone);self.attached.pop(ref,None)
        for aura,target in list(self.attached.items()):
            if target==ref:self.move(aura,'graveyard');del self.attached[aura]
        if self.id==CORONET and self.live('source')and self.attached.get('source')=='host':
            if not any(a!='source'and self.live(a)and t=='host'for a,t in self.attached.items()):self.move('source','graveyard');self.attached.pop('source',None)
    def remove_aura(self,target='source'):
        self.cast('removal','graveyard',target=target);self.remove_from_field(target,'graveyard');self.state()
    def replay(self,action):
        self.emit('capture');self.emit('record_state');saved=deepcopy((self.objects,self.life,self.mana,self.tapped,self.attached,self.colors,self.minus,self.marks,self.equipment,self.active))
        action();self.emit('restore');self.emit('assert_recorded_state');self.objects,self.life,self.mana,self.tapped,self.attached,self.colors,self.minus,self.marks,self.equipment,self.active=deepcopy(saved);action()
    def damage_packet(self,recipient,amount,source):
        if'Lifelink'in self.keywords(source):self.life[self.objects[source]['player']]+=amount
        if isinstance(recipient,int):self.life[recipient]-=amount
        elif'Wither'in self.keywords(source):self.minus[recipient]=self.minus.get(recipient,0)+amount
        else:self.marks[recipient]=self.marks.get(recipient,0)+amount
    def deaths(self):
        for r in list(self.objects):
            if self.live(r)and self.creature(r)and(self.stat(r,'toughness')<=0 or self.marks.get(r,0)>=self.stat(r,'toughness')):self.remove_from_field(r,'graveyard')
    def damage_receipts(self):
        for r in('host','other','away'):
            if self.live(r):self.observe(r,'damage',self.marks.get(r,0));self.count(r,self.minus.get(r,0),'minus1')
    def combat(self,*,incoming=False,block=False):
        host_seat=self.objects['host']['player'];attacker='away'if incoming else'host';defender='host'if incoming else'away';attacker_seat=self.objects[attacker]['player']
        self.age_for(attacker_seat)
        allowed=not(self.id==BONDS and self.enhanced(attacker)and not self.human(attacker))
        self.emit('begin_attackers');self.emit('attack',attacker,value=int(allowed));self.tapped[attacker]=allowed and'Vigilance'not in self.keywords(attacker)
        self.emit('finish_attackers');self.choices();self.observe(attacker,'tapped',int(self.tapped[attacker]));self.observe(attacker,'attacking',int(allowed));self.emit('begin_blockers')
        legal=block and allowed
        if self.id==BONDS and self.enhanced(defender)and not self.human(defender):legal=False
        if'Flying'in self.keywords(attacker)and not({'Flying','Reach'}&self.keywords(defender)):legal=False
        if block and allowed:self.emit('block',defender,other=attacker,value=int(legal))
        self.emit('advance_combat');self.choices();self.observe(attacker,'blocked',int(legal));self.emit('combat_damage');self.emit('resolve');self.choices()
        if allowed:
            if not legal:self.damage_packet(1-attacker_seat,self.stat(attacker,'power'),attacker)
            else:
                ap,bp=self.stat(attacker,'power'),self.stat(defender,'power');af,bf='First strike'in self.keywords(attacker),'First strike'in self.keywords(defender)
                if af:self.damage_packet(defender,ap,attacker)
                if bf:self.damage_packet(attacker,bp,defender)
                if af or bf:self.deaths()
                if self.live(attacker)and self.live(defender):
                    if not af:self.damage_packet(defender,ap,attacker)
                    if not bf:self.damage_packet(attacker,bp,defender)
        self.deaths();self.damage_receipts();self.emit('end_combat');self.state()
    def lose_pending_target(self):
        self.pending('source');self.emit('announce_spell','source');self.pending('bounce',response=True,target='host');self.emit('resolve_response');self.emit('refresh');self.choices()
        self.move('bounce','graveyard');self.remove_from_field('host','hand');self.move('source','graveyard');self.attached.pop('source',None);self.state()
    def negative_payment(self):
        fee=self.price('source');funds=fee.copy()
        if self.mode=='unfunded':funds=ZERO.copy()
        elif self.mode=='short':funds[next(i for i,n in enumerate(funds)if n)]-=1
        else:
            required=next(i for i in range(1,6)if funds[i]);funds[required]-=1
            legal={COLORS[c]for c in re.findall(r'[WUBRG]',self.oracle[self.name]['mana_cost'])}
            funds[next(i for i in range(1,6)if i not in legal)]+=1
        self.pool(self.owner,funds,fund=True);self.emit('cast','source',value=0);self.choices();self.state()
    def secondary_aura(self,ref='support',target='host'):self.attach_cast(ref,target)
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode
        if self.id==CORONET and m!='unqualified':self.secondary_aura()
        if m in('unfunded','short','wrong_color'):self.negative_payment();return
        if m=='unqualified':self.pool(self.owner,self.price('source'),fund=True);self.emit('can_cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.state();return
        if m=='lost_target':self.lose_pending_target();return
        if m=='replay':self.replay(lambda:self.attach_cast());return
        self.attach_cast()
        if m=='remove_aura':self.remove_aura();return
        if m=='leave_host':self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state();return
        if m=='cleanup':self.age_for(self.owner);self.state();return
        if self.id==CORONET:
            if m=='support_removed':self.remove_aura('support');return
            if m=='two_supports':self.secondary_aura('support2');self.remove_aura('support');return
            if m=='first_strike':self.combat(incoming=True,block=True);return
            if m in('vigilance','lifelink','foreign_lifelink'):self.combat();return
        if self.id==FISTS:
            if m=='recolor':self.cast('lace','graveyard',target='host');self.colors['host']={'R'};self.state()
            if m=='removed_wither':self.remove_aura()
            if m in('black','red','both','neither','first_strike','both_first_strike','wither_persists','recolor','removed_wither'):
                self.combat(block=True)
                if m=='wither_persists':self.age_for(self.owner);self.damage_receipts();self.state()
                return
        if self.id==JESKAI:
            if m=='condition_added':self.cast('flag','battlefield');self.state()
            if m=='condition_removed':self.cast('bounce','graveyard',target='flag');self.remove_from_field('flag','hand');self.state()
            if m in('white_flag','foreign_flag','other_color','no_flag','noncreature_flag','condition_added','condition_removed','reach_blocker','flying_blocker','foreign_host_color'):self.combat(block=True);return
        if self.id==BONDS:
            if m=='removed_restriction':self.remove_aura()
            if m in('human_attack','nonhuman_attack','foreign_nonhuman','removed_restriction'):self.combat();return
            if m in('human_block','nonhuman_block'):self.combat(incoming=True,block=True);return
        if self.id==MASK:
            if m in('other_aura','foreign_aura'):self.secondary_aura(target='other');return
            if m=='enter_enchantment':self.cast('flag','battlefield');self.state();return
            if m=='remove_enchantment':self.remove_aura('flag');return
        if self.id==GUISE:
            if m in('extra_own_aura','extra_foreign_aura','remove_extra'):self.secondary_aura()
            if m=='aura_on_other':self.secondary_aura(target='other');return
            if m=='remove_extra':self.remove_aura('support');return
            if m=='equipment_not_aura':
                self.cast('equipment','battlefield');self.pool(self.owner,[1,0,0,0,0,0],fund=True);self.emit('choose_target','host',player=self.owner);self.emit('activate','equipment',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.equipment=True;self.state();return
            if m=='removed_vigilance':self.remove_aura()
            if m in('vigilance','removed_vigilance'):self.combat();return
        if self.id==ASCENSION:
            if m=='add_plains':self.emit('play_land','land',value=1);self.choices();self.move('land','battlefield');self.state();return
            if m=='remove_plains':self.cast('land_removal','graveyard',target='land');self.remove_from_field('land','graveyard');self.state();return
            if m in('ground_block','reach_blocker','flying_blocker'):self.combat(block=True);return
        if self.id==WREATH:
            if m in('creature_dies','foreign_creature_dies'):self.cast('murder','graveyard',target='other');self.remove_from_field('other','graveyard');self.state();return
            if m=='player_hit':self.combat();return

# Exact sixteen followers. PilotBoard/its314 decoded cases remain unchanged.
PilotBoard=Board
PILOT_IDS=frozenset(MODES)
ALPHA,BLESSING,ETHEREAL,NYX,GAMBIT,QUAG,RUNES,SERRA,OVERSOUL,STEEL,TASTE,WAY,ABZAN,MARDU,SULTAI,TEMUR=6473,8177,12719,13938,12442,11164,9658,8845,9673,9686,8303,13100,14505,14584,14635,14642
RUNEMARKS={ABZAN:({'B','G'},'Vigilance'),MARDU:({'W','B'},'First strike'),SULTAI:({'G','U'},'Deathtouch'),TEMUR:({'U','R'},'Trample')}
FOLLOWER_IDS=frozenset((ALPHA,BLESSING,ETHEREAL,NYX,GAMBIT,QUAG,RUNES,SERRA,OVERSOUL,STEEL,TASTE,WAY,*RUNEMARKS))
FLAG_MODES=('first_flag','second_flag','both_flags','foreign_flag','other_color','no_flag','noncreature_flag','condition_added','condition_removed','effect')
MODES.update({
 ALPHA:(*COMMON,'own_shared','foreign_shared','shared_both_sides','multiple_types_once','noncreature_kindred','enter_shared','remove_shared'),
 BLESSING:(*COMMON,'colorless','two_colors','five_colors','colorless_to_blue','two_to_blue','player_hit'),
 ETHEREAL:(*COMMON,'source_only','foreign_enchantment','two_enchantments','enter_enchantment','remove_enchantment','first_strike','removed_first_strike'),
 NYX:(*COMMON,'enchantment','foreign_enchantment','non_enchantment','lethal','player_hit'),
 GAMBIT:(*COMMON,'off_color','artifact_blocker','shared_color','non_solo','company_added','company_removed','foreign_owner_company','foreign_host_company','colorless'),
 QUAG:(*COMMON,'no_swamps','two_swamps','foreign_swamps','nonbasic_swamp','wrong_basic','add_swamp','remove_swamp','lethal'),
 RUNES:(*COMMON,'pay_other','green','both','neither','unblocked_double','blocked_double','green_trample','both_trample','recolor','removed_double'),
 SERRA:(*COMMON,'white','nonwhite','colorless','recolor_white','recolor_nonwhite','lethal','player_hit'),
 OVERSOUL:(*COMMON,'pay_other','white','both','neither','green_destroy','white_destroy','both_destroy','green_combat','zero_toughness','removed_indestructible','green_color_lost'),
 STEEL:(*COMMON,'pay_other','blue','both','neither','white_lifelink','foreign_lifelink','blue_unblockable','both_unblockable','white_blockable','recolor','noncombat_lifelink'),
 TASTE:(*COMMON,'held_card','foreign_hand','empty_hand','cast_last_card','draw_refill','player_hit'),
 WAY:(*COMMON,'no_gate','foreign_gate','non_gate','add_gate','remove_gate','foreign_host_gate','player_hit'),
 **{c:(*COMMON,*FLAG_MODES,* (('one_damage',)if c==SULTAI else()))for c in RUNEMARKS}})
MODELS.update({ALPHA:'other_shared_type_global',BLESSING:'recipient_color_quantity',ETHEREAL:'own_enchantments_first_strike',NYX:'Enchantment_positive_else_negative',
 GAMBIT:'recipient_controller_solo_intimidate',QUAG:'own_Swamps_negative',RUNES:'red_double_strike_green_trample',SERRA:'white_positive_else_negative',
 OVERSOUL:'green_indestructible_white_flying',STEEL:'white_lifelink_blue_unblockable',TASTE:'Aura_controller_empty_hand',WAY:'Aura_controller_Gate_unblockable',
 **{c:'own_colored_permanent_'+kw.lower().replace(' ','_')for c,(_,kw)in RUNEMARKS.items()}})
FOLLOWER_GAPS=(
 'Keyword damage receipts use the existing native single-blocker/default lethal assignment path. Alternative legal combat-damage allocation strategies are not asserted to be compulsory Oracle outcomes; an AI allocation preference is never a rules baseline.',
 'Enchantment-creature conditional stats use independent pinned enchantment/nonenchantment recipients, not a new type-changing observer. Dynamic added/removed Enchantment type is outside this expansion.',
 'The indestructible zero-toughness contrast uses an actual paid unconditional Grasp of Darkness. No death-history, counter or P/T setter is used.')

class FollowerBoard(PilotBoard):
    def __init__(self,*a):
        self.temp={};self.deathtouched=set()
        super().__init__(*a)
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        hp=q if m in('foreign','foreign_lifelink','foreign_enchantment','foreign_owner_company','foreign_host_company','foreign_host_gate')else p
        host='Hill Giant'
        if self.id==ALPHA:host='Goldmeadow Harrier'if m=='noncreature_kindred'else'Squire'
        if self.id==BLESSING:host='Ornithopter'if m in('colorless','colorless_to_blue')else'Watchwolf'if m in('two_colors','two_to_blue')else'Fusion Elemental'if m=='five_colors'else'Hill Giant'
        if self.id==NYX:host='Nyxborn Shieldmate'if m in('enchantment','foreign_enchantment')else'Grizzly Bears'if m=='lethal'else'Spined Wurm'
        if self.id==GAMBIT:host='Phyrexian Hulk'if m=='colorless'else'Walking Corpse'
        if self.id==QUAG:host='Grizzly Bears'if m=='lethal'else'Spined Wurm'
        if self.id==RUNES:host='Scaled Wurm'if m in('green','green_trample')else'Streetbreaker Wurm'if m in('both','both_trample','recolor')else'Walking Corpse'if m=='neither'else'Hill Giant'
        if self.id==SERRA:host='Pillarfield Ox'if m in('white','recolor_nonwhite')else'Phyrexian Hulk'if m=='colorless'else'Goblin Piker'if m=='lethal'else'Spined Wurm'
        if self.id==OVERSOUL:host='Pillarfield Ox'if m in('white','white_destroy')else'Watchwolf'if m in('both','both_destroy')else'Hill Giant'if m=='neither'else'Grizzly Bears'if m=='zero_toughness'else'Scaled Wurm'
        if self.id==STEEL:host='Coral Merfolk'if m in('blue','blue_unblockable')else'Vassal Soul'if m in('both','both_unblockable')else'Grizzly Bears'if m=='neither'else'Pillarfield Ox'
        if self.id in RUNEMARKS:host={ABZAN:'Squire',MARDU:'Hill Giant',SULTAI:'Squire'if m=='one_damage'else'Walking Corpse',TEMUR:'Grizzly Bears'}[self.id]
        self.add('host',host,hp)
        other={ABZAN:'Squire',MARDU:'Hill Giant',SULTAI:'Walking Corpse',TEMUR:'Grizzly Bears'}.get(self.id,'Grizzly Bears')
        oz='hand'if self.id==GAMBIT and m not in('non_solo','company_removed','foreign_owner_company','foreign_host_company')else'battlefield'
        self.add('other',other,q if m=='foreign_host_company'else p,oz)
        away='Wall of Stone'
        if self.id==GAMBIT:away='Phyrexian Walker'if m=='artifact_blocker'else'Mass of Ghouls'if m=='shared_color'else'Wall of Stone'
        if self.id==RUNES and m in('green_trample','both_trample'):away='Squire'
        if self.id==ETHEREAL and m in('first_strike','removed_first_strike'):away='Hill Giant'
        if self.id==OVERSOUL and m=='green_combat':away='Scaled Wurm'
        if self.id==STEEL and m=='both_unblockable':away='Giant Spider'
        if self.id==MARDU:away='Hill Giant'
        if self.id==TEMUR:away='Squire'
        self.add('away',away,1-hp)
        if self.id==ALPHA:
            if m in('own_shared','shared_both_sides','remove_shared'):self.add('ally','Elite Vanguard',p)
            if m in('foreign_shared','shared_both_sides'):self.add('foe_ally','Glory Seeker',q)
            if m=='multiple_types_once':self.add('ally','Squire',p)
            if m=='noncreature_kindred':self.add('kindred',"Militia's Pride",p)
            if m=='enter_shared':self.add('ally','Elite Vanguard',p,'hand')
            if m=='remove_shared':self.add('bounce','Unsummon',p,'hand')
        if self.id==ETHEREAL and m!='source_only':
            self.add('flag','Seal of Fire',q if m=='foreign_enchantment'else p,'hand'if m=='enter_enchantment'else'battlefield')
            if m=='two_enchantments':self.add('flag2','Seal of Cleansing',p)
        if self.id==QUAG and m not in('unfunded','short','wrong_color','no_swamps','add_swamp'):
            self.add('land','Scrubland'if m=='nonbasic_swamp'else'Forest'if m=='wrong_basic'else'Swamp',q if m=='foreign_swamps'else p)
            if m in('two_swamps','lethal'):self.add('land2','Swamp',p)
        if self.id==QUAG and m=='add_swamp':self.add('land','Swamp',p,'hand')
        if self.id==WAY and m not in('unfunded','short','wrong_color','no_gate'):
            self.add('land','Island'if m=='non_gate'else'Dimir Guildgate',q if m=='foreign_gate'else p,'hand'if m=='add_gate'else'battlefield')
            # Real fixture entry runs the printed enters-tapped producer.
            if m!='add_gate'and m!='non_gate':self.tapped['land']=True
        if self.id in RUNEMARKS and m!='no_flag':
            first,second,off,noncreature={ABZAN:('Walking Corpse','Grizzly Bears','Goblin Piker','Seal of Primordium'),MARDU:('Squire','Walking Corpse','Coral Merfolk','Seal of Cleansing'),SULTAI:('Grizzly Bears','Coral Merfolk','Goblin Piker','Seal of Removal'),TEMUR:('Coral Merfolk','Hill Giant','Squire','Seal of Fire')}[self.id]
            name=second if m=='second_flag'else off if m=='other_color'else noncreature if m=='noncreature_flag'else first
            self.add('flag',name,q if m=='foreign_flag'else p,'hand'if m=='condition_added'else'battlefield')
            if m=='both_flags':self.add('flag2',second,p)
        if m in('remove_aura','removed_first_strike','removed_double','removed_indestructible','remove_enchantment'):self.add('removal','Naturalize',p,'hand')
        if m in('leave_host','company_removed','condition_removed'):self.add('bounce','Unsummon',p,'hand')
        if m=='lost_target':self.add('bounce','Unsummon',q,'hand')
        if self.id==BLESSING and m in('colorless_to_blue','two_to_blue'):self.add('lace','Thoughtlace',p,'hand')
        if self.id==RUNES and m=='recolor':self.add('lace','Thoughtlace',p,'hand')
        if self.id==SERRA and m in('recolor_white','recolor_nonwhite'):self.add('lace','Purelace'if m=='recolor_white'else'Chaoslace',p,'hand')
        if self.id==OVERSOUL and m=='green_color_lost':self.add('lace','Purelace',p,'hand')
        if self.id==STEEL and m=='recolor':self.add('lace','Chaoslace',p,'hand')
        if self.id==OVERSOUL and m in('green_destroy','white_destroy','both_destroy','removed_indestructible','green_color_lost'):self.add('murder','Murder',p,'hand')
        if self.id==OVERSOUL and m=='zero_toughness':self.add('grasp','Grasp of Darkness',p,'hand')
        if self.id==SULTAI and m=='one_damage':self.add('weakness','Weakness',p,'hand')
        if self.id in(QUAG,WAY)and m in('remove_swamp','remove_gate'):self.add('land_removal','Stone Rain',p,'hand')
        if self.id==STEEL and m=='noncombat_lifelink':self.add('soul',"Soul's Fire",p,'hand')
        if self.id==TASTE and m in('held_card','foreign_hand','cast_last_card'):self.add('hit','Shock',q if m=='foreign_hand'else p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def price(self,ref):
        r=self.oracle[self.objects[ref]['name']];pairs=re.findall(r'\{([WUBRG])/([WUBRG])\}',r['mana_cost'])
        choices=[pair[-1]if ref=='source'and self.mode=='pay_other'else pair[0]for pair in pairs]
        return reviewed_payment(r,dict(payment_colors=choices)if pairs else{})[0]
    def creature_types(self,r):
        if not self.creature(r):return set()
        return set(self.oracle[self.objects[r]['name']]['type_line'].split('—',1)[-1].split())
    def condition(self):
        if self.id in RUNEMARKS:
            colors=RUNEMARKS[self.id][0]
            return any(self.live(r)and o['player']==self.owner and bool(self.colors[r]&colors)for r,o in self.objects.items())
        if self.id==GAMBIT:
            hp=self.objects['host']['player'];return sum(self.live(r)and self.creature(r)and o['player']==hp for r,o in self.objects.items())==1
        if self.id==WAY:return any(self.live(r)and o['player']==self.owner and'Gate'in self.oracle[o['name']]['type_line'].split()for r,o in self.objects.items())
        return False
    def bonus(self,r):
        minus=self.minus.get(r,0);out=[x-minus for x in self.temp.get(r,[0,0])]
        for aura,target in self.attached.items():
            if target!=r or not self.live(aura):continue
            if aura!='source':pair={'Holy Strength':(1,2),'Unholy Strength':(2,1),'Weakness':(-2,-1)}[self.objects[aura]['name']]
            elif self.id==ALPHA:
                n=sum(ref!=r and self.live(ref)and self.creature(ref)and bool(self.creature_types(ref)&self.creature_types(r))for ref in self.objects);pair=(2*n,2*n)
            elif self.id==BLESSING:pair=(len(self.colors[r]),)*2
            elif self.id==ETHEREAL:
                n=sum(self.live(ref)and o['player']==self.owner and self.enchantment(ref)for ref,o in self.objects.items());pair=(n,n)
            elif self.id==NYX:pair=(2,2)if self.enchantment(r)else(-2,-2)
            elif self.id==GAMBIT:pair=(2,1)
            elif self.id==QUAG:
                n=sum(self.live(ref)and o['player']==self.owner and'Swamp'in self.oracle[o['name']]['type_line'].split()for ref,o in self.objects.items());pair=(-n,-n)
            elif self.id==RUNES:pair=(int('R'in self.colors[r])+int('G'in self.colors[r]),)*2
            elif self.id==SERRA:pair=(1,2)if'W'in self.colors[r]else(-2,-1)
            elif self.id==OVERSOUL:pair=(int('G'in self.colors[r])+int('W'in self.colors[r]),)*2
            elif self.id==STEEL:pair=(int('W'in self.colors[r])+int('U'in self.colors[r]),)*2
            elif self.id==TASTE:pair=(2+2*int(not any(o['zone']=='hand'and o['player']==self.owner for o in self.objects.values())),0)
            else:pair=(2,2)
            out=[a+b for a,b in zip(out,pair)]
        return out
    def keywords(self,r):
        result=set(self.oracle[self.objects[r]['name']]['keywords'])
        if not self.enhanced(r):return result
        if self.id==ETHEREAL:result.add('First strike')
        if self.id==GAMBIT and self.condition():result.add('Intimidate')
        if self.id==RUNES:
            if'R'in self.colors[r]:result.add('Double strike')
            if'G'in self.colors[r]:result.add('Trample')
        if self.id==OVERSOUL:
            if'G'in self.colors[r]:result.add('Indestructible')
            if'W'in self.colors[r]:result.add('Flying')
        if self.id==STEEL:
            if'W'in self.colors[r]:result.add('Lifelink')
            if'U'in self.colors[r]:result.add('Unblockable')
        if self.id==WAY and self.condition():result.add('Unblockable')
        if self.id in RUNEMARKS and self.condition():result.add(RUNEMARKS[self.id][1])
        return result
    def state(self):
        super().state()
        if self.id in RUNEMARKS and'flag'in self.objects and self.live('flag')and not self.creature('flag'):
            self.observe('flag','color',sum(1<<COLORS[c]for c in self.colors['flag']))
    def attach_cast(self,ref='source',target='host'):
        p=self.objects[ref]['player']
        if p!=self.active:self.go(p)
        self.cast(ref,'battlefield',target=target);self.attached[ref]=target;self.deaths();self.state()
    def go(self,p,**kw):super().go(p,**kw);self.temp.clear();self.deathtouched.clear()
    def replay(self,action):
        self.emit('capture');self.emit('record_state');saved=deepcopy((self.objects,self.life,self.mana,self.tapped,self.attached,self.colors,self.minus,self.marks,self.equipment,self.active,self.temp,self.deathtouched))
        action();self.emit('restore');self.emit('assert_recorded_state');self.objects,self.life,self.mana,self.tapped,self.attached,self.colors,self.minus,self.marks,self.equipment,self.active,self.temp,self.deathtouched=deepcopy(saved);action()
    def damage_packet(self,recipient,amount,source):
        super().damage_packet(recipient,amount,source)
        if not isinstance(recipient,int)and amount>0 and'Deathtouch'in self.keywords(source):self.deathtouched.add(recipient)
    def deaths(self):
        for r in list(self.objects):
            if not self.live(r)or not self.creature(r):continue
            zero=self.stat(r,'toughness')<=0;destroy=self.marks.get(r,0)>=self.stat(r,'toughness')or r in self.deathtouched
            if zero or destroy and'Indestructible'not in self.keywords(r):self.remove_from_field(r,'graveyard')
        self.deathtouched.clear()
    def combat(self,*,incoming=False,block=False):
        attacker='away'if incoming else'host';defender='host'if incoming else'away';aplayer=self.objects[attacker]['player'];self.age_for(aplayer)
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]='Vigilance'not in self.keywords(attacker)
        self.emit('finish_attackers');self.choices();self.observe(attacker,'tapped',int(self.tapped[attacker]));self.emit('begin_blockers')
        ak,dk=self.keywords(attacker),self.keywords(defender);legal=block
        if'Flying'in ak and not({'Flying','Reach'}&dk):legal=False
        if'Unblockable'in ak:legal=False
        if'Intimidate'in ak and'Artifact'not in self.oracle[self.objects[defender]['name']]['type_line']and not(self.colors[attacker]&self.colors[defender]):legal=False
        if block:self.emit('block',defender,other=attacker,value=int(legal))
        self.emit('advance_combat');self.choices();self.observe(attacker,'blocked',int(legal));self.emit('combat_damage');self.emit('resolve');self.choices()
        af=bool({'First strike','Double strike'}&ak);df=bool({'First strike','Double strike'}&dk)
        def attack_packet():
            if not self.live(attacker):return
            power=self.stat(attacker,'power')
            if not legal:self.damage_packet(1-aplayer,power,attacker)
            elif self.live(defender):
                amount=min(power,max(0,self.stat(defender,'toughness')-self.marks.get(defender,0)))if'Trample'in ak else power
                self.damage_packet(defender,amount,attacker)
                if amount<power:self.damage_packet(1-aplayer,power-amount,attacker)
            elif'Trample'in ak:self.damage_packet(1-aplayer,power,attacker)
        def defend_packet():
            if legal and self.live(attacker)and self.live(defender):self.damage_packet(attacker,self.stat(defender,'power'),defender)
        if af or df:
            if af:attack_packet()
            if df:defend_packet()
            self.deaths()
        if not af or'Double strike'in ak:attack_packet()
        if not df or'Double strike'in dk:defend_packet()
        self.deaths();self.damage_receipts();self.emit('end_combat');self.state()
    def recolor(self,color):self.cast('lace','graveyard',target='host');self.colors['host']={color};self.state()
    def murder(self,target):
        self.cast('murder','graveyard',target=target)
        if'Indestructible'not in self.keywords(target):self.remove_from_field(target,'graveyard')
        self.state()
    def draw_refill(self):
        if self.active==self.owner:self.go(self.foe)
        p=self.owner;self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0)
        self.emit('draw_step',player=p);self.choices();self.emit('assert_stack',value=0);self.emit('turn',player=p,value=0);self.active=p
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
        self.marks.clear();self.temp.clear();self.move(f'library{p}_0','hand');self.state()
    def source_damage(self,ref,amount):
        self.pool(self.owner,self.price(ref),fund=True)
        if ref=='soul':self.emit('choose_target','host',player=self.owner)
        self.emit('choose_player',player=self.owner,value=self.foe);self.emit('cast',ref,value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.move(ref,'graveyard')
        if ref=='soul':self.damage_packet(self.foe,amount,'host')
        else:self.life[self.foe]-=amount
        self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode
        if m in('unfunded','short','wrong_color'):self.negative_payment();return
        if m=='countered':self.countered();self.state();return
        if m=='lost_target':self.lose_pending_target();return
        if m=='replay':self.replay(lambda:self.attach_cast());return
        self.attach_cast()
        if m=='remove_aura':self.remove_aura();return
        if m=='leave_host':self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state();return
        if m=='cleanup':self.age_for(self.owner);self.state();return
        if self.id==ALPHA:
            if m=='enter_shared':self.cast('ally','battlefield');self.state()
            if m=='remove_shared':self.cast('bounce','graveyard',target='ally');self.remove_from_field('ally','hand');self.state()
        if self.id==BLESSING:
            if m in('colorless_to_blue','two_to_blue'):self.recolor('U')
            if m=='player_hit':self.combat()
        if self.id==ETHEREAL:
            if m=='enter_enchantment':self.cast('flag','battlefield');self.state()
            if m=='remove_enchantment':self.remove_aura('flag')
            if m=='removed_first_strike':self.remove_aura()
            if m in('first_strike','removed_first_strike'):self.combat(incoming=True,block=True)
        if self.id==NYX and m=='player_hit'and self.live('host'):self.combat()
        if self.id==GAMBIT:
            if m=='company_added':self.cast('other','battlefield');self.state()
            if m=='company_removed':self.cast('bounce','graveyard',target='other');self.remove_from_field('other','hand');self.state()
            if m not in COMMON:self.combat(block=True)
        if self.id==QUAG:
            if m=='add_swamp':self.emit('play_land','land',value=1);self.choices();self.move('land','battlefield');self.state()
            if m=='remove_swamp':self.cast('land_removal','graveyard',target='land');self.remove_from_field('land','graveyard');self.state()
        if self.id==RUNES:
            if m=='recolor':self.recolor('U')
            if m=='removed_double':self.remove_aura()
            if m in('unblocked_double','blocked_double','green_trample','both_trample','recolor','removed_double'):self.combat(block=m in('blocked_double','green_trample','both_trample'))
        if self.id==SERRA:
            if m=='recolor_white':self.recolor('W')
            if m=='recolor_nonwhite':self.recolor('R')
            if m=='player_hit':self.combat()
        if self.id==OVERSOUL:
            if m=='removed_indestructible':self.remove_aura()
            if m=='green_color_lost':self.recolor('W')
            if m in('green_destroy','white_destroy','both_destroy','removed_indestructible','green_color_lost'):self.murder('host')
            if m=='green_combat':self.combat(incoming=True,block=True)
            if m=='zero_toughness':
                self.cast('grasp','graveyard',target='host');self.temp['host']=[-4,-4];self.deaths();self.state()
        if self.id==STEEL:
            if m=='recolor':self.recolor('R')
            if m=='noncombat_lifelink':self.source_damage('soul',self.stat('host','power'))
            if m in('white_lifelink','foreign_lifelink','blue_unblockable','both_unblockable','white_blockable','recolor'):self.combat(block=m in('blue_unblockable','both_unblockable','white_blockable'))
        if self.id==TASTE:
            if m=='cast_last_card':self.source_damage('hit',2)
            if m=='draw_refill':self.draw_refill()
            if m=='player_hit':self.combat()
        if self.id==WAY:
            if m=='add_gate':self.emit('play_land','land',value=1);self.choices();self.move('land','battlefield');self.tapped['land']=True;self.state()
            if m=='remove_gate':self.cast('land_removal','graveyard',target='land');self.remove_from_field('land','graveyard');self.state()
            if m in('no_gate','foreign_gate','non_gate','add_gate','remove_gate','foreign_host_gate','player_hit'):self.combat(block=True)
        if self.id in RUNEMARKS:
            if m=='condition_added':self.cast('flag','battlefield');self.state()
            if m=='condition_removed':self.cast('bounce','graveyard',target='flag');self.remove_from_field('flag','hand');self.state()
            if m=='one_damage':self.attach_cast('weakness')
            if m in FLAG_MODES or m=='one_damage':self.combat(block=self.id!=ABZAN)

def Board(row,*args):return(PilotBoard if row['csvid']in PILOT_IDS else FollowerBoard)(row,*args)
_pilot_expand=expand
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    cases=_pilot_expand(name,csvid,declaration,shape,chosen,rows,oracle)
    if csvid in FOLLOWER_IDS:
        for case in cases:case['_recipe']['untested_components']+=list(FOLLOWER_GAPS)
    return cases
