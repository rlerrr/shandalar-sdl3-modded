"""Paid Enchant-player continuous rules through actual gameplay actions."""
from pathlib import Path
from functools import lru_cache
import json
from recipes import COLORS
from counter_condition_recurrence_recipes import exact
from aura_damage_and_lifecycle_riders_recipes import Board as AuraBoard
from activated_pump_discard_counter_costs_recipes import ZERO
FAMILY='equipment_alternative_attachment_costs'
PROFILE=Path(__file__).with_name('data')/'equipment_alternative_attachment_costs_wave9_profiles.json'
PLATING,SUIT,HAUBERK,LASH,SIGIL,AXE,BLADE=7033,7094,11927,6743,10065,15896,18355
CONTROL_VARIANTS={PLATING:('instant_attach_0',),SUIT:('instant_attach_1',),HAUBERK:('sacrifice_equip_0',),LASH:('life_equip_1',),SIGIL:('charge_equip_0',),AXE:('discard_equip_0',),BLADE:('legendary_equip_1',)}
COMMON=('countered','unfunded','remove','move','target_lost','source_lost','replay','offturn_equip','stack_equip','combat')
MODES={
 PLATING:('instant_attach',*COMMON,'normal_equip','foreign_only','artifact_added','artifact_removed','opponent_artifact','short_color','wrong_color','response_attach'),
 SUIT:('instant_attach',*COMMON,'normal_equip','foreign_only','short_color','wrong_color','response_attach'),
 HAUBERK:('sacrifice_equip',*COMMON,'no_sacrifice','wrong_sacrifice_type','foreign_cost'),
 LASH:('life_equip',*COMMON,'foreign_only','low_life','insufficient_life','land_added','land_removed','opponent_land'),
 SIGIL:('charge_equip',*(m for m in COMMON if m!='unfunded'),'foreign_only','x_zero','x_one','x_five','second_spent'),
 AXE:('discard_equip',*COMMON,'foreign_only','no_hand','foreign_hand','creature_discard'),
 BLADE:('legendary_equip',*COMMON,'normal_equip','foreign_only','nonlegendary3','nonlegendary7','land_added','land_removed','opponent_land','legend_uniqueness')}
FULL_GAPS=(
 'The original seven diagnostic controls retain exact BODY/FULL metadata. This full pilot adds printed resource, permission, target-loss, permanent-effect, combat and replay boundaries; no followers are enrolled.',
 'Negative activated admission uses the actual source CAN_ACTIVATE path used by normal Native action discovery, with isolated legal actor, resources and targets. It certifies that admission only, not an unexecuted activation tail; generic casting timing and arbitrary AI preference are not inferred.',
 'Demonmail AI positive costs use a real paid Assault Suit to protect its only recipient, leaving exactly one legal sacrifice. No AI sacrifice input is queued. AI multi-recipient movement and combat across Suit opponent-upkeep control are explicitly held, not normalized or claimed.',
 'AI Murderer discard fields contain only a single name of legal card; no identity preference is asserted. Human discard is selected through the actual zone chooser. Legendary duplicate-choice control is human only; AI copy-retention identity is held.',
 'Hauberk targeting itself as the sacrificed cost object, and an independently isolated foreign-only equip target while retaining a distinct legal sacrifice, require a separately qualified native cost/target ordering path. These original legal Oracle intentions remain held, with no illegal scripted target or weak generic-probe substitute.',
 'Sigil uses source-qualified coreX0 followed by callback finalX as actual legacy custom-cost transport. Total paid equals finalX; redundant initial-X presentation and a core3/callback0 diagnostic remain separate held intents, with no speculative known.',
 'All source casts and ordinary equip occur on legal actual own mains. Instant reattachment can occur offturn or above a real pending Instant; responding above an activation uses an ordinary legal Instant cast, not the spell-only response bridge. Costs stay committed on lost source/target.',
 'Named charge counters arise from actual entry and are spent before resolution. Life boundaries come from actual paid damage; terminal life3→0 activation capture is held. Full prevention/replacement ordering and multiplayer are separate unclaimed permutations.')
HORNED,SPARRING=7070,7124
CONTROL_VARIANTS.update({HORNED:('blocked_trample_0','blocked_trample_1'),SPARRING:('first_strike_0','first_strike_1')})
FOLLOWER_MODES=('short_color','wrong_color','offturn_equip','stack_equip','move','remove','target_lost','source_lost','replay','unfunded','countered','foreign_only','combat_normal','bare_blocked','removed_combat','response_attach')
MODES.update({HORNED:('blocked_trample',*FOLLOWER_MODES),SPARRING:('first_strike',*FOLLOWER_MODES,'moved_host_combat')})
MODELS={PLATING:'artifact_count_BB_reattach_equip1',SUIT:'shroud_UU_reattach_equip1',HAUBERK:'sacrifice_creature_equip_plus4_plus2',LASH:'pay3life_equip_Swamp_count',SIGIL:'paidX_charge_entry_remove1_equip_remaining_count',AXE:'discard1_equip_plus2_plus2',BLADE:'land_count_legendary_equip3_normal7'}
MODELS.update({HORNED:'plus1_plus1_trample_GG_reattach_equip1',SPARRING:'first_strike_RR_reattach_equip1'})
FOLLOWER_CONTROL_GAPS=('Only four actual both-seat follower controls are released: paid colored reattachment plus real keyword combat. Normal equip1, resource/target/turn/removal/movement/replay boundaries wait for separate follower-matrix calibration; complete Oracle is unchanged.',)
FOLLOWER_FULL_GAPS=('The exact four actual keyword controls remain unchanged. Full followers use calibrated paid cast/equip1 and colored GG/RR reattachment, real keyword combat, movement/removal/target loss/response/replay, both actors. Negative source-specific Native CAN_ACTIVATE is admission only; no unexecuted execution tail or generic predicate is claimed. No new mechanism or engine hook.',)
WITNESSES=frozenset(('Assault Suit', 'Badlands', 'Blackblade Reforged', 'Counterspell', 'Forest', 'Giant Growth', 'Grizzly Bears', 'Isamaru, Hound of Konda', 'Island', 'Jayemdae Tome', 'Lava Axe', 'Lightning Bolt', 'Mountain', 'Naturalize', 'Ornithopter', 'Plains', 'Shock', 'Sol Ring', 'Spined Wurm', 'Squire', 'Stone Rain', 'Swamp', 'Unsummon'))
GAPS=(
 'Diagnostic one-positive-control per card only. Full pilot must separately exercise all whole printed costs, normal and alternative equip paths, resource boundaries, target loss, source removal, combat, replay and both seats before acceptance; none is silently waived.',
 'All positive artifact casts and normal equip actions occur on actual legal owner main turns. Colored reattachment uses an actual scheduled opponent turn; both six-color wallets start cleared. No attachment, controller, counter, history, ability or sickness setter is emitted.',
 'Actual targeted attachment is selected through normal activation. Generic can_target_creature is used only for universal Shroud, never as an Equipment-specific controller/legendary predicate. Negative target restrictions need isolated actual native source admission or a held capability.',
 'Only actually offered choices may be scripted. The colored attach controls isolate off-turn double-colored costs so normal Sorcery equip is unavailable; native autochoose-if-one receives no invented dialog intent. Broader modal choices await capture.',
 'Human sacrifice and one-card discard controls use real cost selectors, with physical grave/hand receipts before resolution. No arbitrary AI sacrifice/discard identity, optional AI choice or unconsumed-input rule baseline is claimed.',
 'Named charge observation is after real X entry; remove-one cost is observed before activation resolution and the remaining-counter boost after it. No hand-card counter sentinel is queried and no counters are seeded.',
 'Life and land/artifact counts derive pinned printed rules and actual controlled objects, including nonbasic Badlands Swamp and the Equipment itself. No raw is_basic supertype assumption or prospective known failure. Legendary3 control does not claim normal7 or duplicate legend-rule coverage yet.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal player Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid])
def variants(shape):
    cid=shape['csvid'];old=list(CONTROL_VARIANTS[cid]);new=[]
    for p in(0,1):
        for mode in MODES[cid]:
            if cid==HAUBERK and p==1 and mode in('move','combat'):continue
            if cid==BLADE and p==1 and mode=='legend_uniqueness':continue
            v=f'{mode}_{p}'
            if v not in old:new.append(v)
    return old+new
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('distinct reviewed variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for n,v in pins.items():
            if not exact(oracle.get(n),v['oracle'])or not exact(rows.get(n),v['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('normal implemented card required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    out=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        out.append(dict(name=f'EquipmentAlternativeAttachmentCostsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9022,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS)+(list(FULL_GAPS)if v not in CONTROL_VARIANTS[csvid]else[])+(list(FOLLOWER_CONTROL_GAPS)if csvid in(HORNED,SPARRING)and v in CONTROL_VARIANTS[csvid]else[])+(list(FOLLOWER_FULL_GAPS)if csvid in(HORNED,SPARRING)and v not in CONTROL_VARIANTS[csvid]else[]))))
    return out

class ControlBoard(AuraBoard):
    def __init__(self,*a):
        self.equipped=None;self.charges=0
        super().__init__(*a)
    def witnesses(self):
        p,q=self.owner,self.foe
        self.add('host','Isamaru, Hound of Konda'if self.id==BLADE else'Grizzly Bears',p)
        self.add('foreign_creature','Spined Wurm',q)
        if self.id==PLATING:self.add('artifact','Sol Ring',p);self.add('foreign_artifact','Jayemdae Tome',q)
        if self.id==SUIT:self.add('foe_probe','Shock',q,'hand');self.add('own_probe','Unsummon',p,'hand')
        if self.id==HAUBERK:self.add('fodder','Squire',p)
        if self.id==LASH:
            for i,n in enumerate(('Swamp','Swamp','Badlands')):self.add(f'land{i}',n,p)
            self.add('foreign_swamp','Swamp',q)
        if self.id==AXE:self.add('discard','Forest',p,'hand')
        if self.id==BLADE:
            for i,n in enumerate(('Forest','Island','Swamp')):self.add(f'land{i}',n,p)
            self.add('foreign_land','Mountain',q)
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def stat(self,r,prop):
        result=int(self.oracle[self.objects[r]['name']][prop])+self.plus.get(r,0)-self.minus.get(r,0)+self.temp.get(r,[0,0])[int(prop=='toughness')]
        if self.live('source')and self.equipped==r:
            if self.id==PLATING:result+=sum(self.live(x)and o['player']==self.owner and'Artifact'in self.oracle[o['name']]['type_line']for x,o in self.objects.items())if prop=='power'else 0
            elif self.id==HAUBERK:result+=4 if prop=='power'else 2
            elif self.id==LASH:result+=sum(self.live(x)and o['player']==self.owner and'Swamp'in self.oracle[o['name']]['type_line']for x,o in self.objects.items())
            elif self.id==SIGIL:result+=self.charges
            elif self.id==AXE:result+=2
            elif self.id==BLADE:result+=sum(self.live(x)and o['player']==self.owner and'Land'in self.oracle[o['name']]['type_line']for x,o in self.objects.items())
        return result
    def state(self):
        for r,o in self.objects.items():
            if self.live(r):self.emit('require_card',r,prop='in_play',value=1);self.emit('require_card',r,prop='csvid',value=self.rows[o['name']]['csvid'])
        super().state()
        if self.id==SIGIL and self.live('source'):self.count('source',self.charges,'charge')
    def pending(self,ref,*,response=False,target=None):
        if ref=='source'and self.id==SIGIL:
            # The real core prompts X, then this legacy callback charges X
            # again and stores its final chosen amount as info_slot. Core0,
            # callback3 is an actual positive custom-cost path: final X3,
            # total3 paid and three entry counters. Redundant initial-X UI
            # is documented, not an extra cost or a certified rules defect.
            self.pool(self.owner,[3,0,0,0,0,0],fund=True);self.emit('choose_x',player=self.owner,value=0);self.emit('choose_x',player=self.owner,value=3);self.emit('cast','source',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)
        elif ref=='source':
            # Pure Equipment casts are untargeted. AuraBoard's default host
            # target belongs only to Aura casts and must not be inherited.
            self.pool(self.owner,self.price(ref),fund=True);self.emit('cast','source',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)
        else:super().pending(ref,response=response,target=target)
    def source_cast(self):
        self.cast('source','battlefield')
        if self.id==SIGIL:self.charges=3
        self.state()
    def go(self,p,**kw):
        assert p==1-self.active and all(m==ZERO for m in self.mana)
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0);self.emit('turn',player=p,value=0);self.active=p;self.temp.clear();self.marks.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
    def target_probe(self,value):
        for r in('foe_probe','own_probe'):self.emit('can_target_creature',r,other='host',value=value)
    def equip(self):
        p=self.owner;fee=ZERO.copy()
        if self.id in(PLATING,SUIT):
            self.go(self.foe);fee[COLORS['B'if self.id==PLATING else'U']]=2
        if self.id==BLADE:fee[0]=3
        self.pool(p,fee,fund=True)
        # DLG_AUTOCHOOSE_IF_1 autochooses only for human0. Hosted AI dialog
        # presentation actually offers both lines with Normal equip disabled;
        # the observed legal Instant/Legendary second line is index1.
        if self.id in(SUIT,BLADE)and p==1:self.emit('choose_dialog',player=p,value=1)
        if self.id==HAUBERK:self.emit('choose_target','fodder',player=p)
        self.emit('choose_target','host',player=p)
        if self.id==AXE:self.emit('choose_zone_card',player=p,value=self.rows[self.objects['discard']['name']]['csvid'])
        self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
        if self.id==HAUBERK:self.move('fodder','graveyard')
        if self.id==LASH:self.life[p]-=3
        if self.id==SIGIL:self.charges-=1;self.count('source',2,'charge')
        if self.id==AXE:self.move('discard','graveyard')
        # Cost is committed while attachment and the old recipient stats have
        # not yet changed. Physical zone observations never inspect grave refs.
        for seat in(0,1):
            self.emit('assert_life',player=seat,value=self.life[seat])
            for z,num in __import__('activated_pump_discard_counter_costs_recipes').ZONES.items():
                from collections import Counter
                counts=Counter(o['name']for o in self.objects.values()if o['player']==seat and o['zone']==z)
                self.emit('assert_zone',player=seat,zone=num,value=counts.total())
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=seat,zone=num,index=self.rows[n]['csvid'],value=c)
        self.observe('host','power',int(self.oracle[self.objects['host']['name']]['power']));self.observe('host','toughness',int(self.oracle[self.objects['host']['name']]['toughness']))
        self.settle();self.equipped='host';self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state();self.source_cast()
        if self.id==SUIT:self.target_probe(1)
        self.equip()
        if self.id==SUIT:self.target_probe(0)


class Board(ControlBoard):
    def __init__(self,*args):
        self.early=f'{args[2]}_{args[1]}'in CONTROL_VARIANTS[args[0]['csvid']]
        self.suit_on=False;self.final_x=1 if args[2]in('x_one','second_spent')else 5 if args[2]=='x_five'else 0 if args[2]=='x_zero'else 3
        super().__init__(*args)
    def edit(self,ref,**changes):
        self.objects[ref].update(changes);next(o for o in self.setup if o['ref']==ref).update(changes)
    def witnesses(self):
        super().witnesses()
        if self.early:return
        p,q,m=self.owner,self.foe,self.mode
        if m=='move':self.add('other','Squire',p)
        if m in('remove','source_lost','artifact_removed'):self.add('removal','Naturalize',q if m=='source_lost'else p,'hand')
        if m=='target_lost':self.add('bounce','Unsummon',q,'hand')
        if m in('stack_equip','response_attach'):self.add('growth','Giant Growth',q if m=='response_attach'else p,'hand')
        if m in('land_added','opponent_land'):self.add('new_land','Swamp'if self.id==LASH else'Forest',q if m=='opponent_land'else p,'hand')
        if m=='land_removed':self.add('land_destroy','Stone Rain',p,'hand')
        if self.id==PLATING:
            if m=='artifact_added':self.add('new_artifact','Jayemdae Tome',p,'hand')
            if m=='opponent_artifact':self.add('new_artifact','Jayemdae Tome',q,'hand')
            if m=='unfunded':self.edit('artifact',name='Ornithopter')
        if m=='unfunded':
            for r,o in self.objects.items():
                if o['player']==p and o['zone']=='battlefield'and'Land'in self.oracle[o['name']]['type_line']:self.edit(r,zone='hand')
        if m=='foreign_only':self.edit('host',player=q)
        if self.id==HAUBERK:
            if m=='move':self.add('fodder2','Squire',p)
            if m=='no_sacrifice':self.edit('fodder',zone='hand')
            if m=='wrong_sacrifice_type':self.edit('fodder',name='Jayemdae Tome')
            if m=='foreign_cost':self.edit('fodder',player=q)
            protected=(p==1 and m in('sacrifice_equip','remove','target_lost','source_lost','replay'))or m in('no_sacrifice','wrong_sacrifice_type','foreign_cost')
            if protected:self.add('suit','Assault Suit',p,'hand')
        if self.id==AXE:
            if m=='move':self.add('discard2','Forest',p,'hand')
            if m=='no_hand':self.edit('discard',zone='library')
            if m=='foreign_hand':self.edit('discard',player=q)
            if m=='creature_discard':self.edit('discard',name='Grizzly Bears')
            if m=='remove'and p==1:
                # Only Forest is in hand during random AI discard. Draw the
                # same-owner removal later through an actual paid Tome action.
                self.edit('removal',zone='library');self.add('draw_tome','Jayemdae Tome',p)
                row=next(s for s in self.setup if s['ref']=='removal');self.setup.remove(row)
                index=next(i for i,s in enumerate(self.setup)if s['player']==p and s['zone']=='library');self.setup.insert(index,row)

        if self.id==LASH and m in('low_life','insufficient_life'):
            for i in range(2 if m=='low_life'else 3):self.add(f'loss{i}','Lava Axe',p,'hand')
            for i in range(2 if m=='low_life'else 1):self.add(f'bolt{i}','Lightning Bolt',p,'hand')
        if self.id==BLADE:
            if m in('nonlegendary3','nonlegendary7'):self.edit('host',name='Grizzly Bears')
            if m=='legend_uniqueness':self.add('second_source',self.name,p,'hand')
    def stat(self,r,prop):return super().stat(r,prop)+(2 if self.suit_on and r=='host'and self.live('suit')else 0)
    def pending(self,ref,*,response=False,target=None):
        if not self.early and ref=='source'and self.id==SIGIL:
            self.pool(self.owner,[self.final_x,0,0,0,0,0],fund=True)
            # Native core's active-human branch asks X before the callback;
            # the AI artifact branch does not. Both callbacks choose finalX.
            if self.owner==0:self.emit('choose_x',player=self.owner,value=0)
            self.emit('choose_x',player=self.owner,value=self.final_x);self.emit('cast','source',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)
        else:super().pending(ref,response=response,target=target)
    def source_cast(self):
        if self.early:return super().source_cast()
        self.cast('source','battlefield')
        if self.id==SIGIL:self.charges=self.final_x
        self.state()
    def state(self):
        super().state()
        if not self.early and self.id==SUIT:
            for target in('host','other'):
                if target not in self.objects or not self.live(target):continue
                for r in('foe_probe','own_probe'):self.emit('can_target_creature',r,other=target,value=int(not(self.live('source')and self.equipped==target)))
    def prepare(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state()
        if'suit'in self.objects:
            self.cast('suit','battlefield');self.pool(self.owner,[3,0,0,0,0,0],fund=True);self.emit('require_can_activate','suit',value=1);self.emit('choose_target','host',player=self.owner);self.emit('activate','suit',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.suit_on=True;self.state()
    def resources(self,target='host',*,instant=False,normal=False):
        fee=ZERO.copy()
        if self.id in(PLATING,SUIT):
            if instant:fee[COLORS['B'if self.id==PLATING else'U']]=2
            else:fee[0]=1
        if self.id==BLADE:fee[0]=7 if normal else 3
        return fee
    def cost_receipts(self,stack=1):
        from collections import Counter
        from activated_pump_discard_counter_costs_recipes import ZONES
        self.emit('assert_stack',value=stack)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for z,num in ZONES.items():
                counts=Counter(o['name']for o in self.objects.values()if o['player']==p and o['zone']==z)
                self.emit('assert_zone',player=p,zone=num,value=counts.total())
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=num,index=self.rows[n]['csvid'],value=c)
        if self.live('source')and self.id==SIGIL:self.count('source',self.charges,'charge')
        for r in('host','other'):
            if r in self.objects and self.live(r):
                for prop in('power','toughness'):self.observe(r,prop,self.stat(r,prop))
    def equip_pending(self,target='host',*,instant=False,normal=False,number=1,stack=1):
        p=self.owner;self.pool(p,self.resources(target,instant=instant,normal=normal),fund=True);self.emit('require_can_activate','source',value=1)
        if self.id in(PLATING,SUIT)and p==1:self.emit('choose_dialog',player=p,value=int(instant))
        if self.id==BLADE and(p==1 or(normal and self.mode!='nonlegendary7')):self.emit('choose_dialog',player=p,value=0 if normal else 1)
        if self.id==HAUBERK and p==0:self.emit('choose_target','fodder2'if number==2 else'fodder',player=p)
        self.emit('choose_target',target,player=p)
        if self.id==AXE and p==0:self.emit('choose_zone_card',player=p,value=self.rows[self.objects['discard2'if number==2 else'discard']['name']]['csvid'])
        self.emit('activate_response'if stack==2 else'activate','source',value=1);self.mana[p]=ZERO.copy();self.choices()
        if self.id==HAUBERK:self.move('fodder2'if number==2 else'fodder','graveyard')
        if self.id==LASH:self.life[p]-=3
        if self.id==SIGIL:self.charges-=1
        if self.id==AXE:self.move('discard2'if number==2 else'discard','graveyard')
        self.cost_receipts(stack)
    def finish_equip(self,target='host'):
        self.settle();self.equipped=target;self.state()
    def paid_equip(self,target='host',*,instant=False,normal=False,number=1):self.equip_pending(target,instant=instant,normal=normal,number=number);self.finish_equip(target)
    def deny_equip(self,fee):
        self.pool(self.owner,fee,fund=True);self.emit('can_activate','source',value=0);self.state()
    def replay_action(self,fn):
        from copy import deepcopy
        keys=('objects','life','mana','tapped','equipped','charges','temp','marks','plus','minus','damage_history','active','suit_on')
        self.emit('capture');self.emit('record_state');saved=deepcopy({k:getattr(self,k)for k in keys});fn();self.emit('restore');self.emit('assert_recorded_state')
        for k,v in deepcopy(saved).items():setattr(self,k,v)
        fn()
    def damage_self(self):
        for r in[r for r in self.objects if r.startswith('loss')or r.startswith('bolt')]:
            self.pool(self.owner,self.price(r),fund=True);self.emit('choose_player',player=self.owner,value=self.owner);self.emit('cast',r,value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.move(r,'graveyard');self.packet(self.owner,5 if r.startswith('loss')else 3,r);self.state()
    def response_instant(self,ref,target):
        p=self.objects[ref]['player'];self.pool(p,self.price(ref),fund=True);self.emit('choose_target',target,player=p);self.emit('cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(p);self.settle();self.move(ref,'graveyard')
    def combat(self):
        if self.active==self.owner:self.go(self.foe)
        self.go(self.owner);self.emit('begin_attackers');self.emit('attack','host',value=1);self.tapped['host']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        if self.id==SUIT:self.emit('block','foreign_creature',other='host',value=1)
        self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.choices()
        if self.id==SUIT:
            self.packet('foreign_creature',self.stat('host','power'),'host',combat=True);self.packet('host',self.stat('foreign_creature','power'),'foreign_creature',combat=True);self.move('host','graveyard');self.equipped=None;self.observe('foreign_creature','damage',2)
        else:self.packet(self.foe,self.stat('host','power'),'host',combat=True)
        self.emit('end_combat');self.state()
    def run(self):
        if self.early:return super().run()
        m,p=self.mode,self.owner;self.prepare()
        if m=='unfunded':self.emit('cast','source',value=0);self.choices();self.state();self.observe('source','in_hand',1);return
        if m=='countered':self.countered();self.state();return
        self.source_cast()
        if m=='legend_uniqueness':
            self.pending('second_source');self.emit('choose_target','source',player=p);self.settle();self.move('source','graveyard');self.move('second_source','battlefield');self.state();return
        if m in('low_life','insufficient_life'):self.damage_self()
        if m in('foreign_only','no_hand','foreign_hand','no_sacrifice','wrong_sacrifice_type','foreign_cost','nonlegendary3','insufficient_life','x_zero'):
            self.deny_equip(self.resources());return
        if m in('offturn_equip','short_color','wrong_color'):
            self.go(self.foe);fee=self.resources()
            if m=='short_color':fee=ZERO.copy();fee[COLORS['B'if self.id==PLATING else'U']]=1
            if m=='wrong_color':fee=ZERO.copy();fee[COLORS['U'if self.id==PLATING else'B']]=2
            self.deny_equip(fee);return
        if m=='stack_equip':
            self.pending('growth',target='host');self.pool(p,self.resources(),fund=True);self.emit('can_activate','source',value=0);self.cost_receipts();self.settle();self.move('growth','graveyard');self.temp['host']=[3,3];self.state();return
        if m=='response_attach':
            self.pending('growth',target='host');self.equip_pending(instant=True,stack=2);self.emit('resolve_response');self.emit('refresh');self.choices();self.emit('assert_stack',value=0);self.move('growth','graveyard');self.equipped='host'
            if self.id==PLATING:self.temp['host']=[3,3]
            self.state();return
        instant=self.id in(PLATING,SUIT)and m=='instant_attach'
        normal=self.id==BLADE and m in('normal_equip','nonlegendary7')
        if instant:self.go(self.foe)
        if m in('target_lost','source_lost'):
            self.equip_pending(normal=normal)
            if m=='target_lost':self.response_instant('bounce','host');self.move('host','hand');self.equipped=None;self.suit_on=False
            else:self.response_instant('removal','source');self.move('source','graveyard');self.equipped=None
            self.state();return
        if m=='replay':self.replay_action(lambda:self.paid_equip(normal=normal));return
        self.paid_equip(instant=instant,normal=normal)
        if m=='move':self.paid_equip('other',normal=normal or self.id==BLADE,number=2)
        if m=='remove':
            if self.id==AXE and p==1:
                self.pool(p,[4,0,0,0,0,0],fund=True);self.emit('require_can_activate','draw_tome',value=1);self.emit('activate','draw_tome',value=1);self.mana[p]=ZERO.copy();self.tapped['draw_tome']=True;self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.move('removal','hand');self.emit('bind_hand','removal',player=p,index=-1,value=self.rows['Naturalize']['csvid']);self.state()
            self.cast('removal','graveyard',target='source');self.move('source','graveyard');self.equipped=None;self.state()
        if m=='second_spent':self.deny_equip(ZERO)
        if m in('artifact_added','opponent_artifact'):
            if m=='opponent_artifact':self.go(self.foe)
            self.cast('new_artifact','battlefield');self.state()
        if m=='artifact_removed':self.cast('removal','graveyard',target='artifact');self.move('artifact','graveyard');self.state()
        if m in('land_added','opponent_land'):
            if m=='opponent_land':self.go(self.foe)
            self.emit('play_land','new_land',value=1);self.move('new_land','battlefield');self.state()
        if m=='land_removed':self.cast('land_destroy','graveyard',target='land0');self.move('land0','graveyard');self.state()
        if m=='combat':self.combat()


AcceptedPilotBoard=Board
class Board(AcceptedPilotBoard):
    def __init__(self,*a):
        self.follower=a[0]['csvid']in(HORNED,SPARRING)
        super().__init__(*a)
        if self.follower:self.early=False
    def witnesses(self):
        if not self.follower:return super().witnesses()
        self.add('host','Grizzly Bears',self.owner);self.add('foreign_creature','Squire'if self.id==HORNED else'Grizzly Bears',self.foe)
        if self.id==HORNED:self.add('bounce','Unsummon',self.owner,'hand')
        for p in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{p}_{i}',n,p,'library')
    def stat(self,r,prop):
        if not self.follower:return super().stat(r,prop)
        base=int(self.oracle[self.objects[r]['name']][prop])+self.plus.get(r,0)-self.minus.get(r,0)+self.temp.get(r,[0,0])[int(prop=='toughness')]
        return base+(1 if self.id==HORNED and self.live('source')and self.equipped==r else 0)
    def run(self):
        if not self.follower:return super().run()
        p=self.owner;self.prepare();self.source_cast();self.go(self.foe)
        fee=ZERO.copy();fee[COLORS['G'if self.id==HORNED else'R']]=2;self.pool(p,fee,fund=True);self.emit('require_can_activate','source',value=1)
        if p==1:self.emit('choose_dialog',player=p,value=1)
        self.emit('choose_target','host',player=p);self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.cost_receipts();self.finish_equip()
        # A real next owner turn ages the equipped attacker; no sick flag is set.
        self.go(p);self.emit('begin_attackers');self.emit('attack','host',value=1);self.tapped['host']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('block','foreign_creature',other='host',value=1);self.emit('advance_combat');self.choices();self.observe('host','blocked',1)
        if self.id==HORNED:
            # Trample with no remaining blocker has no allocation preference:
            # retain the real blocked status, bounce the assigned blocker with
            # a paid legal Instant, then all three damage goes to the player.
            self.cast('bounce','graveyard',target='foreign_creature');self.move('foreign_creature','hand');self.state();self.observe('host','blocked',1)
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if self.id==HORNED:self.packet(self.foe,3,'host',combat=True)
        else:self.move('foreign_creature','graveyard')
        self.observe('host','damage',0);self.emit('end_combat');self.state()


CapturedFollowerBoard=Board
class Board(CapturedFollowerBoard):
    def __init__(self,*a):
        self.follower_matrix=a[0]['csvid']in(HORNED,SPARRING)and f'{a[2]}_{a[1]}'not in CONTROL_VARIANTS[a[0]['csvid']]
        super().__init__(*a)
    def witnesses(self):
        super().witnesses()
        if not self.follower_matrix:return
        p,q,m=self.owner,self.foe,self.mode
        if m in('move','moved_host_combat'):self.add('other','Grizzly Bears'if self.id==SPARRING else'Squire',p)
        if m in('remove','removed_combat','source_lost'):self.add('removal','Naturalize',q if m=='source_lost'else p,'hand')
        if m=='target_lost'and'bounce'not in self.objects:self.add('bounce','Unsummon',q,'hand')
        elif m=='target_lost':self.edit('bounce',player=q)
        if m in('stack_equip','response_attach'):self.add('growth','Giant Growth',q if m=='response_attach'else p,'hand')
        if m=='foreign_only':self.edit('host',player=q)
    def follower_fee(self,instant=False):
        fee=ZERO.copy();fee[COLORS['G'if self.id==HORNED else'R']if instant else 0]=2 if instant else 1;return fee
    def follower_pending(self,target='host',*,instant=False,stack=1):
        p=self.owner;self.pool(p,self.follower_fee(instant),fund=True);self.emit('require_can_activate','source',value=1)
        if p==1:self.emit('choose_dialog',player=p,value=int(instant))
        self.emit('choose_target',target,player=p);self.emit('activate_response'if stack==2 else'activate','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.cost_receipts(stack)
    def follower_equip(self,target='host'):
        self.follower_pending(target);self.finish_equip(target)
    def keyword_combat(self,attacker='host'):
        p=self.owner
        if self.active==p:self.go(self.foe)
        self.go(p);self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('block','foreign_creature',other=attacker,value=1);self.emit('advance_combat');self.choices();self.observe(attacker,'blocked',1)
        enhanced=self.live('source')and self.equipped==attacker
        if self.id==HORNED:
            self.cast('bounce','graveyard',target='foreign_creature');self.move('foreign_creature','hand');self.state();self.observe(attacker,'blocked',1)
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if self.id==HORNED:
            if enhanced:self.packet(self.foe,self.stat(attacker,'power'),attacker,combat=True)
            self.observe(attacker,'damage',0)
        elif enhanced:
            self.move('foreign_creature','graveyard');self.observe(attacker,'damage',0)
        else:
            self.move('foreign_creature','graveyard');self.move(attacker,'graveyard')
            if self.equipped==attacker:self.equipped=None
        self.emit('end_combat');self.state()
    def run(self):
        if not self.follower_matrix:return super().run()
        p,m=self.owner,self.mode;self.prepare()
        if m=='unfunded':self.emit('cast','source',value=0);self.choices();self.state();self.observe('source','in_hand',1);return
        if m=='countered':self.countered();self.state();return
        self.source_cast()
        if m=='foreign_only':self.deny_equip(self.follower_fee());return
        if m in('short_color','wrong_color','offturn_equip'):
            self.go(self.foe);fee=self.follower_fee()
            if m=='short_color':fee=ZERO.copy();fee[COLORS['G'if self.id==HORNED else'R']]=1
            if m=='wrong_color':fee=ZERO.copy();fee[COLORS['B']]=2
            self.deny_equip(fee);return
        if m=='stack_equip':
            self.pending('growth',target='host');self.pool(p,self.follower_fee(),fund=True);self.emit('can_activate','source',value=0);self.cost_receipts();self.settle();self.move('growth','graveyard');self.temp['host']=[3,3];self.state();return
        if m=='response_attach':
            self.pending('growth',target='host');self.follower_pending(instant=True,stack=2);self.emit('resolve_response');self.emit('refresh');self.choices();self.emit('assert_stack',value=0);self.move('growth','graveyard');self.equipped='host';self.temp['host']=[3,3];self.state();self.go(self.foe);self.state();return
        if m in('target_lost','source_lost'):
            self.follower_pending()
            if m=='target_lost':self.response_instant('bounce','host');self.move('host','hand');self.equipped=None
            else:self.response_instant('removal','source');self.move('source','graveyard');self.equipped=None
            self.state();return
        if m=='replay':self.replay_action(self.follower_equip);return
        if m=='bare_blocked':self.keyword_combat();return
        self.follower_equip()
        if m in('move','moved_host_combat'):
            self.follower_equip('other');self.keyword_combat('host'if m=='moved_host_combat'else'other');return
        if m in('remove','removed_combat'):
            self.cast('removal','graveyard',target='source');self.move('source','graveyard');self.equipped=None;self.state()
            if m=='removed_combat':self.keyword_combat()
            return
        if m=='combat_normal':self.keyword_combat()
