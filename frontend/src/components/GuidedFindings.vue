<script setup lang="ts">
import {computed} from 'vue'
import type {LabProps} from '../investigation'
const {data,state,index}=defineProps<LabProps>()
const emit=defineEmits<{navigate:[tab:number],filter:[ids:number[],label:string]}>()
const questions=['通信节律','群体协作','化名线索','Nadia 的行动']
const headings=['14 天中，The Lookout 有 13 天最先发报','四个群体内部有 464 条通信，跨群有 120 条','两组化名假设能接上货箱照片的三处断点','销毁文件的要求和双倍报酬，值得继续追查']
const sections=[
 ['唯一例外发生在 10 月 6 日','前后两周的变化','谁在安排 The Intern 的调查任务？'],
 ['安保与设备运输','保护行动与许可','会面协调和环境议题','Nadia 与 Liam 的联系发生变化'],
 ['货箱照片如何转手','Boss 的候选随分析条件变化','会面与财务线索指向同一个人','船舶协作也会产生相似记录'],
 ['港口与议会收到的消息','报酬、巡逻与工程异议','转移设备和最后审批','两种许可需要分开核对']
]
const links=['时间与异常','群体与主题','身份编织','行动双时轴']
const tools=[6,3,0,2]
const brief=computed(()=>data.briefs[state.question])
const first=data.days.map(d=>index.get(d.first)!)
const minute=(s:string)=>Number(s.slice(11,13))*60+Number(s.slice(14,16))
const y=(s:string)=>134-(minute(s)-480)*1.18
const line=first.map((r,i)=>(i?'L':'M')+(i*60+65)+' '+y(r.timestamp)).join(' ')
const eachGroup=data.groups.map(g=>g.topics.flat())
const peak=Math.max(...eachGroup.map(ids=>ids.length))
const example=data.cases[0]
const actions=[[331,334],[529,535],[795,847],[943]]
function read(id:number,compare=0){state.selected=id;state.compare=compare}
function choose(i:number){
  state.question=i
  read([378,403,441,331][i],i===3?334:0)
}
</script>
<template>
  <section class="conclusion">
    <div class="question-switch">
      <button v-for="(q,i) in questions" :key="q" :aria-pressed="state.question===i" @click="choose(i)">Q{{i+1}}　{{q}}</button>
    </div>
    <div class="finding-head">
      <h2>{{headings[state.question]}}</h2>
      <button @click="emit('navigate',tools[state.question])">{{links[state.question]}} ↗</button>
    </div>
    <div class="finding-plot">
      <template v-if="state.question===0">
        <svg viewBox="0 0 890 186" aria-label="十月每日首报时刻" class="first-plot">
          <g v-for="m in [0,30,60,90]" :key="m">
            <path :d="'M56 '+(134-m*1.18)+'h815'" stroke="#344054" stroke-dasharray="3 4"/>
            <text :y="138-m*1.18" x="0">0{{m>=60?9:8}}:{{m%60?'30':'00'}}</text>
          </g>
          <path :d="line" stroke="#8fdacf" fill="none" stroke-width="1.6"/>
          <g v-for="(r,i) in first" :key="r.id" :transform="'translate('+(65+i*60)+' 0)'" class="stamp" tabindex="0" role="button"
            :aria-label="r.date+' '+r.sender+' '+r.timestamp.slice(11,16)" @click="read(data.days[i].first)" @keydown.enter="read(data.days[i].first)" @keydown.space.prevent="read(data.days[i].first)">
            <title>{{r.sender}} → {{r.receiver}} · #{{data.days[i].first}}</title>
            <rect x="-25" width="50" height="185" :fill="state.selected===data.days[i].first?'#ffdb9411':'transparent'"/>
            <circle :cy="y(r.timestamp)" r="5" :fill="r.sender==='The Lookout'?'#93e1d6':'#ffdb94'"/>
            <text text-anchor="middle" :y="y(r.timestamp)-14" :class="{gold:r.sender!=='The Lookout'}">{{r.timestamp.slice(11,16)}}</text>
            <text text-anchor="middle" y="169" :class="{gold:state.selected===data.days[i].first}">{{r.date.slice(5).replace('-','.')}}</text>
          </g>
        </svg>
      </template>
      <template v-else-if="state.question===1">
        <button v-for="(ids,i) in eachGroup" :key="i" class="bar-line" @click="emit('filter',ids,data.groups[i].names[0]+' 群内通信')">
          <span>{{data.groups[i].names[0]}}</span><i :style="{width:ids.length/peak*100+'%'}"></i><b>{{ids.length}} 条</b>
        </button>
        <button class="bar-line cross" @click="emit('filter',data.days.flatMap(d=>d.bridges),'跨群通信')"><span>跨群通信</span><i :style="{width:data.days.flatMap(d=>d.bridges).length/peak*100+'%'}"></i><b>{{data.days.flatMap(d=>d.bridges).length}} 条</b></button>
      </template>
      <template v-else-if="state.question===2">
        <button v-for="v in example.variants" :key="v.mask" class="bar-line variants" :aria-pressed="state.caseIndex===0&&v.mask===state.mask"
          @click="state.caseIndex=0;state.mask=v.mask;read(441,442)">
          <span>{{example.pairs.filter((_,i)=>v.mask & (1<<i)).map(p=>p.join(' ↔ ')).join(' ＋ ')||'原始署名'}}</span>
          <span class="segments"><i v-for="(on,i) in v.links" :key="i" :class="{on}">{{on?'接通':'断开'}}</i></span>
          <b>{{v.connected}} / {{v.links.length}}</b>
        </button>
      </template>
      <div v-else class="action-days">
        <button v-for="(ids,i) in actions" :key="i" :aria-pressed="ids.includes(state.selected)" @click="read(ids[0],ids[1])">
          <time>{{index.get(ids[0])!.date.slice(5).replace('-','.')}}</time><i></i>
          <strong>{{['要求销毁文件','提出双倍报酬','要求转移设备','收到审批请求'][i]}}</strong>
          <span>{{ids.map(id=>'#'+id).join('　')}}</span>
        </button>
      </div>
    </div>
    <section v-for="(p,i) in brief.points" :key="p.text" class="argument">
      <h3>{{sections[state.question][i]}}</h3>
      <p>{{p.text}}</p>
      <div class="citations">
        <button v-for="id in p.ids" :key="id" :aria-pressed="state.selected===id||state.compare===id" @click="read(id)">#{{id}}</button>
      </div>
    </section>
    <details v-if="state.question===2"><summary>按周核对化名候选与相似分</summary>
      <p>按各期的联系人、时段、文本与上下文相似度排序，扣除互发惩罚。悬停查看样本量与互发条数。</p>
      <div class="lab-table"><table><thead><tr><th>主体</th><th>全期</th><th>10 月 1–7 日</th><th>10 月 8–14 日</th></tr></thead>
        <tbody><tr v-for="r in data.rankings" :key="r.alias"><th>{{r.alias}}</th><td v-for="(period,i) in r.periods" :key="i">
          <div v-for="p in period" :key="p.candidate" :title="'样本 '+p.sample.alias+' / '+p.sample.candidate+' · 互发 '+p.direct.length">{{p.candidate}} · {{p.score.toFixed(3)}}</div>
        </td></tr></tbody></table></div>
    </details>
  </section>
</template>
<style scoped>
.question-switch,.finding-head,.citations,.action-days,.segments{display:flex;align-items:center}
.question-switch{gap:clamp(18px,3vw,56px);border-bottom:1px solid var(--border);overflow:auto}
.conclusion .question-switch button,.conclusion .citations button,.conclusion .finding-head button{background:transparent;border:0;border-radius:0;padding:0;white-space:nowrap}
.conclusion .question-switch button{font-size:15px;line-height:3;border-bottom:2px solid transparent}
.conclusion .question-switch button[aria-pressed=true]{border-color:var(--gold);color:var(--gold)}
.finding-head{justify-content:space-between;gap:12px;margin:26px 0 12px}
.finding-head h2{margin:0;font:600 clamp(21px,1.85vw,36px)/1.45 var(--serif);color:var(--ink)}
.conclusion .finding-head button{color:var(--gold)}
.finding-plot{padding:10px 0 12px;overflow:auto}
.first-plot{display:block;min-width:680px;width:100%;font-size:13px;fill:#bfcde0}
.gold{fill:var(--gold)}.stamp{cursor:pointer}.stamp:is(:focus,:hover) rect{fill:#ffffff10}
.conclusion button.bar-line{width:100%;display:grid;grid-template-columns:180px 1fr 70px;align-items:center;text-align:left;gap:10px;border-color:transparent;background:none;font-size:14px}
.conclusion button.bar-line:hover{background:#abcdef0e}.bar-line b{text-align:right}
.bar-line>i{background:var(--teal);height:9px}.cross>i{background:var(--gold)}
.conclusion button.variants{grid-template-columns:1.5fr 1fr 48px}
.segments{gap:6px}.segments i{flex:1;background:#263249;color:#a9bdd0;line-height:2;text-align:center;font-size:12px;font-style:normal}
.segments i.on{background:#23464d;color:#a8eee8}
.conclusion button.variants[aria-pressed=true]{border-color:#776851;background:#ffda9409}
.action-days{position:relative;margin:12px 0}
.action-days:before{content:"";position:absolute;top:52px;left:12.5%;right:12.5%;border-top:1px solid #55647e}
.conclusion .action-days button{display:grid;place-items:center;gap:13px;width:25%;background:none;border:0;z-index:1;font-size:15px}
.action-days time{font:21px/27px Georgia}.action-days i{width:13px;height:13px;transform:rotate(45deg);background:#7391b4}
.action-days [aria-pressed=true] i{background:var(--gold);box-shadow:0 0 16px #ffdc9666}.action-days span{font-size:13px;color:var(--muted)}
.argument{border-top:1px solid var(--border);padding:16px 0}
.conclusion .argument h3{font:600 19px/1.6 var(--serif);margin:0 0 6px}
.conclusion .argument p{margin:0;font-size:15px;line-height:1.9}
.citations{flex-wrap:wrap;gap:0 18px;margin-top:6px}.conclusion .citations button{color:var(--teal);font-size:14px}.conclusion .citations button[aria-pressed=true]{color:var(--gold)}
.conclusion td{padding:10px 0;border-bottom:1px solid var(--border)}.conclusion td div:first-child{color:var(--gold)}
@media(max-width:740px){.question-switch{display:grid;grid-template-columns:1fr 1fr;gap:0 10px}.conclusion .question-switch button{font-size:13px;line-height:2.7;text-align:left}.finding-head{margin:13px 0 6px;align-items:start;flex-direction:column;gap:2px}.conclusion button.bar-line{grid-template-columns:125px 1fr 56px;font-size:12px;padding:5px}.conclusion button.variants{grid-template-columns:1fr 1fr 32px}.conclusion .action-days button{padding:5px 2px;font-size:13px}.action-days time{font-size:16px}.action-days span{font-size:10px}}
</style>
