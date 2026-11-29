"""Actual paid land conversions: native choices, mana, landwalk and typed spells."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import card,step,cost_from_oracle,COLORS
from counter_condition_recurrence_recipes import exact
FAMILY='permanent_land_type_receipts'
PROFILE=Path(__file__).with_name('data')/'permanent_land_type_receipts_wave9_profiles.json'
TERRAIN,ILLUSIONIST,REALM,SONG,MOON=184,10152,13036,14485,16130
SCENES={TERRAIN:'forest_mana_walk',ILLUSIONIST:'forest_tap_expiry',REALM:'added_forest_mana_walk',SONG:'forest_permanent_mana_walk',MOON:'colorless_land_spell'}
MODES={cid:(scene,)for cid,scene in SCENES.items()}
CONTROL_VARIANTS={cid:tuple(f'{scene}_{p}'for p in((1,)if cid==SONG else(0,)if cid==MOON else(0,1)))for cid,scene in SCENES.items()}
WITNESSES=frozenset(('Bog Wraith', 'Bonesplitter', 'Boomerang', 'Counterspell', 'Darksteel Citadel', 'Fog', 'Forest', 'Giant Growth', 'Goblin Mountaineer', 'Grizzly Bears', 'Island', 'Jace Beleren', 'Mountain', 'Murder', 'Naturalize', 'Phyrexian Hulk', 'Plains', 'Prodigal Pyromancer', 'Rain of Tears', 'River Bear', 'Shanodin Dryads', 'Shatter', 'Squire', 'Swamp', 'Twiddle', 'Zodiac Rooster'))
ZERO=[0]*6;ZONE={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
GAPS=(
 'Sparse diagnostic controls only; whole Oracle pinned. Remaining five choices/negative budgets/typed recipients/target loss/source removal/late own lands/countering/replay are preserved full-pilot intentions, not silently accepted coverage.',
 'No direct basic-land subtype or is_land/is_creature/is_basic getter is supported. Actual intrinsic mana and native Forestwalk blocker legality qualify the chosen/absent Forest type; Moon additionally uses actual Rain of Tears source-specific TYPE_LAND admission and paid resolution. Generic can_target_creature and guessed aliases are never used.',
 'Physical converted recipient is tracked by its live ref and aggregate zones. EVENT_CHANGE_TYPE may change current-CSVID; no original-CSVID or physical-name assertion is made for that recipient in any zone. Raw0/0 of a land is not claimed as printed power/toughness.',
 'Native color versus direct dialog choices are exact. Terrain resolves dialog2 Forest; Illusionist/Realm choose native green3. Hosted AI mirrors are real actions, never unoffered forced inputs or AI strategy expectations.',
 'Fog is a real paid untargeted green spend. In Illusionist control it resolves on the opposing active turn, preventing that combat damage while Forestwalk still independently forbids a block. In other green controls the actual next-turn transition expires Fog before the landwalk combat. No fake turn/type/tap/history/counter setter.',
 'Mana is activated through the actual current native recipient callback. The ordinary bridge immediate-mana contract is tested with real tap, stack0, exact pool and actual spending; no fabricated activation finalization or granted-provider path.',
 'Source-changing/permanent restoration, exact nonland type removal and original ability loss are preserved for the calibrated full matrix. Current Moon control demonstrates real land-spell eligibility plus colorless mana; it does not infer every lost keyword/type from a generic probe.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal conversion required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=SCENES[csvid])
def variants(shape):return list(CONTROL_VARIANTS[shape['csvid']])
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('reviewed distinct variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for name,pin in pins.items():
            if not exact(oracle.get(name),pin['oracle'])or not exact(rows.get(name),pin['registry']):raise ValueError('Oracle/registry drift:'+name)
            if oracle[name]['layout']!='normal'or rows[name]['kind']!='card'or rows[name]['handler']in(None,'NULL','0'):raise ValueError('normal implemented witness required')
            if group=='sources'and rows[name]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source required')
    out=[]
    for variant in chosen:
        mode,p=variant.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        out.append(dict(name=f'PermanentLandTypeReceiptsRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9024,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS)if variant in CONTROL_VARIANTS[csvid]else list(MATRIX_GAPS))))
    return out
class Board:
    def __init__(self,row,owner,mode,rows,oracle):
        self.id,self.name,self.owner,self.foe,self.mode=row['csvid'],row['name'],owner,1-owner,mode
        self.rows,self.oracle=rows,oracle;self.setup=[];self.steps=[];self.objects={};self.tapped={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.marks={};self.active=owner;self.converted=False;self.fog=False
        self.add('source',self.name,owner,'hand');self.add('land','Prodigal Pyromancer'if self.id in(SONG,MOON)else'Mountain',owner)
        self.add('blocker','Grizzly Bears',owner);self.add('walker','Shanodin Dryads',self.foe)
        self.add('spend','Bonesplitter'if self.id==MOON else'Fog',owner,'hand')
        if self.id==MOON:self.add('land_spell','Rain of Tears',owner,'hand')
        for p in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest')):self.add(f'library{p}_{i}',n,p,'library')
    def add(self,ref,name,p,zone='battlefield'):
        self.setup.append(card(name,ref,p,zone));self.objects[ref]=dict(name=name,player=p,zone=zone);self.tapped[ref]=False
    def emit(self,op,ref='',other='',prop='',**kw):
        if type(kw.get('zone'))is int:kw['zone']=next(n for n,z in ZONE.items()if z==kw['zone'])
        if ref:kw['ref']=ref
        if other:kw['other']=other
        if prop:kw['property']=prop
        self.steps.append(step(op,**kw))
    def pool(self,p,fee=None,*,fund=False):
        if fee is None:fee=self.mana[p]
        for color,n in enumerate(fee):self.emit('set_mana'if fund else'assert_mana',player=p,color=color,value=n)
        if fund:self.mana[p]=list(fee);self.emit('refresh')
    def choices(self):self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
    def settle(self):self.emit('resolve');self.emit('refresh');self.choices();self.emit('assert_stack',value=0)
    def state(self):
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for zone,z in ZONE.items():
                items=[(r,o)for r,o in self.objects.items()if o['player']==p and o['zone']==zone]
                self.emit('assert_zone',player=p,zone=z,value=len(items))
                counts=Counter(o['name']for r,o in items if r!='land')
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=c)
        for r,o in self.objects.items():
            if o['zone']!='battlefield':continue
            self.emit('require_card',r,prop='in_play',value=1);self.emit('assert_card',r,prop='tapped',value=int(self.tapped[r]))
            if r=='land'and self.converted:
                if self.id in(SONG,MOON):self.emit('assert_card',r,prop='color',value=0)
                continue
            if'Creature'in self.oracle[o['name']]['type_line']:
                for prop in('power','toughness'):self.emit('assert_card',r,prop=prop,value=int(self.oracle[o['name']][prop]))
    def go(self,p):
        assert p==1-self.active and self.mana==[ZERO,ZERO]
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0);self.emit('turn',player=p,value=0);self.active=p;self.fog=False;self.marks.clear()
        if self.id==ILLUSIONIST:self.converted=False
        for r,o in self.objects.items():
            if o['zone']=='battlefield'and o['player']==p:self.tapped[r]=False
    def cast_source(self):
        p=self.owner;self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True)
        if self.id in(TERRAIN,SONG,MOON):self.emit('choose_target','land',player=p)
        self.emit('cast','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
        if self.id==TERRAIN:self.emit('choose_dialog',player=p,value=2)
        if self.id==REALM:self.emit('choose_color',player=p,value=COLORS['G'])
        self.settle();self.objects['source']['zone']='battlefield'
        if self.id!=ILLUSIONIST:self.converted=True
        self.state()
    def convert_tap(self):
        p=self.owner;self.emit('require_can_activate','source',value=1);self.emit('choose_target','land',player=p);self.emit('activate','source',value=1);self.tapped['source']=True;self.choices();self.emit('assert_stack',value=1);self.emit('require_card','source',prop='tapped',value=1)
        self.emit('choose_color',player=p,value=COLORS['G']);self.settle();self.converted=True;self.state()
    def tap_mana(self,color):
        p=self.owner;self.emit('require_can_activate','land',value=1)
        if self.id==REALM:self.emit('choose_color',player=p,value=color)
        self.emit('activate','land',value=1);self.tapped['land']=True;self.mana[p][color]+=1;self.choices();self.emit('assert_stack',value=0);self.state()
    def spend_actual(self):
        p=self.owner;self.emit('cast','spend',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects['spend']['zone']='battlefield'if self.id==MOON else'graveyard';self.fog=self.id!=MOON;self.state()
    def walk_combat(self):
        assert self.active==self.foe
        self.emit('begin_attackers');self.emit('attack','walker',value=1);self.tapped['walker']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        legal=self.id==MOON;self.emit('block','blocker',other='walker',value=int(legal));self.emit('advance_combat');self.choices();self.emit('assert_card','walker',prop='blocked',value=int(legal));self.emit('combat_damage');self.emit('resolve');self.choices()
        if not self.fog:
            if legal:self.objects['walker']['zone']='graveyard';self.marks['blocker']=1
            else:self.life[self.owner]-=1
        self.emit('assert_card','blocker',prop='damage',value=self.marks.get('blocker',0));self.emit('end_combat');self.state()
    def typed_land_spell(self):
        p=self.owner;self.pool(p,cost_from_oracle(self.oracle['Rain of Tears']),fund=True)
        # Exact source-specific TYPE_LAND guard with no other land in play;
        # only after actual admission do we plan the real legal target.
        self.emit('require_can_cast','land_spell',value=1);self.emit('choose_target','land',player=p);self.emit('cast','land_spell',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects['land_spell']['zone']='graveyard';self.objects['land']['zone']='graveyard';self.objects['source']['zone']='graveyard';self.converted=False;self.state()
    def run(self):
        p=self.owner;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for q in(0,1):self.pool(q,ZERO,fund=True)
        self.state();self.go(self.foe);self.go(p);self.cast_source()
        if self.id==ILLUSIONIST:
            self.go(self.foe);self.go(p);self.go(self.foe);self.convert_tap()
        self.tap_mana(0 if self.id==MOON else COLORS['G']);self.spend_actual()
        if self.active==p:self.go(self.foe)
        self.walk_combat()
        if self.id in(ILLUSIONIST,MOON):
            self.go(p);self.state()
            if self.id==ILLUSIONIST:self.tap_mana(COLORS['R'])
            else:self.typed_land_spell()

# Qualified controls use their original class and unchanged operation sequence.
from copy import deepcopy
ControlBoard=Board
COMMON_MATRIX=('countered','short_cast','source_removed','recipient_leaves','replay')
TYPE_MODES=('type_swamp','type_island','type_mountain','type_plains')
EXTRA_MATRIX={TERRAIN:(*TYPE_MODES,'foreign_controller','target_lost','artifact_land'),
 ILLUSIONIST:(*TYPE_MODES,'foreign_only','tapped_source','sick_source','target_lost'),
 REALM:(*TYPE_MODES,'foreign_only','original_mana','later_land'),
 SONG:('foreign_controller','target_lost','artifact_loss','noncreature','layer_pump'),
 MOON:('foreign_controller','target_lost','artifact_loss','noncreature','planeswalker')}
MODES={cid:(SCENES[cid],*COMMON_MATRIX,*EXTRA_MATRIX[cid])for cid in SCENES}
def variants(shape):
    cid=shape['csvid'];old=list(CONTROL_VARIANTS[cid]);mirrors=[f'{SCENES[cid]}_{p}'for p in(0,1)if f'{SCENES[cid]}_{p}'not in old]
    return old+mirrors+[f'{mode}_{p}'for mode in MODES[cid][1:]for p in(0,1)]
MATRIX_GAPS=(
 'No named basic-land subtype/is_land/is_creature/is_basic getter. Real intrinsic mana/spend, native landwalk and exact native typed-spell admission/actions qualify effects. No generic can_target_creature claim or artificial type/ability/history/tap setter.',
 'Converted recipient remains its physical ref; current-CSVID is not its physical identity. Aggregate zones are strict, recipient CSVID multiplicity omitted while its live/current internal type can change. Actual Aura removal/restoration and independent old ability/color/temporaries are tested.',
 'Every actual color/direct-dialog path is native. AI choices are explicit only where actually offered in the qualified callback; no optional AI policy is a game expectation. Static keyword witnesses use pinned native flags and printed stats.',
 'Raw require_can_cast is used only for isolated exact Rain of Tears/Shatter/Aura typed-target admission with real caster/phase/funding, followed by actual legal cast when relevant. It is not a complete generic casting/global-legality claim.',
 'Realmwright added types must retain original mana and include real later land plays, then cease with source. Generic mana production alone is not proof of subtype; the existing Realm2 Forestwalk review remains literal and gameplay tests preserve every chosen-type Oracle expectation.',
 'Planeswalker target is an actually paid Jace Beleren, isolated from other eligible Aura recipients before admission. Converting it to a land does not claim destruction of its physical loyalty counters or observe guessed card-type aliases. Real mana/land-spell effects remain strict.',
 'Five landwalk conditions are independently observed with native witnesses. Combat wrappers finish declarations/damage inline; no fictional response inside selection. Replay restores actual snapshot/refs and repeats paid casting/choice/mana; its scope does not imply unexecuted tails after a fatal Oracle guard.')
class Board(ControlBoard):
    def __init__(self,*args):
        super().__init__(*args);self.matrix=self.mode!=SCENES[self.id];self.boost=0
        if not self.matrix:return
        p,q,m=self.owner,self.foe,self.mode
        self.chosen={'type_swamp':'B','type_island':'U','type_mountain':'R','type_plains':'W'}.get(m,'G')
        walker={'B':'Bog Wraith','U':'River Bear','G':'Shanodin Dryads','R':'Goblin Mountaineer','W':'Zodiac Rooster'}[self.chosen]
        self.replace('walker',name=walker);self.replace('spend',name='Bonesplitter')
        if m=='countered':self.add('counter','Counterspell',q,'hand')
        if m=='source_removed':self.add('removal','Murder'if self.id in(ILLUSIONIST,REALM)else'Naturalize',p,'hand')
        if m in('recipient_leaves','target_lost'):self.add('bounce','Boomerang',p,'hand')
        if m in('tapped_source','original_mana'):self.add('twiddle','Twiddle',p,'hand')
        if m=='original_mana':self.add('spend2','Bonesplitter',p,'hand')
        if m=='later_land':self.add('late','Island',p,'hand');self.add('bounce','Boomerang',p,'hand')
        if m in('foreign_controller','foreign_only'):
            self.replace('land',player=q);self.replace('walker',player=p);self.replace('blocker',player=q)
            if m=='foreign_controller':self.replace('spend',player=q)
        if m=='artifact_land':self.replace('land',name='Darksteel Citadel');self.add('artifact_spell','Shatter',p,'hand')
        if m=='artifact_loss':self.replace('land',name='Phyrexian Hulk');self.add('artifact_spell','Shatter',p,'hand')
        if m=='noncreature':self.replace('walker',name='Squire')
        if m=='layer_pump':self.add('growth','Giant Growth',p,'hand');self.add('removal','Naturalize',p,'hand')
        if m=='planeswalker':
            self.replace('land',name='Jace Beleren',zone='hand')
            for r in('blocker','walker'):
                del self.objects[r];del self.tapped[r];self.setup=[x for x in self.setup if x['ref']!=r]
    def replace(self,r,**changes):
        self.objects[r].update(changes)
        self.setup=[dict(x,**changes)if x['ref']==r else x for x in self.setup]
    def state(self):
        if not self.matrix:return super().state()
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for zone,z in ZONE.items():
                items=[(r,o)for r,o in self.objects.items()if o['player']==p and o['zone']==zone]
                self.emit('assert_zone',player=p,zone=z,value=len(items))
                for n,c in sorted(Counter(o['name']for r,o in items if r!='land').items()):self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=c)
        for r,o in self.objects.items():
            if o['zone']!='battlefield':continue
            self.emit('require_card',r,prop='in_play',value=1);self.emit('assert_card',r,prop='tapped',value=int(self.tapped[r]))
            if r=='land'and self.converted:
                if self.id in(SONG,MOON):self.emit('assert_card',r,prop='color',value=0)
                continue
            if'Creature'in self.oracle[o['name']]['type_line']:
                for prop in('power','toughness'):self.emit('assert_card',r,prop=prop,value=int(self.oracle[o['name']][prop])+(self.boost if r=='land'else 0))
    def go(self,p):
        super().go(p);self.boost=0
    def prepare_matrix(self):
        p=self.owner;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for q in(0,1):self.pool(q,ZERO,fund=True)
        self.state();self.go(self.foe);self.go(p)
    def pending_matrix(self,ref,target=None,*,response=False,fund=True):
        p=self.objects[ref]['player']
        if fund:self.pool(p,cost_from_oracle(self.oracle[self.objects[ref]['name']]),fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else'cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(p)
    def cast_matrix(self,ref,target=None):
        self.pending_matrix(ref,target);self.settle();self.objects[ref]['zone']='graveyard'
    def create_source(self):
        if self.mode=='planeswalker':
            self.pending_matrix('land');self.settle();self.objects['land']['zone']='battlefield';self.state()
            self.pool(self.owner,cost_from_oracle(self.oracle[self.name]),fund=True);self.emit('require_can_cast','source',value=1)
        target='land'if self.id in(TERRAIN,SONG,MOON)else None
        self.pending_matrix('source',target)
        if self.id==TERRAIN:self.emit('choose_dialog',player=self.owner,value={'B':0,'U':1,'G':2,'R':3,'W':4}[self.chosen])
        if self.id==REALM:self.emit('choose_color',player=self.owner,value=COLORS[self.chosen])
        self.settle();self.objects['source']['zone']='battlefield';self.converted=self.id!=ILLUSIONIST and not(self.id==REALM and self.mode=='foreign_only');self.state()
        if self.id==ILLUSIONIST and self.mode!='sick_source':self.go(self.foe);self.go(self.owner)
    def convert_matrix(self):
        p=self.owner;self.emit('require_can_activate','source',value=1);self.emit('choose_target','land',player=p);self.emit('activate','source',value=1);self.tapped['source']=True;self.choices();self.emit('assert_stack',value=1);self.emit('require_card','source',prop='tapped',value=1)
        self.emit('choose_color',player=p,value=COLORS[self.chosen]);self.settle();self.converted=True;self.state()
    def tap_ref(self,ref,color):
        p=self.objects[ref]['player'];self.emit('require_can_activate',ref,value=1)
        if self.id==REALM and self.objects['source']['zone']=='battlefield'and self.chosen!='R':self.emit('choose_color',player=p,value=color)
        self.emit('activate',ref,value=1);self.tapped[ref]=True;self.mana[p][color]+=1;self.choices();self.emit('assert_stack',value=0);self.state()
    def spend_ref(self,ref='spend'):
        p=self.objects[ref]['player']
        # Native human generic charging asks which real floating colored unit
        # pays the fee. No source tap, mana refill or artificial payment occurs.
        if p==0 and self.mana[p][0]==0 and sum(self.mana[p][1:])==1:
            color=next(c for c in range(1,6)if self.mana[p][c])
            self.emit('choose_mana',player=p,color=color)
        self.emit('cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects[ref]['zone']='battlefield';self.state()
    def replay_matrix(self,action):
        self.emit('capture');self.emit('record_state');saved=deepcopy({k:v for k,v in self.__dict__.items()if k not in('setup','steps','rows','oracle')})
        action();self.emit('restore');self.emit('assert_recorded_state');self.__dict__.update(deepcopy(saved));action()
    def walk_matrix(self,*,legal=False,ordinary=False):
        a=self.objects['walker']['player'];self.emit('begin_attackers');self.emit('attack','walker',value=1);self.tapped['walker']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        if ordinary:self.emit('block','land',other='walker',value=0)
        self.emit('block','blocker',other='walker',value=int(legal));self.emit('advance_combat');self.choices();self.emit('assert_card','walker',prop='blocked',value=int(legal));self.emit('combat_damage');self.emit('resolve');self.choices()
        power=int(self.oracle[self.objects['walker']['name']]['power']);tough=int(self.oracle[self.objects['walker']['name']]['toughness'])
        if legal:
            if tough<=2:self.objects['walker']['zone']='graveyard'
            if power>=2:self.objects['blocker']['zone']='graveyard'
            else:self.marks['blocker']=power;self.emit('assert_card','blocker',prop='damage',value=power)
        else:self.life[1-a]-=power
        self.emit('end_combat');self.state()
    def generic_effect(self):
        self.create_source()
        if self.id==ILLUSIONIST:self.convert_matrix()
        self.tap_ref('land',0 if self.id==MOON else COLORS[self.chosen]);self.spend_ref()
    def run(self):
        if not self.matrix:return super().run()
        p,m=self.owner,self.mode;self.prepare_matrix()
        if m=='short_cast':
            fee=cost_from_oracle(self.oracle[self.name]);fee[COLORS['G']if self.id==SONG else COLORS['U']]-=1;self.pool(p,fee,fund=True);self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':
            self.pending_matrix('source','land'if self.id in(TERRAIN,SONG,MOON)else None);self.emit('announce_spell','source');self.pending_matrix('counter',response=True);self.emit('resolve_response');self.emit('refresh');self.choices();self.objects['source']['zone']='graveyard';self.objects['counter']['zone']='graveyard';self.state();return
        if m=='replay':self.replay_matrix(self.generic_effect);return
        if m=='layer_pump':self.cast_matrix('growth','land');self.boost=3;self.state()
        if m=='artifact_loss':
            self.pool(p,cost_from_oracle(self.oracle['Shatter']),fund=True);self.emit('require_can_cast','artifact_spell',value=1);self.pool(p,ZERO,fund=True)
        if m=='target_lost'and self.id in(TERRAIN,SONG,MOON):
            self.pending_matrix('source','land');self.emit('announce_spell','source');self.pending_matrix('bounce','land',response=True);self.emit('resolve_response');self.emit('refresh');self.choices();self.objects['source']['zone']='graveyard';self.objects['bounce']['zone']='graveyard';self.objects['land']['zone']='hand';self.state();return
        self.create_source()
        if m=='foreign_only':
            if self.id==ILLUSIONIST:self.emit('can_activate','source',value=0);self.state()
            else:self.walk_matrix(legal=True)
            return
        if m in('tapped_source','sick_source'):
            if m=='tapped_source':self.pending_matrix('twiddle','source');self.emit('choose_dialog',player=p,value=0);self.settle();self.objects['twiddle']['zone']='graveyard';self.tapped['source']=True
            self.emit('can_activate','source',value=0);self.state();return
        if m=='target_lost':
            if self.id==ILLUSIONIST:
                self.emit('require_can_activate','source',value=1);self.emit('choose_target','land',player=p);self.emit('activate','source',value=1);self.tapped['source']=True;self.choices();self.emit('assert_stack',value=1)
                self.pool(p,cost_from_oracle(self.oracle['Boomerang']),fund=True);self.emit('choose_target','land',player=p);self.emit('cast','bounce',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.settle()
                self.objects['bounce']['zone']='graveyard';self.objects['land']['zone']='hand';self.state();return
        if self.id==ILLUSIONIST:
            if m.startswith('type_'):self.go(self.foe)
            self.convert_matrix()
        if m=='recipient_leaves':
            self.cast_matrix('bounce','land');self.objects['land']['zone']='hand';self.converted=False
            if self.id in(TERRAIN,SONG,MOON):self.objects['source']['zone']='graveyard'
            self.state();return
        if m=='artifact_loss':self.pool(p,cost_from_oracle(self.oracle['Shatter']),fund=True);self.emit('can_cast','artifact_spell',value=0);self.state();return
        if m in('source_removed','layer_pump'):
            self.cast_matrix('removal','source');self.objects['source']['zone']='graveyard'
            if self.id!=ILLUSIONIST:self.converted=False
            self.state()
            if self.id in(SONG,MOON):
                self.emit('assert_card','land',prop='color',value=16);self.emit('require_can_activate','land',value=1);self.emit('choose_player',player=p,value=self.foe);self.emit('activate','land',value=1);self.tapped['land']=True;self.choices();self.emit('assert_stack',value=1);self.settle();self.life[self.foe]-=1;self.state()
                if m=='layer_pump':self.go(self.foe);self.state()
            else:
                self.tap_ref('land',COLORS[self.chosen]if self.id==ILLUSIONIST else COLORS['R']);self.spend_ref()
                if self.id==ILLUSIONIST:self.go(self.foe);self.go(p);self.tap_ref('land',COLORS['R'])
            return
        if m=='later_land':
            self.emit('play_land','late',value=1);self.objects['late']['zone']='battlefield';self.tapped['late']=False;self.state();self.tap_ref('late',COLORS['G']);self.spend_ref();self.cast_matrix('bounce','land');self.objects['land']['zone']='hand';self.state();self.go(self.foe);self.walk_matrix();return
        if m=='original_mana':
            self.tap_ref('land',COLORS['R']);self.spend_ref();self.pending_matrix('twiddle','land');self.emit('choose_dialog',player=p,value=1);self.settle();self.objects['twiddle']['zone']='graveyard';self.tapped['land']=False;self.state();self.tap_ref('land',COLORS['G']);self.spend_ref('spend2');return
        if m=='artifact_land':
            self.pool(p,cost_from_oracle(self.oracle['Shatter']),fund=True);self.emit('require_can_cast','artifact_spell',value=1);self.pending_matrix('artifact_spell','land',fund=False);self.settle();self.objects['artifact_spell']['zone']='graveyard';self.objects['land']['zone']='graveyard';self.objects['source']['zone']='graveyard';self.converted=False;self.state();return
        if m=='noncreature':
            self.emit('begin_attackers');self.emit('attack','land',value=0);self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.choices();self.emit('end_combat');self.go(self.foe);self.walk_matrix(legal=True,ordinary=True);return
        if m=='foreign_controller':self.go(self.foe)
        self.tap_ref('land',0 if self.id==MOON else COLORS[self.chosen]);self.spend_ref()
        if m=='planeswalker':self.typed_land_spell();return
        attacker=self.objects['walker']['player']
        if self.active!=attacker:self.go(attacker)
        self.walk_matrix(legal=self.id==MOON)
        if self.id==ILLUSIONIST:self.go(p);self.state();self.tap_ref('land',COLORS['R'])

# Convincing Mirage uses the exact pinned Phantasmal Terrain callback. The
# private behavior key selects that grammar; setup/name/cost/Oracle/manifest
# continue to use the actual10400 registry record, never a native card rewrite.
MIRAGE=10400
SCENES[MIRAGE]=SCENES[TERRAIN]
CONTROL_VARIANTS[MIRAGE]=tuple(f'{SCENES[MIRAGE]}_{p}'for p in(0,1))
MODES[MIRAGE]=MODES[TERRAIN]
EXTRA_MATRIX[MIRAGE]=EXTRA_MATRIX[TERRAIN]
PriorBoard=Board
class Board(PriorBoard):
    def __init__(self,row,owner,mode,rows,oracle):
        physical=row['csvid']
        if physical==MIRAGE:
            assert row['name']=='Convincing Mirage'and row['handler']==rows['Phantasmal Terrain']['handler']
            super().__init__(dict(row,csvid=TERRAIN),owner,mode,rows,oracle)
        else:super().__init__(row,owner,mode,rows,oracle)
        self.physical_csvid=physical
