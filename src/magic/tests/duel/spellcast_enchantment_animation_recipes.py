"""Actual cast-trigger enchantment animation; whole pinned Oracle, no transform shortcut."""
import copy,json
from collections import Counter
from functools import lru_cache
from pathlib import Path
from counted_battlefield_damage_recipes import Game,types
FAMILY='spellcast_enchantment_animation';PREFIX='SpellcastEnchantmentAnimationRecipe'
PROFILE=Path(__file__).with_name('data')/'spellcast_enchantment_animation_wave9_profiles.json'
SHAPES={3794:('enchantment',5,5,'Treefolk'),3795:('artifact',5,3,'Soldier'),3801:('flying_creature',3,5,'Spider'),3834:('creature',2,4,'Soldier'),3842:('creature',4,4,'Giant'),3942:('spell',None,None,'Illusion')}
PILOT_IDS={3794,3795,3801,3834,3842,3942}
SHAPES.update({4006:('instant',4,4,'Ape'),3836:('creature',5,5,'Angel'),4028:('creature',3,3,'Knight'),3840:('creature',2,2,'Gargoyle'),3939:('spell',1,1,'Bird')})
FOLLOWER_GAPS=['Gargoyle also lacks a direct named subtype observer. Actual Coat of Arms plus Abbey Gargoyles supplies the typed positive contrast; no unknown property is emitted.']
COMMON=('matched','own_cast','wrong_spell','fresh_attack','cleanup','entry_control','witness_countered','source_countered','replay')
EXTRA={3794:(),3795:('trample',),3801:('reach',),3834:('reset',),3842:('multicolor','colorless','protection_targets','protection_damage','protection_block','allowed_block','typed','recast'),3942:('mv4','zero','later_mv','in_turn_animation')}
EXTRA.update({4006:(),3836:('flying','vigilance','flying_blocked'),4028:('first_strike',),3840:('flying','flying_blocked','typed'),3939:('flying','flying_blocked')})
WITNESSES={'Abbey Gargoyles','Centaur Courser','Shock','Demystify','Grizzly Bears','Memnite','Mind Stone','Seal of Fire','Wind Drake','Hill Giant','Counterspell','Murder','Giant Growth','Holy Strength','Unsummon','Sandstorm','Wall of Wood','Walking Corpse','Watchwolf','Coat of Arms','Soul Warden','Forest','Island','Mountain','Plains'}
STATIC={'Centaur Courser','Grizzly Bears','Memnite','Wind Drake','Hill Giant','Wall of Wood','Walking Corpse','Watchwolf','Forest','Island','Mountain','Plains'}
GAPS=['No fabricated trigger response phase, transform command, callback, counter or source-history seed.', 'Native alternate form identity is bookkeeping; independent Oracle P/T, type eligibility, color, zone and actual combat receipts determine rules correctness.', 'Giant has no direct named subtype observer. The typed branch uses actual Coat of Arms and Hill Giant, plus the distinct Wolf witness, as a subtype-sensitive gameplay contrast.', 'Multiplayer, control changes during a pending cast trigger, and a response to an individually stacked animation trigger are not modeled.', 'Source mana value after animation has no direct typed observer here; actual printed casting payment and same-object zones/age are independently tested.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,csvid=None):
    pin=profiles()['sources'].get(record.get('name'),{});cid=pin.get('registry',{}).get('csvid')
    if (cid not in SHAPES or csvid not in (None,cid) or pin.get('oracle')!=record or record.get('layout')!='normal' or record.get('card_faces') or record['type_line']!='Enchantment'):
        raise ValueError('whole exact normal animation source required')
    predicate,power,toughness,subtype=SHAPES[cid]
    return dict(csvid=cid,predicate=predicate,power=power,toughness=toughness,subtype=subtype,printed_mana_cost=record['mana_cost'])
def variants(shape):return [f'{m}_{p}' for m in COMMON+EXTRA[shape['csvid']] for p in (0,1)]
def check_variants(shape,selected):
    if type(selected)is not list or not selected or len(set(selected))!=len(selected) or any(type(v)is not str for v in selected) or set(selected)-set(variants(shape)):
        raise ValueError('distinct typed actual animation variants required')
def spec(declaration,record):
    shape=classify(record)
    if declaration.get('family')!=FAMILY or type(declaration.get('version'))is not int or declaration['version']!=2 or declaration.get('params')!=shape or declaration.get('oracle_text')!=record['oracle_text']:
        raise ValueError('whole Oracle and exact typed animation declaration required')
    check_variants(shape,declaration.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    from generate_cases import registry
    p=profiles();excluded={r['csvid'] for r in json.loads((PROFILE.parent/'unimplemented.json').read_bytes())['cases'].values()}
    if set(p['sources'])!={n for n,r in rows.items() if r['csvid'] in SHAPES} or set(p['witnesses'])!=WITNESSES or set(p['forms'])!=set(p['sources']):raise ValueError('complete six-source/witness/form pins required')
    for group in ('sources','witnesses'):
        for name,pin in p[group].items():
            r=rows.get(name,{});o=oracle.get(name,{})
            if pin!=dict(oracle=o,registry=r) or o.get('layout')!='normal' or r.get('kind')!='card' or r.get('csvid') in excluded or r.get('handler') in (None,'NULL','0') or r['handler']=='card_dummy' and name not in STATIC:
                raise ValueError('changed implemented source/witness '+name)
            if group=='sources':classify(o,r['csvid'])
    allrows={r['name']:r for r in registry()}
    for name,form in p['forms'].items():
        if form!=allrows.get(name+' Animated') or form['csvid']==p['sources'][name]['registry']['csvid']:raise ValueError('changed actual native creature form '+name)

class Board(Game):
    def __init__(self,name,shape,mode,owner,rows,oracle):
        self.name,self.cid,self.active=name,shape['csvid'],owner;self.life=[20,20];self.animated=False;self.captured_mv=None;self.armor_colors=set()
        self.caster=owner if mode=='own_cast' else 1-owner
        super().__init__(name,shape,mode,owner,rows,oracle)
    def build(self):
        m,p,f=self.mode,self.owner,self.foe
        for who in (0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains')*2):self.add(n,f'deck_{who}_{i}',who,'library')
        self.add('Murder','type_probe',p,'hand');self.add('Giant Growth','green_probe',p,'hand');self.add('Holy Strength','white_probe',p,'hand')
        pred=self.shape['predicate'];witness={'enchantment':'Seal of Fire','artifact':'Memnite','flying_creature':'Wind Drake','creature':'Grizzly Bears','spell':'Grizzly Bears','instant':'Shock'}[pred]
        if self.cid==4006 and m!='wrong_spell':self.add('Hill Giant','target',self.caster)
        if m=='wrong_spell':witness='Mind Stone' if pred in ('creature','spell') else 'Grizzly Bears'
        if pred=='spell' and m=='wrong_spell':witness='Forest'
        if self.cid==3842 and m in ('multicolor','protection_targets','protection_damage','protection_block','allowed_block','typed','recast'):witness='Watchwolf'
        if m=='colorless' or m=='zero':witness='Memnite'
        if m=='mv4':witness='Hill Giant'
        if m=='in_turn_animation':witness='Shock';self.add('Hill Giant','target',f)
        self.add(witness,'witness',self.caster,'hand')
        if m=='source_countered':self.add('Counterspell','counter',f,'hand')
        if m=='witness_countered':self.add('Counterspell','counter',p,'hand');self.add('Demystify','enchant_probe',p,'hand')
        if m in ('reset','later_mv'):self.add('Hill Giant' if m=='later_mv' else 'Grizzly Bears','second',f,'hand')
        if m in ('flying','vigilance'):self.add('Grizzly Bears','blocker',f)
        if m=='flying_blocked':self.add('Wind Drake','blocker',f)
        if m=='first_strike':self.add('Centaur Courser','blocker',f)
        if m=='trample':self.add('Wall of Wood','blocker',f)
        if m=='protection_block':self.add('Grizzly Bears','blocker',f)
        if m=='allowed_block':self.add('Walking Corpse','blocker',f)
        if m=='protection_damage':self.add('Sandstorm','sandstorm',f,'hand');self.add('Grizzly Bears','ally',p)
        if m=='typed':self.add('Coat of Arms','coat',p,'hand');self.add('Abbey Gargoyles' if self.cid==3840 else 'Hill Giant','type_ally' if self.cid==3840 else 'giant',p)
        if m=='recast':self.add('Unsummon','bounce',f,'hand')
        if m=='entry_control':self.add('Soul Warden','warden',p)
    def price(self,name):
        from recipes import cost_from_oracle
        return [0]*6 if self.oracle[name]['mana_cost']=='{0}' else cost_from_oracle(self.oracle[name])
    def actual_cast(self,ref,*,target=None,response=False):
        obj=self.cards[ref];p=obj['player'];price=self.price(obj['name']);self.fund(p,price)
        if target:self.emit('choose_target',ref=target,player=p)
        self.emit('cast_response' if response else 'cast',ref=ref,value=1);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=2 if response else 1)
        self.pools[p]=[0]*6;obj['zone']='stack';self.observe_mana()
    def finish(self,ref,*,countered=False):
        obj=self.cards[ref];obj['zone']='graveyard' if countered or set(types(self.oracle[obj['name']]))&{'Instant','Sorcery'} else 'battlefield'
        if ref=='witness' and obj['name']=='Shock' and not countered:self.cards['target']['damage']=2
        if obj['zone']=='battlefield' and 'Creature' in types(self.oracle[obj['name']]) and 'warden' in self.cards:self.life[self.owner]+=1
    def form_id(self):return profiles()['forms'][self.name]['csvid']
    def zone_id(self,ref,obj):return self.form_id() if ref=='source' and obj['zone']=='battlefield' and self.animated else self.rows[obj['name']]['csvid']
    def power(self,ref):
        obj=self.cards[ref]
        if ref=='source':base=self.captured_mv if self.cid==3942 else self.shape['power']
        else:base=int(self.oracle[obj['name']]['power'])
        return base+int(self.mode=='typed' and ref in ('source','giant','type_ally') and self.animated and self.cards['coat']['zone']=='battlefield')
    def toughness(self,ref):
        if ref=='source':return self.power(ref) if self.cid==3942 else self.shape['toughness']+int(self.mode=='typed' and self.cards['coat']['zone']=='battlefield')
        return int(self.oracle[self.cards[ref]['name']]['toughness'])+int(self.mode=='typed' and ref in ('giant','type_ally') and self.animated and self.cards['coat']['zone']=='battlefield')
    def state(self):
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.observe_mana()
        qty=Counter((v['player'],v['zone'],self.zone_id(k,v)) for k,v in self.cards.items())
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in ('hand','battlefield','library','graveyard','exile'):self.emit('assert_zone',player=p,zone=z,value=sum(n for (who,zone,_),n in qty.items() if (who,zone)==(p,z)))
            for i,v in enumerate(v for v in self.cards.values() if v['player']==p and v['zone']=='library'):self.emit('assert_zone_card',player=p,zone='library',index=i,value=self.rows[v['name']]['csvid'])
        for (p,z,cid),n in sorted(qty.items()):self.emit('assert_zone_multiplicity',player=p,zone=z,index=cid,value=n)
        for ref,v in self.cards.items():
            if v['zone']!='battlefield':continue
            for prop,val in (('in_play',1),('tapped',int(v['tapped'])),('csvid',self.zone_id(ref,v))):self.emit('assert_card',ref=ref,property=prop,value=val)
            creature=self.animated if ref=='source' else 'Creature' in types(self.oracle[v['name']])
            if creature:
                for prop,val in (('power',self.power(ref)),('toughness',self.toughness(ref)),('damage',v['damage'])):self.emit('assert_card',ref=ref,property=prop,value=val)
        if self.cards['source']['zone']=='battlefield':
            self.emit('can_target_creature',ref='type_probe',other='source',value=int(self.animated))
            if self.animated:
                self.emit('assert_card',ref='source',property='color',value=sum({'B':2,'U':4,'G':8,'R':16,'W':32}[c] for c in self.oracle[self.name]['colors']))
                if self.shape['subtype'] not in ('Giant','Gargoyle'):self.emit('assert_matching_permanents',player=self.owner,index=self.form_id(),property='subtype_'+self.shape['subtype'],value=1)
                if self.cid==4028:self.emit('assert_matching_permanents',player=self.owner,index=self.form_id(),property='subtype_Treefolk',value=0)
    def initialize(self):
        self.emit('turn',player=self.owner,value=0)
        for p in (0,1):self.fund(p,[0]*6)
        self.state()
    def advance(self):
        for p in (0,1):self.fund(p,[0]*6)
        self.emit('advance_turn');self.active=1-self.active;self.emit('untap_step',player=self.active);self.emit('turn',player=self.active,value=0)
        for v in self.cards.values():
            v['damage']=0
            if v['player']==self.active and v['zone']=='battlefield':v['tapped']=False
    def source(self):
        self.initialize();self.actual_cast('source')
        if self.mode=='source_countered':
            self.emit('announce_spell',ref='source');self.actual_cast('counter',response=True);self.emit('resolve_response');self.finish('source',countered=True);self.finish('counter');self.state();return False
        self.emit('resolve');self.finish('source');self.state();return True
    def qualifies(self,ref):
        obj=self.cards[ref];record=self.oracle[obj['name']];ts=types(record);pred=self.shape['predicate']
        return obj['player']==self.foe and (pred=='spell' or pred=='instant' and 'Instant' in ts or pred=='enchantment' and 'Enchantment' in ts or pred=='artifact' and 'Artifact' in ts or pred=='creature' and 'Creature' in ts or pred=='flying_creature' and 'Creature' in ts and 'Flying' in record.get('keywords',[]))
    def witness(self,ref='witness'):
        if 'Land' in types(self.oracle[self.cards[ref]['name']]):
            self.emit('play_land',ref=ref,value=1);self.cards[ref]['zone']='battlefield';self.state();return
        self.actual_cast(ref,target='target' if self.cards[ref]['name']=='Shock' else None);self.emit('announce_spell',ref=ref)
        if self.cards['source']['zone']=='battlefield' and not self.animated and self.qualifies(ref):
            self.animated=True;self.captured_mv=int(self.oracle[self.cards[ref]['name']]['cmc']);self.armor_colors=set(self.oracle[self.cards[ref]['name']]['colors']) if self.cid==3842 else set()
            if self.cid==3942 and self.captured_mv==0:self.cards['source']['zone']='graveyard';self.animated=False
        if self.mode=='witness_countered':
            self.actual_cast('counter',response=True);self.emit('resolve_response');self.finish(ref,countered=True);self.finish('counter')
        else:self.emit('resolve');self.finish(ref)
        self.state()
        if self.mode=='witness_countered':self.emit('can_cast',ref='enchant_probe',value=0)
    def require_creature(self):
        self.emit('require_card',ref='source',property='in_play',value=1);self.emit('require_card',ref='source',property='power',value=self.power('source'));self.emit('require_card',ref='source',property='toughness',value=self.toughness('source'))
    def combat(self,mode='unblocked'):
        self.require_creature()
        if mode=='reach':
            while self.active!=self.owner:self.advance()
            self.advance();attacker='witness';defender='source'
        else:
            if self.active!=self.owner:self.advance()
            attacker='source';defender='blocker'
        actor=self.cards[attacker]['player'];self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1);self.cards[attacker]['tapped']=not(self.cid==3836 and attacker=='source')
        if self.cid==3836 and attacker=='source':self.emit('assert_card',ref='source',property='attacking',value=1);self.emit('assert_card',ref='source',property='tapped',value=0)
        if mode=='protection_damage':self.emit('attack',ref='ally',value=1);self.cards['ally']['tapped']=True
        self.emit('finish_attackers');self.emit('resolve')
        if mode=='protection_damage':
            self.actual_cast('sandstorm');self.emit('resolve');self.finish('sandstorm');self.cards['ally']['damage']=1;self.state()
        self.emit('begin_blockers')
        if mode in ('reach','trample','protection_block','allowed_block','flying','vigilance','flying_blocked','first_strike'):self.emit('block',ref=defender,other=attacker,value=int(mode not in ('protection_block','flying','vigilance')))
        self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('end_combat_step',value=0)
        if mode=='reach':self.cards['witness']['zone']='graveyard';self.cards['source']['damage']=2
        elif mode=='trample':self.cards['blocker']['zone']='graveyard';self.life[self.foe]-=2
        elif mode=='allowed_block':self.cards['blocker']['zone']='graveyard';self.cards['source']['damage']=2
        elif mode=='first_strike':self.cards['blocker']['zone']='graveyard'
        elif mode=='flying_blocked':
            if self.power('source')>=2:self.cards['blocker']['zone']='graveyard'
            else:self.cards['blocker']['damage']=self.power('source')
            if self.toughness('source')<=2:self.cards['source']['zone']='graveyard';self.animated=False
            else:self.cards['source']['damage']=2
        else:self.life[self.foe]-=self.power('source')+(2 if mode=='protection_damage' else 0)
        self.state()
    def run(self):
        if not self.source():return None
        if self.mode=='in_turn_animation':self.advance();self.advance()
        elif self.caster!=self.active:self.advance()
        cut=len(self.steps) if self.mode=='replay' else None
        self.witness();m=self.mode
        if m in ('matched','own_cast','wrong_spell','entry_control','witness_countered','replay','multicolor','colorless','mv4','zero'):return cut
        if m in ('fresh_attack','in_turn_animation'):self.combat()
        elif m=='cleanup':self.advance();self.advance();self.state()
        elif m in ('trample','reach','protection_damage','protection_block','allowed_block','flying','vigilance','flying_blocked','first_strike'):self.combat(m)
        elif m=='protection_targets':
            self.emit('can_target_creature',ref='green_probe',other='source',value=0);self.emit('can_target_creature',ref='white_probe',other='source',value=0);self.emit('can_target_creature',ref='type_probe',other='source',value=1)
        elif m=='typed':
            if self.active!=self.owner:self.advance()
            self.actual_cast('coat');self.emit('resolve');self.finish('coat');self.state()
        elif m=='reset':
            self.require_creature();self.emit('require_can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1);self.emit('assert_stack',value=1);self.emit('resolve');self.animated=False;self.state()
            if self.active!=self.foe:self.advance()
            self.witness('second')
        elif m=='later_mv':self.witness('second')
        elif m=='recast':
            self.actual_cast('bounce',target='source');self.emit('resolve');self.finish('bounce');self.cards['source']['zone']='hand';self.animated=False;self.state()
            if self.active!=self.owner:self.advance()
            self.emit('bind_hand_copy',ref='source',player=self.owner,index=0,value=self.cid);self.emit('require_card',ref='source',property='csvid',value=self.cid);self.actual_cast('source');self.emit('resolve');self.finish('source');self.state()
        else:raise ValueError('unreviewed mode')
        return cut

def expand(name,csvid,declaration,params,selected,rows,oracle):
    from recipes import step
    validate_witnesses(oracle,rows);check_variants(params,selected)
    if csvid!=params['csvid']:raise ValueError('exact source CSVID required')
    cases=[]
    for v in selected:
        m,p=v.rsplit('_',1);w=Board(name,params,m,int(p),rows,oracle);cut=w.run();seq=w.steps
        if cut is not None:
            tail=seq[cut:];seq=seq[:cut]+[step('capture')]+copy.deepcopy(tail)+[step('record_state'),step('ai_roundtrip'),step('restore')]+copy.deepcopy(tail)+[step('assert_recorded_state')]
        cases.append(dict(name=f'{PREFIX}_{csvid}_{v}',card=name,fixture='empty_main',seed=9009,setup=w.setup,steps=seq,_recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],covered_clauses=oracle[name]['oracle_text'].split('\n'),untested_components=GAPS if csvid in PILOT_IDS else GAPS+FOLLOWER_GAPS)))
    return cases
