"""Whole-Oracle combat value riders through real paid casts and declarations."""
from collections import Counter
from functools import lru_cache
import copy,json,re
from pathlib import Path
from activated_pump_tap_costs_recipes import Board as PaidBoard
from activated_damage_tap_costs_recipes import operation
from recipes import cost_from_oracle

FAMILY,PREFIX,SEED='attack_block_value_riders','AttackBlockValueRidersRecipe',907
PROFILE=Path(__file__).with_name('data')/'attack_block_value_riders_wave9_profiles.json'
CHARGE,MIASMA,MOTH,LENS,RAFIQ,SPIDER,MASTER,WARCALLER=5368,8072,9552,11285,10037,8368,13637,13470
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5)
ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
BEAR,CANCRIX,SMALL,ORNI,WEB,MINOTAUR='Grizzly Bears','Armored Cancrix','Eager Cadet','Ornithopter','Giant Spider','Hurloon Minotaur'
FLYER,ZERO_FLYER,BOUNCE,DISENCHANT,GROWTH,FOG='Suntail Hawk','Lantern Kami','Unsummon','Disenchant','Giant Growth','Fog'
DECK=('Forest','Island','Mountain','Plains','Swamp')
WITNESSES={BEAR,CANCRIX,SMALL,ORNI,WEB,MINOTAUR,FLYER,ZERO_FLYER,BOUNCE,DISENCHANT,GROWTH,FOG,*DECK}
MODES={CHARGE:('solo','team','foe_attack','resting','source_removed','cleanup','replay','short_mana'),
 MIASMA:('one','two','own_attack','no_attack','source_removed','combat_prevented','replay','short_mana'),
 MOTH:('block','decline','other_block','unblocked_attack','ground_block','flying_block','replay','short_mana'),
 LENS:('one','two','decline','no_block','unequipped','reequip','replay','short_mana'),
 RAFIQ:('solo_source','solo_ally','two','blocked','source_removed','cleanup','replay','short_mana'),
 SPIDER:('flyer','ground','other_block','no_block','source_removed','two_combats','replay','short_mana'),
 MASTER:('exchange','own_power_changed','other_block','no_block','source_removed','end_combat','replay','short_mana'),
 WARCALLER:('fresh_source','fresh_ally','non_minotaur','foreign_minotaur','mixed','source_removed','replay','short_mana')}
DEFAULT={CHARGE:'team',MIASMA:'two',MOTH:'block',LENS:'one',RAFIQ:'solo_ally',SPIDER:'flyer',MASTER:'exchange',WARCALLER:'fresh_source'}
GRAMMAR={CHARGE:'Whenever a creature you control attacks, it gets +2/+2 until end of turn.',
 MIASMA:"Whenever a creature attacks you, its controller loses 1 life.",
 MOTH:'Flying\nWhenever this creature blocks, you may gain 4 life.',
 LENS:'Whenever equipped creature becomes blocked by a creature, you may draw two cards.\nEquip {1}',
 RAFIQ:'Exalted\nWhenever a creature you control attacks alone, it gains double strike until end of turn.',
 SPIDER:'Reach\nWhenever this creature blocks a creature with flying, put a +1/+1 counter on this creature at end of combat.',
 MASTER:"Whenever this creature blocks, exchange its power and the power of target creature it's blocking until end of combat.",
 WARCALLER:'Minotaur creatures you control have haste.\nWhenever a Minotaur you control attacks, it gets +2/+0 until end of turn.'}
GAPS={c:['Two-player normal combat. No synthetic event callbacks, state/history/counter setters, or unsupported planeswalker-defender routing.'] for c in MODES}
GAPS[LENS]+=['Exact offered draw-all or decline is used; intermediate draw-count choice is not independently covered in this pilot.']
GAPS[RAFIQ]+=['No multiplayer partner or duplicate Legendary Rafiq permanent is manufactured.']
GAPS[SPIDER]+=['End-of-combat counter is observed through the supported plus1 observer and permanent P/T, not a source info_slot.']

def label(cid,mode,p):return f'{PREFIX}_{cid}_{mode}_{p}'
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def normalized(text):return re.sub(r'\s+',' ',re.sub(r'\([^()]*\)','',text)).strip()
def classify(record,cid):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or cid not in MODES or pin['registry']['csvid']!=cid or not exact(pin['oracle'],record) or record.get('layout')!='normal' or record.get('card_faces'):raise ValueError('whole pinned normal combat-value primary required')
    if normalized(record['oracle_text'])!=normalized(GRAMMAR[cid]):raise ValueError('complete combat-value grammar required')
    return dict(csvid=cid,mana_cost=record['mana_cost'],keywords=record.get('keywords',[]),mechanism={CHARGE:'own_attack_pump',MIASMA:'defending_life_loss',MOTH:'optional_block_life',LENS:'equipped_blocker_draw',RAFIQ:'exalted_double_strike',SPIDER:'reach_delayed_counter',MASTER:'power_exchange_end_combat',WARCALLER:'tribal_haste_attack_pump'}[cid])
def variants(shape):return [f'{mode}_{p}' for mode in MODES[shape['csvid']] for p in (0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));shape=classify(r,pin['registry']['csvid']) if pin else None
    if not shape or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or d.get('oracle_text')!=r['oracle_text'] or d.get('params')!=shape:raise ValueError('whole combat-value declaration required')
    v=d.get('variants')
    if type(v) is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(shape)):raise ValueError('distinct supported combat-value variants required')
    return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!= {'sources','witnesses'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES):raise ValueError('exact source/witness scope required')
    for group in ('sources','witnesses'):
        for name,pin in p[group].items():
            if not exact(pin['oracle'],oracle.get(name)) or not exact(pin['registry'],rows.get(name)):raise ValueError('changed whole combat-value record: '+name)
            if group=='sources':classify(oracle[name],rows[name]['csvid'])

class Board(PaidBoard):
    def build(self):
        p,q,c=self.owner,self.foe,self.id;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.counters={};self.fresh=set();self.growth_power={};self.deck=[];self.double=set();self.attackers=[];self.blockmap={};self.spider_pending=False
        if c in (CHARGE,RAFIQ):
            self.add('ally',BEAR,p);self.add('partner',SMALL,p);self.add('enemy',CANCRIX,q)
        elif c==MIASMA:
            self.add('enemy',BEAR,q);self.add('enemy1',SMALL,q);self.add('ally',BEAR,p)
            if m=='combat_prevented':self.add('fog',FOG,p,HAND)
        elif c==MOTH:
            self.add('enemy',ORNI if m in ('block','decline') else FLYER if m=='flying_block' else BEAR,q)
            self.add('guard',CANCRIX,p);self.add('ground',CANCRIX,q)
        elif c==LENS:
            self.add('host',ORNI,p);self.add('other',BEAR,p);self.add('enemy',WEB,q);self.add('enemy1',WEB,q)
            for i in range(16):
                ref=f'deck{i}';self.add(ref,DECK[i%len(DECK)],p,LIBRARY);self.deck.append(ref)
        elif c in (SPIDER,MASTER):
            self.add('enemy',BEAR if c==SPIDER and m=='ground' else FLYER if c==SPIDER else CANCRIX,q)
            self.add('guard',WEB,p)
            if c==SPIDER and m=='two_combats':self.add('enemy1',ZERO_FLYER,q)
            if c==MASTER and m in ('own_power_changed','end_combat'):self.add('growth',GROWTH,q,HAND)
        else:
            self.add('minotaur',MINOTAUR,q if m=='foreign_minotaur' else p,HAND if m in ('fresh_ally','foreign_minotaur','source_removed') else FIELD)
            self.add('ally',BEAR,p,HAND if m=='non_minotaur' else FIELD)
        if m=='source_removed':self.add('removal',DISENCHANT if c in (CHARGE,MIASMA,LENS) else BOUNCE,q,HAND)
        self.base={ref:(e.get('power'),e.get('toughness')) for ref,e in self.entities.items()}
    def source_cost(self):return cost_from_oracle(self.oracle[self.name])
    def cast(self,ref,target=None,*,resolve=True,fund=True,pool=None):
        name,p,z=self.cards[ref];assert z==HAND
        due=cost_from_oracle(self.oracle[name]);self.fund(p,due if pool is None else pool)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast',ref,value=1);self.pools[p]=[a-b for a,b in zip(self.pools[p],due)];self.observe_mana()
        if not resolve:return
        self.resolve();permanent=any(t in self.oracle[name]['type_line'] for t in ('Creature','Artifact','Enchantment','Planeswalker'));self.move(ref,FIELD if permanent else GRAVE)
        if 'Creature' in self.oracle[name]['type_line']:self.entities[ref]['sick']=1;self.fresh.add(ref)
    def advance(self):
        super().advance();self.fresh={r for r in self.fresh if self.cards[r][1]!=self.active}
    def state(self):
        if self.id==WARCALLER:
            for ref,e in self.entities.items():
                if 'sick' not in e:continue
                grant=self.cards['source'][2]==FIELD and self.cards[ref][1]==self.owner and 'Minotaur' in self.oracle[self.cards[ref][0]]['type_line']
                e['sick']=int(ref in self.fresh and not grant)
        super().state()
        for ref,n in self.counters.items():
            if self.cards[ref][2]==FIELD:self.emit('assert_counter',ref,prop='plus1',value=n)
        if self.id==LENS:
            for i,ref in enumerate(self.deck):self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=i,value=self.rows[self.cards[ref][0]]['csvid'])
    def visit(self,seat):
        assert seat!=self.active;self.advance();self.emit('untap_step',player=seat)
        for ref,(n,p,z) in self.cards.items():
            if p==seat and z==FIELD:self.entities[ref]['tapped']=0
        self.emit('turn',player=seat,value=0)
    def mature(self):self.visit(self.foe);self.visit(self.owner)
    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.mode=='short_mana':
            pool=list(self.source_cost());i=next(i for i,n in enumerate(pool) if n);pool[i]-=1;self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();return False
        self.cast('source');self.state();return True
    def remove_source(self):
        self.cast('removal','source');self.move('source',GRAVE if self.cards['removal'][0]==DISENCHANT else HAND);self.state()
    def pump(self,ref,power,toughness):self.entities[ref]['power']+=power;self.entities[ref]['toughness']+=toughness
    def attack(self,refs,rejected=()):
        self.attackers=list(refs);self.emit('begin_attackers')
        for ref in rejected:self.emit('attack',ref,value=0)
        for ref in refs:self.emit('attack',ref,value=1);self.entities[ref]['tapped']=1
        self.emit('finish_attackers');self.resolve()
        for ref in refs:self.at(ref,'attacking',1)
        if self.cards['source'][2]==FIELD:
            if self.id==CHARGE and self.active==self.owner:
                for ref in refs:self.pump(ref,2,2)
            if self.id==MIASMA and self.active==self.foe:self.life[self.foe]-=len(refs)
            if self.id==RAFIQ and self.active==self.owner and len(refs)==1:self.pump(refs[0],1,1);self.double.add(refs[0])
            if self.id==WARCALLER and self.active==self.owner:
                for ref in refs:
                    if 'Minotaur' in self.oracle[self.cards[ref][0]]['type_line']:self.pump(ref,2,0)
        self.state()
    def draw(self,number):
        for _ in range(number):ref=self.deck.pop(0);self.move(ref,HAND)
    def block(self,assignments=(),*,decline=False):
        self.blockmap={}
        self.emit('begin_blockers')
        for blocker,attacker,legal in assignments:
            self.emit('block',blocker,other=attacker,value=legal)
            if legal:self.blockmap.setdefault(attacker,[]).append(blocker)
        source_blocks=any('source' in bs for bs in self.blockmap.values())
        lens_count=sum(len(bs) for a,bs in self.blockmap.items() if a==getattr(self,'attached',None)) if self.id==LENS else 0
        if self.id==MOTH and source_blocks:self.emit('choose_dialog',player=self.owner,value=int(decline))
        if self.id==LENS:
            for _ in range(lens_count):self.emit('choose_dialog',player=self.owner,value=2 if decline else 0)
        if self.id==MASTER and source_blocks:self.emit('choose_target','enemy',player=self.owner)
        self.emit('advance_combat');self.resolve()
        if self.id==MOTH and source_blocks and not decline:self.life[self.owner]+=4
        if self.id==LENS and not decline:self.draw(2*lens_count)
        if self.id==SPIDER and source_blocks:
            self.spider_pending='Flying' in self.oracle[self.cards['enemy'][0]].get('keywords',[])
            self.counters.setdefault('source',0)
        if self.id==MASTER and source_blocks:
            a,b=self.entities['source'],self.entities['enemy'];self.exchange=(a['power'],b['power']);a['power'],b['power']=b['power']+self.growth_power.get('source',0),a['power']+self.growth_power.get('enemy',0)
        for attacker in self.attackers:self.at(attacker,'blocked',int(attacker in self.blockmap))
        self.state()
    def hit(self,ref,number):
        if self.cards[ref][2]!=FIELD:return
        e=self.entities[ref];e['damage']=e.get('damage',0)+max(0,number)
        if e['damage']>=e['toughness']:self.move(ref,GRAVE)
    def finish(self,*,prevented=False):
        self.emit('combat_damage')
        if not prevented:
            for a in self.attackers:
                if self.cards[a][2]!=FIELD:continue
                defenders=[b for b in self.blockmap.get(a,[]) if self.cards[b][2]==FIELD]
                if a not in self.blockmap:self.life[1-self.active]-=max(0,self.entities[a]['power'])*(2 if a in self.double else 1);continue
                if not defenders:continue
                if len(defenders)>1:
                    assert self.entities[a]['power']==0,'no fabricated nonzero multiple-blocker assignment'
                    self.hit(a,sum(max(0,self.entities[b]['power']) for b in defenders));continue
                b=defenders[0];ap,bp=max(0,self.entities[a]['power']),max(0,self.entities[b]['power'])
                if a in self.double:self.hit(b,ap)
                if self.cards[b][2]==FIELD:self.hit(a,bp)
                self.hit(b,ap)
        self.emit('refresh');self.emit('assert_unused_choices');self.emit('assert_stack');self.emit('end_combat');self.emit('refresh')
        if self.spider_pending:
            if self.cards['source'][2]==FIELD:self.counters['source']+=1;self.pump('source',1,1)
            self.spider_pending=False
        if hasattr(self,'exchange'):
            ap,bp=self.exchange
            if self.cards['source'][2]==FIELD:self.entities['source']['power']=ap
            if self.cards['enemy'][2]==FIELD:self.entities['enemy']['power']=bp
            del self.exchange
        self.state()
    def cleanup(self):
        self.emit('cleanup');self.emit('refresh');self.double.clear();self.growth_power.clear()
        for ref,e in self.entities.items():
            if 'power' in e:e['power'],e['toughness']=(v+self.counters.get(ref,0) for v in self.base[ref]);e['damage']=0
        self.state()
    def equip(self,target):
        self.fund(self.owner,(1,0,0,0,0,0));self.emit('require_can_activate','source',value=1);self.emit('choose_target',target,player=self.owner);self.emit('activate','source',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.attached=target;self.state()
    def scenario(self):
        c,m,p=self.id,self.scene,self.owner
        if c in (CHARGE,RAFIQ):
            if m=='source_removed':self.remove_source()
            if m=='foe_attack':refs=['enemy']
            elif c==RAFIQ:refs=['source'] if m=='solo_source' else ['source','ally'] if m=='two' else ['ally']
            else:refs=['ally','partner'] if m in ('team','resting') else ['ally']
            self.attack(refs);self.block([('enemy','ally',1)] if m=='blocked' else []);self.finish();self.cleanup()
        elif c==MIASMA:
            if m=='source_removed':self.remove_source()
            refs=['ally'] if m=='own_attack' else [] if m=='no_attack' else ['enemy','enemy1'] if m=='two' else ['enemy']
            self.attack(refs);self.block()
            if m=='combat_prevented':self.cast('fog')
            self.finish(prevented=m=='combat_prevented');self.cleanup()
        elif c==MOTH:
            if m=='unblocked_attack':
                self.attack(['source']);self.block([('ground','source',0)]);self.finish()
            else:
                self.attack(['enemy']);self.block([('guard' if m=='other_block' else 'source','enemy',1)],decline=m=='decline');self.finish()
            self.cleanup()
        elif c==LENS:
            refs=['host','other'] if m=='reequip' else ['host'];self.attack(refs)
            blocks=[] if m=='no_block' else [('enemy','other',1),('enemy1','host',1)] if m=='reequip' else [('enemy','host',1),('enemy1','host',1)] if m=='two' else [('enemy','host',1)]
            self.block(blocks,decline=m=='decline');self.finish();self.cleanup()
        elif c in (SPIDER,MASTER):
            if c==MASTER and m in ('own_power_changed','end_combat'):
                target='source' if m=='own_power_changed' else 'enemy';self.cast('growth',target);self.pump(target,3,3);self.growth_power[target]=3;self.state()
            self.attack(['enemy']);self.block([] if m=='no_block' else [('guard' if m=='other_block' else 'source','enemy',1)])
            if m=='source_removed':self.remove_source()
            self.finish();self.cleanup()
            if c==SPIDER and m=='two_combats':
                self.visit(p);self.visit(self.foe);self.attack(['enemy1']);self.block([('source','enemy1',1)]);self.spider_pending=True;self.counters.setdefault('source',0);self.finish();self.cleanup()
        else:
            if m=='source_removed':self.remove_source()
            if m in ('non_minotaur','foreign_minotaur','source_removed'):
                ref='ally' if m=='non_minotaur' else 'minotaur';self.attack([],rejected=[ref])
            else:self.attack(['minotaur'] if m=='fresh_ally' else ['source','minotaur','ally'] if m=='mixed' else ['source'])
            self.block();self.finish();self.cleanup()
    def run(self):
        if not self.start():return
        c,m=self.id,self.scene
        if c==RAFIQ or c==MOTH and m=='unblocked_attack':self.mature()
        elif c in (MOTH,SPIDER,MASTER) or c==MIASMA and m!='own_attack' or c==CHARGE and m=='foe_attack':self.visit(self.foe)
        if c==LENS:
            if m!='unequipped':self.equip('host')
            if m=='reequip':self.equip('other')
        if c==WARCALLER:
            if m=='foreign_minotaur':self.visit(self.foe)
            if m in ('fresh_ally','foreign_minotaur','source_removed'):self.cast('minotaur')
            if m=='non_minotaur':self.cast('ally')
            self.state()
        replay=self.mode=='replay'
        if replay:self.emit('capture');cut=len(self.steps)
        self.scenario()
        if replay:
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def expand(name,cid,declaration,shape,selected,rows,oracle):
    spec(declaration,oracle[name]);validate_witnesses(oracle,rows);result=[];names={r['csvid']:n for n,r in rows.items()}
    for variant in selected:
        mode,p=variant.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run()
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=ref,name=names[i],player=who,zone=ZONES[z]) for ref,who,z,i,f in b.setup],steps=[operation(s) for s in b.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=GAPS[cid])))
    return result

GRAMMAR.update({2207: 'Vigilance\nWhenever this creature blocks or becomes blocked by a white creature, this creature gains first strike until end of turn.', 2223: 'Enchant creature\nEnchanted creature loses flying.\nWhenever enchanted creature blocks or becomes blocked by a creature, the other creature gains first strike until end of turn.', 2425: "Flying\nWhenever this creature becomes blocked by a nonartifact, non-Dragon creature, that creature gets -X/-0 until end of turn, where X is half the creature's power, rounded down.", 3220: 'Whenever one or more creatures attack you, you gain 1 life for each attacking creature.', 3378: "Whenever a creature blocks, this enchantment deals 1 damage to that creature's controller.", 4404: 'Whenever a creature attacks you, it gets -1/-0 until end of turn.', 4594: 'Whenever this creature becomes blocked, you may draw three cards.', 4870: 'Whenever one or more creatures attack you, if this creature is untapped, you may untap all creatures you control.', 5485: "Whenever a creature blocks, this enchantment deals 1 damage to that creature's controller.", 6220: 'Whenever you attack with three or more creatures, draw a card.', 6762: "Defender (This creature can't attack.)\nWhenever this creature blocks, you may draw a card.", 7765: 'Whenever Agrus Kos attacks, attacking red creatures get +2/+0 and attacking white creatures get +0/+2 until end of turn.', 8679: 'Trample\nWhenever a creature you control with trample attacks, it gets +2/+2 until end of turn.', 9197: 'This creature can block an additional creature each combat.\nWhenever this creature blocks two or more creatures, it gains first strike until end of turn.', 9430: 'Whenever a creature you control attacks, it gets +1/+0 until end of turn for each other attacking creature that shares a creature type with it.', 9913: 'Exalted (Whenever a creature you control attacks alone, that creature gets +1/+1 until end of turn.)\nWhenever a creature you control attacks alone, you may tap target creature.', 9920: 'Flying\nExalted (Whenever a creature you control attacks alone, that creature gets +1/+1 until end of turn.)\nWhenever a creature you control attacks alone, it gains lifelink until end of turn.', 10806: 'Defender\nWhenever a creature you control with defender blocks, you may gain 2 life.', 11837: 'Defender\nWhenever this creature blocks, you gain 3 life.', 12179: 'Enchant creature\nWhenever enchanted creature blocks, you gain 3 life.', 13152: 'Whenever a creature you control attacks, put a +1/+1 counter on it.', 13222: 'Enchant creature\nWhenever enchanted creature attacks or blocks, its controller loses 2 life.', 13321: 'As long as your life total is greater than or equal to your starting life total, creatures you control get +1/+1.\nWhenever one or more creatures you control attack, you gain life equal to the number of attacking creatures.', 13360: 'Flying\nWhenever a creature with flying attacks, you may draw a card.', 13824: 'Enchant creature\nWhenever enchanted creature attacks, it gets +X/+0 until end of turn, where X is your devotion to red. (Each {R} in the mana costs of permanents you control counts toward your devotion to red.)', 14137: 'Whenever you attack with two or more creatures, draw a card.', 16047: 'Whenever a creature you control attacks, defending player loses 1 life and you gain 1 life.', 16602: 'Whenever one or more creatures attack, you may have target attacking creature gain double strike until end of turn.', 16631: 'Trample, indestructible\nWhenever another creature you control attacks, it gains trample and indestructible until end of turn.'})
"""Additive, whole-card followers; calibrated pilot classes remain immutable."""
PILOT_IDS=frozenset(MODES);PilotBoard=Board;pilot_classify=classify;pilot_operation=operation
AGRUS,BENEDICTION,STRAIN,BATTLEGRACE,BRIAR,CATACOMB,FAVOR,GLEAM,LAIR,MILITARY,PRAYER,INSTINCT,PATH,CAPTAIN,PRIDE,MEMBRANE,REVEILLE,HEIR,ANIMOSITY,POSSESSION,STONEBROW,THUNDER,WINDREADER,GHOST,HEAT,HARNESS,CAMPAIGN,HERITAGE,CHIEFTAIN=(7765,9913,5485,9920,4404,2425,12179,13152,9197,14137,3220,6220,13321,10806,11837,6762,4870,4594,9430,13222,8679,13824,13360,2207,3378,2223,16047,16602,16631)
FOLLOW_MODES={
 AGRUS:('mixed','solo','foe_attack','resting','source_removed','replay','short_mana'),
 BENEDICTION:('alone','team','decline','foe_attack','own_target','source_removed','replay','short_mana'),
 STRAIN:('one','two','foe_blocks','no_block','source_removed','replay','short_mana'),
 HEAT:('one','two','foe_blocks','no_block','source_removed','replay','short_mana'),
 BATTLEGRACE:('alone_source','alone_ally','team','flying','blocked','replay','short_mana'),
 BRIAR:('one','two','own_attack','source_removed','replay','short_mana'),
 CATACOMB:('even','odd','artifact','dragon','zero','unblocked','replay','short_mana'),
 FAVOR:('own_block','foreign_block','host_attacks','other_block','source_removed','replay','short_mana'),
 GLEAM:('one','two','foe_attack','resting','source_removed','two_combats','replay','short_mana'),
 LAIR:('one','two','third_illegal','other_block','replay','short_mana'),
 MILITARY:('below','threshold','above','foe_attack','source_removed','replay','short_mana'),
 INSTINCT:('below','threshold','above','foe_attack','source_removed','replay','short_mana'),
 PRAYER:('one','two','own_attack','no_attack','source_removed','replay','short_mana'),
 PATH:('above','below','recover','two','foe_attack','source_removed','replay','short_mana'),
 CAPTAIN:('self_block','ally_defender','ordinary_block','foe_defender','decline','attack_illegal','replay','short_mana'),
 PRIDE:('self_block','other_block','no_block','attack_illegal','replay','short_mana'),
 MEMBRANE:('self_block','other_block','no_block','decline','attack_illegal','replay','short_mana'),
 REVEILLE:('untap','tapped_source','decline','own_attack','source_removed','replay','short_mana'),
 HEIR:('blocked','unblocked','other_block','decline','replay','short_mana'),
 ANIMOSITY:('matching','mixed','changeling','resting','foe_attack','source_removed','replay','short_mana'),
 POSSESSION:('own_attack','foreign_attack','own_block','foreign_block','other_creature','source_removed','replay','short_mana'),
 STONEBROW:('self','team','no_trample','foe_trample','blocked','source_removed','replay','short_mana'),
 THUNDER:('devotion_one','devotion_three','foreign_host','host_blocks','remove_support','source_removed','replay','short_mana'),
 WINDREADER:('own','source_flying','foe','two_flyers','ground','decline','source_removed','replay','short_mana'),
 GHOST:('white_attack','nonwhite_attack','white_block','nonwhite_block','cleanup','replay','short_mana'),
 HARNESS:('host_attack','host_blocks','foreign_host','loss_flying','source_removed','replay','short_mana'),
 CAMPAIGN:('one','two','foe_attack','no_attack','source_removed','replay','short_mana'),
 HERITAGE:('own_target','foe_target','decline','two','source_removed','replay','short_mana'),
 CHIEFTAIN:('source_destroy','source_trample','other_trample','other_indestructible','resting','foreign_attack','source_removed','replay','short_mana')}
MODES.update(FOLLOW_MODES)
HUMAN_ONLY={(CAPTAIN,'decline'),(MEMBRANE,'decline'),(REVEILLE,'decline'),(WINDREADER,'decline'),(HERITAGE,'decline'),(HERITAGE,'foe_target')}
DEFAULT.update({c:v[0] for c,v in FOLLOW_MODES.items()})
AURAS={FAVOR,POSSESSION,THUNDER,HARNESS};ATTACK_DRAW={MILITARY,INSTINCT,WINDREADER};BLOCK_DRAW={MEMBRANE,HEIR}
WITNESSES.update({'Hill Giant','Glory Seeker',"Mons's Goblin Raiders",'Wall of Stone','Snapping Drake','Spire Golem','Furnace Whelp','Wall of Denial','Amoeboid Changeling','War Mammoth','Raging Goblin','Shock','Murder','Twiddle'})
GAPS.update({c:['Actual two-seat declarations and paid complete source; optional AI decisions are not forced or classified as rules failures. No multiplayer/planeswalker-defender routing or artificial histories.'] for c in FOLLOW_MODES})
for c in (CAPTAIN,MEMBRANE,REVEILLE,WINDREADER,HERITAGE):GAPS[c]+=['The native AI selects a fixed optional-trigger policy. Offered human decline/alternate-controller choices are covered; no unoffered AI choice or strategy result is claimed.']
GAPS[HEIR]+=['Printed becomes-blocked draw intent and zero-unused numerical receipt are preserved. The native unprinted activated proxy is explicitly rejected, never invoked as a substitute trigger.']
GAPS[LAIR]+=['After a true two-block declaration, real Unsummon removes one attacker before damage. This isolates granted first strike with one remaining damage recipient and avoids demanding an AI damage-allocation strategy.']

def variants(shape):return [f'{mode}_{p}' for mode in MODES[shape['csvid']] for p in (0,1) if not (p==1 and (shape['csvid'],mode) in HUMAN_ONLY)]
def classify(record,cid):
    if cid in PILOT_IDS:return pilot_classify(record,cid)
    pin=profiles()['sources'].get(record.get('name'))
    if cid not in FOLLOW_MODES or not pin or not exact(record,pin['oracle']) or pin['registry']['csvid']!=cid or record.get('layout')!='normal' or record.get('card_faces') or normalized(record['oracle_text'])!=normalized(GRAMMAR[cid]):raise ValueError('complete pinned combat-value follower required')
    return dict(csvid=cid,mana_cost=record['mana_cost'],keywords=record.get('keywords',[]),mechanism='audited_'+str(cid))
def operation(s):
    op,ref,other,prop,p,v,z,index,color=s
    if op in ('choose_trigger_source','choose_optional_target'):return dict(op=op,ref=ref,player=p)
    if op=='assert_forced_target_choices':return dict(op=op,value=v)
    return pilot_operation(s)

class FollowBoard(PilotBoard):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.pending_block_damage=[0,0];self.pending_damage_named=False
        self.counters={};self.fresh=set();self.growth_power={};self.deck=[];self.double=set();self.first=set();self.trample=set();self.indestructible=set();self.lifelink=set();self.attackers=[];self.blockmap={};self.spider_pending=False;self.static_on=False;self.host=None
        if c==AGRUS:
            self.add('red','Hill Giant',p);self.add('white','Glory Seeker',p);self.add('ally',BEAR,p);self.add('resting','Glory Seeker',p);self.add('enemy',CANCRIX,q)
        elif c in (BENEDICTION,BATTLEGRACE,BRIAR,GLEAM,PRAYER,PATH,CAMPAIGN,HERITAGE,STONEBROW,CHIEFTAIN):
            self.add('ally','War Mammoth' if c==STONEBROW else BEAR,p);self.add('partner',SMALL,p);self.add('resting',BEAR,p);self.add('enemy','War Mammoth' if c==STONEBROW and m=='foe_trample' else CANCRIX,q);self.add('enemy1',SMALL,q)
            if c==PATH and m in ('below','recover'):self.add('shock','Shock',q,HAND)
            if c==CHIEFTAIN:
                self.add('murder','Murder',q,HAND)
                if m=='other_indestructible':self.add('after_murder','Murder',q,HAND)
        elif c in (STRAIN,HEAT):
            self.add('ally',ORNI,p);self.add('partner',ORNI,p);self.add('enemy',ORNI,q);self.add('enemy1',ORNI,q)
        elif c==CATACOMB:
            self.add('enemy',{'even':WEB,'odd':'Snapping Drake','artifact':'Spire Golem','dragon':'Furnace Whelp','zero':'Wall of Denial'}.get(m,WEB),q)
        elif c in AURAS:
            hp=q if m in ('foreign_block','foreign_attack','foreign_host') else p;self.host='host';self.add('host',FLYER if c==HARNESS else BEAR,hp)
            self.add('enemy',FLYER if c==HARNESS and m=='loss_flying' else SMALL if c==HARNESS else CANCRIX,1-hp);self.add('other',WEB if c==FAVOR else BEAR,hp)
            if c==THUNDER:
                self.add('foreign_red','Raging Goblin',q)
                if m in ('devotion_three','foreign_host','remove_support'):self.add('red0','Raging Goblin',p);self.add('red1','Hill Giant',p)
                if m=='remove_support':self.add('support_bounce',BOUNCE,q,HAND)
        elif c in (MILITARY,INSTINCT):
            for i in range(4):self.add(f'a{i}',SMALL,p)
            self.add('enemy',SMALL,q)
        elif c in (CAPTAIN,PRIDE,MEMBRANE,REVEILLE):
            self.add('ally','Wall of Stone' if c==CAPTAIN and m=='ally_defender' else BEAR,p);self.add('other',SMALL,p);self.add('enemy','Wall of Stone' if c==CAPTAIN and m=='foe_defender' else BEAR,q);self.add('foreign',BEAR,q)
            if c==REVEILLE:
                self.add('tap0','Twiddle',q,HAND)
                if m in ('untap','tapped_source'):self.add('tap1','Twiddle',q,HAND)
        elif c==LAIR:
            for i in range(3):self.add(f'enemy{i}',BEAR,q)
            self.add('guard',WEB,p);self.add('clear_block',BOUNCE,p,HAND)
        elif c==HEIR:self.add('enemy','Wall of Stone',q);self.add('other',SMALL,p)
        elif c==ANIMOSITY:
            self.add('ally',BEAR,p);self.add('partner',BEAR,p);self.add('goblin',"Mons's Goblin Raiders",p);self.add('changeling','Amoeboid Changeling',p);self.add('enemy',BEAR,q)
        elif c==WINDREADER:self.add('ally',FLYER,p);self.add('ground',SMALL,p);self.add('enemy',FLYER,q);self.add('guard',CANCRIX,q)
        elif c==GHOST:self.add('enemy',SMALL if m in ('white_attack','white_block','cleanup') else "Mons's Goblin Raiders",q);self.add('enemy1',"Mons's Goblin Raiders",q)
        else:raise AssertionError(c)
        if c in ATTACK_DRAW|BLOCK_DRAW:
            for i in range(12):
                ref=f'deck{i}';self.add(ref,DECK[i%len(DECK)],p,LIBRARY);self.deck.append(ref)
        if m=='source_removed':self.add('removal',BOUNCE if 'Creature' in self.oracle[self.name]['type_line'] else DISENCHANT,q,HAND)
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
        for r,(n,who,z) in self.cards.items():
            keys=self.oracle[n].get('keywords',[])
            if 'Trample' in keys:self.trample.add(r)
            if 'Indestructible' in keys:self.indestructible.add(r)
        self.printed_trample=set(self.trample);self.printed_indestructible=set(self.indestructible)
    def sync_static(self):
        enabled=self.id==PATH and self.cards['source'][2]==FIELD and self.life[self.owner]>=20
        if enabled!=self.static_on:
            for r,e in self.entities.items():
                if self.cards[r][1]==self.owner and 'power' in e:self.pump(r,1 if enabled else -1,1 if enabled else -1)
            self.static_on=enabled
    def state(self):
        self.sync_static();super().state()
        if self.id in ATTACK_DRAW|BLOCK_DRAW:
            for i,r in enumerate(self.deck):self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.mode=='short_mana':
            pool=list(self.source_cost());i=next(i for i,n in enumerate(pool) if n);pool[i]-=1;self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();return False
        self.cast('source',self.host);self.state();return True
    def tap_real(self,target,spell):
        self.cast(spell,target,resolve=False);self.emit('choose_dialog',player=self.cards[spell][1],value=0);self.resolve();self.move(spell,GRAVE);self.entities[target]['tapped']=1;self.state()
    def accept_trigger(self,count=1):
        if self.owner==0:
            for _ in range(count):self.emit('choose_trigger_source','source',player=self.owner)
    def shares(self,a,b):
        ra,rb=(self.oracle[self.cards[r][0]] for r in (a,b))
        return bool('Changeling' in ra.get('keywords',[]) or 'Changeling' in rb.get('keywords',[]) or set(ra['type_line'].split('—')[-1].split())&set(rb['type_line'].split('—')[-1].split()))
    def attack(self,refs,rejected=()):
        c,m,p=self.id,self.scene,self.owner;self.attackers=list(refs);live=self.cards['source'][2]==FIELD;own=self.active==p
        self.emit('begin_attackers')
        for ref in rejected:self.emit('attack',ref,value=0)
        for ref in refs:
            self.emit('attack',ref,value=1);self.entities[ref]['tapped']=int('Vigilance' not in self.oracle[self.cards[ref][0]].get('keywords',[]))
        wind=sum('Flying' in self.oracle[self.cards[r][0]].get('keywords',[]) for r in refs)
        if live:
            if c==BENEDICTION and own and len(refs)==1:
                if m=='decline':self.emit('choose_optional_target','enemy',player=p)
                else:self.emit('choose_target','resting' if m=='own_target' else 'enemy',player=p)
            if c==REVEILLE and not own and refs and not self.entities['source']['tapped'] and m!='decline':self.accept_trigger()
            if c==WINDREADER and wind and m!='decline':self.accept_trigger(wind)
            if c==HERITAGE and refs and m!='decline':self.accept_trigger();self.emit('choose_target',refs[0],player=p)
        self.emit('finish_attackers');self.resolve()
        for ref in refs:self.at(ref,'attacking',1)
        if live:
            if c==AGRUS and 'source' in refs:
                for ref in refs:
                    colors=self.oracle[self.cards[ref][0]].get('colors',[]);self.pump(ref,2*int('R' in colors),2*int('W' in colors))
            if c in (BENEDICTION,BATTLEGRACE) and own and len(refs)==1:
                self.pump(refs[0],1,1)
                if c==BATTLEGRACE:self.lifelink.add(refs[0])
                elif m!='decline':self.entities['resting' if m=='own_target' else 'enemy']['tapped']=1
            if c==BRIAR and not own:
                for ref in refs:self.pump(ref,-1,0)
            if c==GLEAM and own:
                for ref in refs:self.counters[ref]=self.counters.get(ref,0)+1;self.pump(ref,1,1)
            if c in (MILITARY,INSTINCT) and own and len(refs)>=(2 if c==MILITARY else 3):self.draw(1)
            if c==PRAYER and not own:self.life[p]+=len(refs)
            if c==PATH and own:self.life[p]+=len(refs)
            if c==REVEILLE and not own and refs and not self.entities['source']['tapped'] and m!='decline':
                for r,(n,who,z) in self.cards.items():
                    if who==p and z==FIELD and 'Creature' in self.oracle[n]['type_line']:self.entities[r]['tapped']=0
            if c==ANIMOSITY and own:
                for ref in refs:self.pump(ref,sum(other!=ref and self.shares(ref,other) for other in refs),0)
            if c==POSSESSION and self.host in refs:self.life[self.cards[self.host][1]]-=2
            if c==STONEBROW and own:
                for ref in refs:
                    if ref in self.trample:self.pump(ref,2,2)
            if c==THUNDER and self.host in refs:
                devotion=sum(self.oracle[n]['mana_cost'].count('{R}') for n,who,z in self.cards.values() if who==p and z==FIELD);self.pump(self.host,devotion,0)
            if c==WINDREADER and wind and m!='decline':self.draw(wind)
            if c==CAMPAIGN and own:self.life[p]+=len(refs);self.life[1-p]-=len(refs)
            if c==HERITAGE and refs and m!='decline':self.double.add(refs[0])
            if c==CHIEFTAIN and own:
                for ref in refs:
                    if ref!='source':self.trample.add(ref);self.indestructible.add(ref)
        if c==BENEDICTION and m=='decline':self.emit('assert_forced_target_choices',value=0)
        self.state()
    def block(self,assignments=(),**unused):
        c,m,p=self.id,self.scene,self.owner;self.blockmap={};self.emit('begin_blockers')
        for blocker,attacker,legal in assignments:
            self.emit('block',blocker,other=attacker,value=legal)
            if legal:self.blockmap.setdefault(attacker,[]).append(blocker)
        source_blocks=any('source' in bs for bs in self.blockmap.values());live=self.cards['source'][2]==FIELD
        defender_blocks=[b for bs in self.blockmap.values() for b in bs]
        cap=[b for b in defender_blocks if self.cards[b][1]==p and 'Defender' in self.oracle[self.cards[b][0]].get('keywords',[])]
        if live and c==CAPTAIN and p==0:
            for _ in cap:self.emit('choose_dialog',player=p,value=int(m=='decline'))
        if live and c==MEMBRANE and source_blocks and p==0:self.emit('choose_dialog',player=p,value=int(m=='decline'))
        self.emit('advance_combat');self.resolve()
        if live:
            if c in (STRAIN,HEAT):
                for blocker in defender_blocks:self.pending_block_damage[self.cards[blocker][1]]+=1
                if len(defender_blocks)==1:
                    self.emit('bind_internal_effect','pending_damage',player=self.cards[defender_blocks[0]][1],value=901);self.at('pending_damage','csvid',901);self.at('pending_damage','in_play',1);self.pending_damage_named=True
            if c==CATACOMB and 'source' in self.blockmap:
                for b in self.blockmap['source']:
                    r=self.oracle[self.cards[b][0]]
                    if 'Artifact' not in r['type_line'] and 'Dragon' not in r['type_line']:self.pump(b,-(self.entities[b]['power']//2),0)
            if c==FAVOR and self.host in defender_blocks:self.life[p]+=3
            if c==LAIR and sum(b=='source' for b in defender_blocks)>=2:self.first.add('source')
            if c==CAPTAIN and m!='decline':self.life[p]+=2*len(cap)
            if c==PRIDE and source_blocks:self.life[p]+=3
            if c==MEMBRANE and source_blocks and m!='decline':self.draw(1)
            if c==HEIR and 'source' in self.blockmap and m!='decline':
                self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.emit('assert_stack',value=1);self.resolve();self.draw(3)
            if c==POSSESSION and self.host in defender_blocks:self.life[self.cards[self.host][1]]-=2
            if c==GHOST:
                others=self.blockmap.get('source',[]) if 'source' in self.attackers else [a for a,bs in self.blockmap.items() if 'source' in bs]
                if any('W' in self.oracle[self.cards[r][0]].get('colors',[]) for r in others):self.first.add('source')
            if c==HARNESS:
                others=self.blockmap.get(self.host,[]) if self.host in self.attackers else [a for a,bs in self.blockmap.items() if self.host in bs];self.first.update(others)
        for a in self.attackers:self.at(a,'blocked',int(a in self.blockmap))
        if c==LAIR and source_blocks:self.at('source','blocking_count',sum(b=='source' for b in defender_blocks))
        self.state()
    def hit(self,ref,number):
        if self.cards[ref][2]!=FIELD:return
        e=self.entities[ref];e['damage']=e.get('damage',0)+max(0,number)
        if e['damage']>=e['toughness'] and ref not in self.indestructible:
            self.move(ref,GRAVE)
            if self.host==ref and self.cards['source'][2]==FIELD:self.move('source',GRAVE)
    def finish(self,**unused):
        self.emit('combat_damage')
        for seat,loss in enumerate(self.pending_block_damage):self.life[seat]-=loss
        self.pending_block_damage=[0,0]
        if self.pending_damage_named:self.at('pending_damage','in_play',0);self.pending_damage_named=False
        for first_step in (True,False):
            damage=[]
            for a in self.attackers:
                if self.cards[a][2]!=FIELD:continue
                blockers=[b for b in self.blockmap.get(a,[]) if self.cards[b][2]==FIELD]
                def acts(r):return r in self.double or ((r in self.first)==first_step)
                if a not in self.blockmap or not blockers:
                    if acts(a) and (a not in self.blockmap or a in self.trample):
                        v=max(0,self.entities[a]['power']);self.life[1-self.active]-=v
                        if a in self.lifelink:self.life[self.active]+=v
                    continue
                assert len(blockers)==1,'new cases close a second blocker before damage, rather than invent allocation'
                b=blockers[0]
                if acts(a):
                    v=max(0,self.entities[a]['power']);amount=min(v,max(0,self.entities[b]['toughness']-self.entities[b].get('damage',0))) if a in self.trample else v
                    damage.append((b,amount));self.life[1-self.active]-=v-amount
                    if a in self.lifelink:self.life[self.active]+=v
                if acts(b):
                    v=max(0,self.entities[b]['power']);damage.append((a,v))
                    if b in self.lifelink:self.life[1-self.active]+=v
            for target,amount in damage:self.hit(target,amount)
        self.emit('refresh');self.emit('assert_unused_choices');self.emit('assert_stack');self.emit('end_combat');self.emit('refresh');self.state()
    def cleanup(self):
        self.emit('cleanup');self.emit('refresh');self.double.clear();self.first.clear();self.lifelink.clear();self.trample=set(self.printed_trample);self.indestructible=set(self.printed_indestructible);self.static_on=False
        for r,e in self.entities.items():
            if 'power' in e:e['power'],e['toughness']=(v+self.counters.get(r,0) for v in self.base[r]);e['damage']=0
        self.state()
    def bounce(self,spell,target):
        self.cast(spell,target);self.move(target,HAND)
        if target==self.host and self.cards['source'][2]==FIELD:self.move('source',GRAVE)
        self.state()
    def murder(self,spell,target):
        self.cast(spell,target)
        if target not in self.indestructible:self.move(target,GRAVE)
        self.state()
    def scenario(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if m=='source_removed':self.remove_source()
        if c==AGRUS:refs=['red','white'] if m=='source_removed' else ['enemy'] if m=='foe_attack' else ['source','red','white','ally'] if m in ('mixed','resting') else ['source'];self.attack(refs);self.block();self.finish()
        elif c==BENEDICTION:self.attack(['enemy'] if m=='foe_attack' else ['ally','partner'] if m=='team' else ['ally']);self.block();self.finish()
        elif c in (STRAIN,HEAT):
            refs=['enemy','enemy1'] if m=='foe_blocks' else ['ally','partner'] if m=='two' else ['ally'];self.attack(refs)
            blocks=[] if m=='no_block' else [('ally','enemy',1),('partner','enemy1',1)] if m=='foe_blocks' else [('enemy','ally',1),('enemy1','partner',1)] if m=='two' else [('enemy','ally',1)];self.block(blocks);self.finish()
        elif c==BATTLEGRACE:
            refs=['source','ally'] if m=='team' else ['ally'] if m in ('alone_ally','blocked') else ['source'];self.attack(refs);self.block([('enemy','ally',1)] if m=='blocked' else [('enemy','source',0)] if m=='flying' else []);self.finish()
        elif c in (BRIAR,PRAYER,CAMPAIGN,GLEAM):
            own=self.active==p;refs=[] if m=='no_attack' else ['ally','partner'] if own and m=='two' else ['enemy','enemy1'] if not own and m=='two' else ['ally'] if own else ['enemy'];self.attack(refs);self.block();self.finish();self.cleanup()
            if c==GLEAM and m=='two_combats':self.visit(q);self.visit(p);self.attack(['ally']);self.block();self.finish()
        elif c==CATACOMB:self.attack(['source']);self.block([] if m=='unblocked' else [('enemy','source',1)]);self.finish()
        elif c in AURAS:
            if c==THUNDER and m=='remove_support':self.bounce('support_bounce','red0')
            if m=='loss_flying':self.attack(['enemy']);self.block([('host','enemy',0)])
            elif m in ('own_block','foreign_block','host_blocks'):self.attack(['enemy']);self.block([('host','enemy',1)])
            elif m=='other_block':self.attack(['enemy']);self.block([('other','enemy',1)])
            else:
                self.attack(['other'] if m=='other_creature' else ['host']);self.block([('enemy','host',0)] if c==HARNESS and m=='source_removed' else [('enemy','host',1)] if c==HARNESS else [])
            self.finish()
        elif c in (MILITARY,INSTINCT):
            need=2 if c==MILITARY else 3;n=need-1 if m=='below' else need+1 if m=='above' else need
            self.attack(['enemy'] if m=='foe_attack' else [f'a{i}' for i in range(n)]);self.block();self.finish()
        elif c==PATH:
            if m in ('below','recover'):
                self.emit('choose_player',player=q,value=p);self.cast('shock');self.life[p]-=2;self.state()
            self.attack(['enemy'] if m=='foe_attack' else ['ally','partner'] if m in ('recover','two') else ['ally']);self.block();self.finish()
        elif c in (CAPTAIN,PRIDE,MEMBRANE):
            if m=='attack_illegal':self.attack([],rejected=['source']);self.block()
            elif m=='foe_defender':self.attack(['ally']);self.block([('enemy','ally',1)])
            else:self.attack(['enemy']);self.block([] if m=='no_block' else [('ally' if m in ('ally_defender','ordinary_block','other_block') else 'source','enemy',1)])
            self.finish()
        elif c==LAIR:
            refs=['enemy0','enemy1','enemy2'] if m=='third_illegal' else ['enemy0','enemy1'] if m=='two' else ['enemy0'];self.attack(refs)
            blocks=[('guard','enemy0',1)] if m=='other_block' else []
            if m!='other_block':blocks=[('source',r,int(i<2)) for i,r in enumerate(refs)]
            self.block(blocks)
            if m in ('two','third_illegal'):self.bounce('clear_block','enemy1')
            self.finish()
        elif c==REVEILLE:
            if m=='untap':self.tap_real('foreign','tap1')
            self.attack(['other'] if m=='own_attack' else ['enemy']);self.block();self.finish()
        elif c==HEIR:self.attack(['other'] if m=='other_block' else ['source']);self.block([] if m=='unblocked' else [('enemy','other' if m=='other_block' else 'source',1)]);self.finish()
        elif c==ANIMOSITY:
            refs=['enemy'] if m=='foe_attack' else ['ally','changeling','goblin'] if m=='changeling' else ['ally','goblin'] if m=='mixed' else ['ally'] if m=='resting' else ['ally','partner'];self.attack(refs);self.block();self.finish()
        elif c==STONEBROW:
            refs=['ally'] if m=='source_removed' else ['enemy'] if m=='foe_trample' else ['partner','resting'] if m=='no_trample' else ['source','ally','partner'] if m=='team' else ['source'];self.attack(refs);self.block([('enemy','source',1)] if m=='blocked' else []);self.finish()
        elif c==WINDREADER:
            refs=['enemy'] if m=='foe' else ['ground'] if m=='ground' else ['source','ally'] if m=='two_flyers' else ['source'] if m=='source_flying' else ['ally'];self.attack(refs);self.block([('guard','source',0)] if m=='source_flying' else []);self.finish()
        elif c==GHOST:
            defend=m.endswith('_block');self.attack(['enemy'] if defend else ['source']);self.block([('source','enemy',1)] if defend else [('enemy','source',1)]);self.finish();self.cleanup()
            if m=='cleanup':self.visit(q);self.visit(p);self.attack(['source']);self.block([('enemy1','source',1)]);self.finish()
        elif c==HERITAGE:self.attack(['enemy'] if m=='foe_target' else ['ally','partner'] if m=='two' else ['ally']);self.block();self.finish()
        elif c==CHIEFTAIN:
            if m in ('source_destroy','resting'):self.murder('murder','source' if m=='source_destroy' else 'resting')
            ref='source' if m in ('source_destroy','source_trample','resting') else 'enemy' if m=='foreign_attack' else 'ally';self.attack([ref])
            if m=='foreign_attack':self.murder('murder','enemy');self.block()
            else:self.block([('enemy',ref,1)] if m in ('source_trample','other_trample','other_indestructible','source_removed') else [])
            self.finish()
            if m=='other_indestructible':self.cleanup();self.murder('after_murder','ally')
        else:raise AssertionError(c)
        self.cleanup()
    def run(self):
        if not self.start():return
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        creature='Creature' in self.oracle[self.name]['type_line']
        block=(c in (CAPTAIN,PRIDE,MEMBRANE,REVEILLE,LAIR) and m not in ('attack_illegal','own_attack','foe_defender')) or (c in AURAS and m in ('own_block','foreign_block','host_blocks','other_block','loss_flying')) or c==GHOST and m.endswith('_block')
        hostseat=self.cards[self.host][1] if self.host else p
        active=1-hostseat if c in AURAS and block else hostseat if c in AURAS else q if block else q if m in ('foe_attack','foe','foe_target','foe_trample','foreign_attack') else p
        if c in (BRIAR,PRAYER) and m not in ('own_attack','short_mana'):active=q
        if c==PATH and m=='foe_attack':active=q
        if c in (STRAIN,HEAT) and m=='foe_blocks':active=q
        if creature and active==p:self.mature()
        if c==REVEILLE:
            if m=='tapped_source':self.tap_real('source','tap0');self.tap_real('ally','tap1')
            else:self.tap_real('ally','tap0')
        if active!=self.active:self.visit(active)
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.scenario()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

class Board:
    def __new__(cls,row,*args,**kwargs):return (PilotBoard if row['csvid'] in PILOT_IDS else FollowBoard)(row,*args,**kwargs)

original_expand=expand
def expand(name,cid,declaration,shape,selected,rows,oracle):
    result=original_expand(name,cid,declaration,shape,selected,rows,oracle)
    for case in result:
        mode=case['_recipe']['variant'].rsplit('_',1)[0]
        if cid==HEIR and mode in ('blocked','decline','replay'):
            case['_recipe']['untested_components']=[GAPS[HEIR][0],
              'The printed MAY is accepted through the actual native post-block response; declining takes no response. Raw can_activate is availability for this legacy response, not a claim of a printed activated ability.',
              'Automatic-trigger identity, source-departure-before-choice, counter-category classification and finer response timing remain unobserved by this driver.']
    return result

operation_before_pending_receipts=operation
def operation(s):
    if s[0]=='bind_internal_effect':return dict(op=s[0],ref=s[1],player=s[4],value=s[5])
    return operation_before_pending_receipts(s)
expand_before_pending_receipts=expand
def expand(name,cid,declaration,shape,selected,rows,oracle):
    result=expand_before_pending_receipts(name,cid,declaration,shape,selected,rows,oracle)
    for case in result:
        mode=case['_recipe']['variant'].rsplit('_',1)[0]
        if cid in (STRAIN,HEAT) and mode in ('one','two','foe_blocks','replay'):
            case['_recipe']['untested_components']=GAPS[cid]+[
              'The immediate post-declaration observation is an unsettled native Damage901 window, not an Oracle rule delaying trigger damage. The real damage-processing boundary then checks every printed per-block loss with zero-power combatants.',
              'Independent precombat priority/prevention timing is unobserved. A unique pending Damage901 is read-only bound when only one packet exists; multiple packets remain recorded in the pinned actual capture because the current internal binder requires uniqueness.']
    return result
