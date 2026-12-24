<script setup lang="ts">
import {computed,nextTick,onMounted,onUnmounted,reactive,ref,shallowRef,watch} from 'vue'
import {get} from '../api'
import {exportJson} from '../store'
import {idOf,initialState,flags,tabs,type Investigation,type Lead,type State} from '../investigation'
import QuestionBriefs from './QuestionBriefs.vue'
import IdentityWeave from './IdentityWeave.vue'
import GroupTides from './GroupTides.vue'
import ActionClock from './ActionClock.vue'
import RelayList from './RelayList.vue'
import RecordSearch from './RecordSearch.vue'
import './InvestigationLab.css'
import './GuidedTools.css'
import GuidedFindings from './GuidedFindings.vue'
import RhythmView from './RhythmView.vue'
import HypothesisBoard from './HypothesisBoard.vue'
const {guided=false}=defineProps<{guided?:boolean}>()
const views=guided?[...tabs.slice(0,5),'调查结论','时间与异常','Boss 假设']:tabs
const board=ref<InstanceType<typeof HypothesisBoard>>()
const emit=defineEmits<{inspect:[id:string]}>()
const data=shallowRef<Investigation>(), leads=shallowRef<Lead[]>([])
type Scope={ids:number[];subjects:string[];day:number;label:string}
const state=reactive({...initialState(),scope:null as Scope|null}),error=ref(''),notice=ref(''),reader=ref<HTMLElement>(),canvas=ref<HTMLElement>()
const index=computed(()=>new Map(data.value?.rows.map(r=>[idOf(r),r])))
const scoped=computed(()=>{
  const a=data.value!,scope=state.scope
  if(!scope)return a
  const ids=new Set(scope.ids)
  const keep=(ns:number[])=>ns.filter(id=>ids.has(id))
  const rows=a.rows.filter(r=>ids.has(idOf(r)))
  const days=a.days.map(d=>{
    const same=rows.filter(r=>r.date===d.date)
    return {...d,total:same.length,first:same.length?idOf(same[0]):0,internal:d.internal.map(keep),bridges:keep(d.bridges)}
  })
  return {...a,rows,days,groups:a.groups.map(g=>({...g,topics:g.topics.map(keep)}))}
})
function fullScope(){
  state.scope=null
  state.compare=0
  const row=data.value!.rows.find(r=>state.tab!==2||[r.sender,r.receiver].includes(state.entity))
  if(row)state.selected=idOf(row)
}
const selected=computed(()=>[state.selected,state.compare].filter(id=>index.value.has(id)).map(id=>index.value.get(id)!))
const recommendations=computed(()=>{
  const ids=new Set<number>()
  for(const p of leads.value){
    if(p.a!==state.selected&&p.b!==state.selected)continue
    const id=p.a===state.selected?p.b:p.a
    if(p.similarity>0 && id!==state.compare)ids.add(id)
    if(ids.size===4)break
  }
  return [...ids]
})
const key=()=>`${guided?'mc3-guided':'mc3-lab'}-v2:${data.value!.source}`
async function load(){
  error.value=''
  try{
    const [a,b]=await Promise.all([get<Investigation>('investigation'),get<Lead[]>('conversations',{minutes:30})])
    data.value=a; leads.value=b
    if(guided)send('ready')
  }catch(e){error.value=(e as Error).message}
}
onMounted(load)
watch(()=>state.tab,()=>{canvas.value?.scrollTo(0,0);if(!guided)notice.value=''})
watch(()=>[state.selected,state.compare],()=>reader.value?.scrollTo(0,0))
function navigate(tab:number,fromBrief=false){
  const a=data.value!
  if(tab===state.tab)return
  if(![2,3,6].includes(tab))state.scope=null
  if(fromBrief&&tab===2)state.entity='Nadia Conti'
  if(fromBrief&&tab===0){state.caseIndex=0;state.mask=0}
  state.tab=tab;state.compare=0
  if(tab===0)state.selected=a.cases[state.caseIndex].ids[0]
  if(tab===1){const p=leads.value.find(p=>p.minutes<=state.minutes);if(p){state.selected=p.a;state.compare=p.b}}
  if(tab===2)state.selected=idOf(a.rows.find(r=>[r.sender,r.receiver].includes(state.entity))!)
  if(tab===3)state.selected=a.days[0].first
  if(tab===5)state.selected=guided?[378,403,441,331][state.question]:a.briefs[state.question].points[0].ids[0]
  if(tab===6)state.selected=a.days[0].first
}
function filter(ids:number[],label:string){
  if(!ids.length)return
  Object.assign(state,{tab:4,ask:'',submitted:'',subset:[...ids],label,query:'',flag:'',signal:'',selected:ids[0],compare:0})
}
function review(id:number,value:string){
  if(value)state.reviews[id]=value
  else delete state.reviews[id]
}
function pin(id:number){const i=state.pins.indexOf(id);if(i<0)state.pins.push(id);else state.pins.splice(i,1)}
function save(){
  try{localStorage.setItem(key(),JSON.stringify({...state,boss:board.value?.choice}));notice.value='已保存到本机'}catch{notice.value='本机存储不可用，请导出引文'}
}
function restore(){
  try{
    const raw=localStorage.getItem(key());if(!raw){notice.value='尚无本机快照';return}
    const {boss,...s}=JSON.parse(raw) as State & {boss?:{candidate:string;sample:number}}
    if(!Number.isInteger(s.tab)||!views[s.tab]||!data.value?.briefs[s.question]||!Array.isArray(s.pins)||!Array.isArray(s.subset)||!s.reviews||typeof s.reviews!=='object'||!data.value?.cases[s.caseIndex]?.variants.some(v=>v.mask===s.mask)||(s.selected!==0&&!index.value.has(s.selected))||
       ![...s.pins,...s.subset,...Object.keys(s.reviews).map(Number)].every(id=>index.value.has(id))||!data.value.rows.some(r=>r.sender===s.entity||r.receiver===s.entity))throw Error()
    Object.assign(state,initialState(),s);canvas.value?.scrollTo(0,0);notice.value='已恢复快照'
    if(boss&&s.tab===7)nextTick(()=>board.value?.restoreChoice(boss))
  }catch{notice.value='快照格式异常，请重新保存'}
}
function download(context?:{scope:string;ids:number[];subjects?:string[]}){
  const item=data.value!.cases[state.caseIndex]
  const scenario=!context&&state.tab===0?{name:item.name,ids:item.ids,pairs:item.pairs.filter((_,i)=>state.mask&(1<<i)),
    result:item.variants.find(v=>v.mask===state.mask),claim:item.summary,alternative:item.alternative}:undefined
  const brief=!context&&state.tab===5?data.value!.briefs[state.question]:undefined
  const boss=!context?board.value?.choice:undefined
  const ids=new Set([...(context?.ids??boss?.ids??selected.value.map(idOf)),...(brief?.points.flatMap(p=>p.ids)??[]),...Object.keys(state.reviews).map(Number),...state.pins,...(scenario?.ids??[]),...(scenario?.result?.conflicts??[])])
  exportJson('mc3-investigation.json',{source_sha256:data.value!.source,scope:context?.scope??views[state.tab],state,scenario,brief,boss,context,
    citations:[...ids].map(i=>index.value.get(i)),exported_at:new Date().toISOString()})
}
const flagLabel=(k:string)=>flags[k]
function send(event:string,value?:unknown){
  window.parent.postMessage({type:'mc3-panel',event,value},location.origin)
}
function inspect(id:string){
  if(guided)send('evidence',id)
  else emit('inspect',id)
}
async function onCommand(event:MessageEvent){
  if(event.source!==window.parent||event.origin!==location.origin||event.data?.type!=='mc3-command'||!data.value)return
  const {tab,action,id,mask}=event.data
  if(Number.isInteger(tab)&&views[tab]){
    if(tab===0&&Number.isInteger(mask)&&data.value.cases[0].variants.some(v=>v.mask===mask)){
      Object.assign(state,{caseIndex:0,mask,selected:441,compare:0})
    }
    navigate(tab)
    const scope=event.data.scope as Scope|undefined
    if(scope&&Array.isArray(scope.ids)&&scope.ids.every(n=>index.value.has(n))){
      if(tab===4){
        filter(scope.ids,scope.label)
        if(scope.ids.length===2)state.compare=scope.ids[1]
      }else if([2,3,6].includes(tab)){
        state.scope=scope
        if(tab===2)state.entity=scope.subjects[0]
        state.selected=scope.ids[0]??0
        state.compare=0
      }
    }else if([2,3,6].includes(tab))state.scope=null
    if(tab===2&&index.value.has(id))Object.assign(state,{entity:'Nadia Conti',selected:id,compare:0})
    if(tab===4&&index.value.has(id))filter([id],'通信 #'+id)
  }
  if(action==='search')Object.assign(state,{scope:null,subset:[],label:'',signal:'',flag:'',submitted:'',query:'',ask:'',compare:0})
  if(action==='save')save()
  if(action==='restore')restore()
  if(action==='download')download(event.data.context)
  if(action==='note'&&state.tab===7)navigate(4)
  await nextTick()
  if(action==='note')reader.value?.querySelector('textarea')?.focus()
  if(action==='search')canvas.value?.querySelector<HTMLInputElement>('[aria-label="检索证据"]')?.focus()
  if(tab===2)canvas.value?.querySelector('.time-row[aria-pressed=true]')?.scrollIntoView({block:'nearest'})
  send('updated',{tab:state.tab,notice:notice.value})
  notice.value=''
}
if(guided){
  watch(()=>[state.tab,state.caseIndex,state.mask],()=>{
    if(state.tab===0&&state.caseIndex===0)send('mapping',state.mask)
  })
  onMounted(()=>window.addEventListener('message',onCommand))
  onUnmounted(()=>window.removeEventListener('message',onCommand))
  watch(()=>state.tab,tab=>send('view',tab))
}
</script>
<template>
  <section class="mc3-lab" :class="{'guided-lab':guided}" :aria-label="guided?views[state.tab]:'调查实验室'">
    <div v-if="error" role="alert">{{error}} <button @click="load">重新加载实验室</button></div>
    <div v-else-if="!data" role="status">正在读取通信与对照实验…</div>
    <template v-else>
      <div v-if="!guided" class="lab-top lab-row"><button v-for="(title,i) in tabs" :key="title" :aria-pressed="state.tab===i" @click="navigate(i)">{{title}}</button>
        <span role="status">{{notice}}</span><button @click="save">保存快照</button><button @click="restore">恢复</button><button class="primary-action" @click="download()">导出引文</button></div>
      <HypothesisBoard v-if="guided&&state.tab===7" ref="board"/>
      <div v-else class="lab-body"><div class="lab-main" ref="canvas">
        <div class="lab-row scope-info" v-if="state.scope&&[2,3,6].includes(state.tab)">
          <b>{{state.scope.label}}</b><span>截至 10.{{String(state.scope.day).padStart(2,'0')}} · {{scoped.rows.length}} 条</span>
          <button @click="fullScope">查看全量</button>
        </div>
        <IdentityWeave v-if="state.tab===0" v-bind="{data,state,index}"/>
        <RelayList v-else-if="state.tab===1" v-bind="{data,state,index,leads}"/>
        <ActionClock v-else-if="state.tab===2" :data="scoped" v-bind="{state,index}"/>
        <GroupTides v-else-if="state.tab===3" :data="scoped" :partial="!!state.scope" v-bind="{state,index}" @filter="filter"/>
        <RhythmView v-else-if="guided&&state.tab===6" :key="state.scope?.ids.join()||'full'" :data="scoped" :partial="!!state.scope" v-bind="{state,index}" @filter="filter"/>
        <GuidedFindings v-else-if="guided&&state.tab===5" v-bind="{data,state,index}" @navigate="navigate" @filter="filter"/>
        <QuestionBriefs v-else-if="state.tab===5" v-bind="{data,state,index}" @navigate="navigate($event,true)"/>
        <RecordSearch v-else v-bind="{data,state,index}"/>
      </div>
      <aside ref="reader">
        <div class="lab-row"><h3>原文对读</h3><button v-if="state.compare" @click="state.compare=0">关闭对照</button></div>
        <p v-if="!selected.length">调整检索条件后可继续对读。</p>
        <article v-for="r in selected" :key="r.id">
          <div class="lab-row"><button @click="inspect(r.id)">#{{idOf(r)}} ↗</button><span>{{r.timestamp.slice(0,16)}}</span><button :aria-pressed="state.pins.includes(idOf(r))" @click="pin(idOf(r))">{{state.pins.includes(idOf(r))?'已收藏':'收藏'}}</button></div>
          <b>{{r.sender}} → {{r.receiver}}</b><p lang="en">{{r.content}}</p>
          <div class="warning" v-if="r.flags.length">{{r.flags.map(flagLabel).join(' · ')}} <button v-for="copy in r.copies" :key="copy" @click="state.selected=idOf(r);state.compare=Number(copy.split('_').at(-1))">对读 #{{copy.split('_').at(-1)}}</button></div>
          <div class="lab-row clues"><span v-for="s in r.signals" :key="s.label" :title="s.quote">{{s.label}}</span><span v-for="p in r.permits" :key="p">{{p}}</span></div>
          <div class="lab-row"><select :aria-label="`复核 #${idOf(r)}`" :value="state.reviews[idOf(r)]||''" @change="review(idOf(r),($event.target as HTMLSelectElement).value)"><option value="">原文待复核</option><option>支持</option><option>反例</option><option>待补证</option><option>提取有误</option></select></div>
          <details><summary>自动提取与证据目标</summary>
            <p v-if="r.signals.length">{{r.signals.map(s=>`${s.label}：${s.quote}`).join(' · ')}}</p><p>{{[...r.places,...r.objects,...r.relatives].join(' · ')}}</p>
            <p v-for="(t,i) in r.times" :key="i">{{t.quote}} → {{t.day||'日期待核'}} {{t.clock}}</p>
            <button v-for="id in r.evidence_ids" :key="id" @click="inspect(id)">{{id}} ↗</button>
          </details>
        </article>
        <div class="lab-row" v-if="recommendations.length"><b>邻近线索</b><button v-for="id in recommendations" :key="id" :title="index.get(id)!.content" @click="state.compare=id">#{{id}}</button></div>
        <div class="lab-row"><h3>调查笔记</h3><button v-if="state.pins.length" @click="filter(state.pins,'收藏记录')">查看收藏 {{state.pins.length}}</button></div>
        <textarea aria-label="调查笔记" v-model="state.note" placeholder="记录发现、反例和待核问题…" rows="3" maxlength="5000"/>
      </aside></div>
    </template>
  </section>
</template>
