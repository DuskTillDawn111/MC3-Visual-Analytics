<script setup lang="ts">
import {computed,nextTick,ref,watch} from 'vue'
import {idOf,type LabProps} from '../investigation'
const {data,state,index,partial=false}=defineProps<LabProps & {partial?:boolean}>()
const emit=defineEmits<{filter:[ids:number[],label:string]}>()
const days=computed(()=>data.days.map(d=>[...d.internal,d.bridges]))
const groups=computed(()=>[...data.groups.map(g=>g.names[0]),'跨群消息'])
const first=computed(()=>data.days.map(d=>index.get(d.first)))
const peak=computed(()=>Math.max(1,...days.value.flat().map(a=>a.length)))
const percentage=(n:number,counts:number[][])=>Math.round(n/Math.max(1,counts.flat().length)*100)
const day=ref(-1),group=ref(-1),drawer=ref<HTMLElement>()
const current=computed(()=>data.days[day.value])
const label=computed(()=>current.value?.date+' · '+(groups.value[group.value]??'全部通信'))
const rows=computed(()=>{
  if(!current.value)return []
  const bucket=group.value<0?null:new Set(days.value[day.value][group.value])
  return data.rows.filter(r=>r.date===current.value.date&&(!bucket||bucket.has(idOf(r))))
})
watch(()=>data,()=>{day.value=group.value=-1})
function read(id:number){state.selected=id;state.compare=0}
async function openDay(i:number,k=-1){
  day.value=i;group.value=k
  if(!rows.value.length)return
  read(k<0?data.days[i].first:idOf(rows.value[0]))
  await nextTick()
  const box=drawer.value
  if(!box)return
  box.querySelector('.day-list')?.scrollTo(0,0)
  const pane=box.closest('.lab-main')
  if(pane){
    const delta=box.getBoundingClientRect().top+145-pane.getBoundingClientRect().bottom
    if(delta>0)pane.scrollTop+=delta
  }
}
</script>
<template>
  <h3>每日首报与通信去向</h3>
  <p v-if="!partial">14 天中有 {{first.filter(r=>r?.sender==='The Lookout').length}} 天由 The Lookout 首先发报，收件人集中在 Sam 与 The Intern。10 月 6 日首条来自港口。</p>
  <p v-else>所选范围内有 {{first.filter(Boolean).length}} 天出现通信。首报取当天选中记录中最早的一条，群体归属沿用全期分群。</p>
  <div class="lab-table daily"><table>
    <colgroup><col><col v-for="(d,i) in data.days" :key="d.date" :class="{chosen:day===i}"></colgroup>
    <thead><tr><th>10 月</th><th v-for="(d,i) in data.days" :key="d.date" scope="col">
      <button class="day-heading" :disabled="!d.total" :aria-expanded="day===i" :aria-label="'10 月 '+(i+1)+' 日，'+d.total+' 条通信'" :title="d.date+' · '+d.total+' 条通信'" @click="openDay(i)">{{d.date.slice(-2)}}</button>
    </th></tr></thead>
    <tbody><tr><th>首报</th><td v-for="(r,i) in first" :key="i"><button v-if="r" :title="r.sender+' → '+r.receiver" :class="{odd:!partial&&r.sender!=='The Lookout'}" @click="openDay(i)">{{r.timestamp.slice(11,16)}}</button></td></tr>
      <tr v-for="(name,k) in groups" :key="name"><th>{{name}}</th><td v-for="(cells,i) in days" :key="i"><button :disabled="!cells[k].length" :aria-pressed="day===i&&group===k" :aria-label="'10 月 '+(i+1)+' 日 '+name+' '+cells[k].length+' 条'" :style="{'--intensity':cells[k].length/peak}" class="tide" @click="openDay(i,k)">{{cells[k].length}}</button></td></tr>
    </tbody></table></div>
  <section v-if="current" class="day-drawer" ref="drawer" aria-label="当日通信">
    <div class="day-tools">
      <strong aria-live="polite">10 月 {{day+1}} 日 · {{groups[group]??'全部通信'}} {{rows.length}} 条</strong>
      <button v-if="group>=0" @click="openDay(day)">全部</button>
      <button @click="emit('filter',rows.map(idOf),label)">检索这组通信</button>
      <button @click="day=-1">收起</button>
    </div>
    <div class="day-list">
      <button v-for="r in rows" :key="r.id" class="day-message" :aria-pressed="state.selected===idOf(r)" @click="read(idOf(r))">
        <time>{{r.timestamp.slice(11,16)}}</time><b>{{r.sender}} → {{r.receiver}}</b><span>#{{idOf(r)}}</span>
        <span lang="en">{{r.content}}</span>
      </button>
    </div>
  </section>
  <h3>群内通信 · 六主题占比</h3>
  <div class="lab-table"><table><thead><tr><th>群体代表 / 群内条数</th><th v-for="t in data.terms" :key="t.join()" :title="t.join(' · ')">{{t[0]}}<br>{{t[1]}}</th></tr></thead>
    <tbody><tr v-for="g in data.groups" :key="g.names[0]"><th :title="g.members.join(' · ')">{{g.names[0]}} · {{g.topics.flat().length}}</th>
      <td v-for="(bucket,i) in g.topics" :key="i"><button class="tide" :style="{'--intensity':percentage(bucket.length,g.topics)/100}" :disabled="!bucket.length" :title="`${bucket.length} 条`" @click="emit('filter',bucket,g.names[0]+' · '+data.terms[i][0])">{{percentage(bucket.length,g.topics)}}%</button></td></tr></tbody>
  </table></div>
  <p>全期用加权 Louvain 固定群体，群内 {{data.groups.reduce((s,g)=>s+g.topics.flat().length,0)}} 条按 NMF 主主题归类，跨群 {{data.days.flatMap(d=>d.bridges).length}} 条单列。<template v-if="!partial">Mako 所在群体侧重安保，Mrs. Money 所在群体频繁讨论会面。</template></p>
  <template v-if="!partial"><h3>按周重新分群</h3><div class="lab-columns"><div v-for="week in data.weeks" :key="week.start"><b>{{week.start.slice(5)}} 至 {{week.end.slice(5)}} · {{week.members.length}} 群</b><p v-for="g in week.members" :key="g[0]">{{g.join(' · ')}}</p></div></div></template>
</template>
<style scoped>
.daily .day-heading{width:100%;min-width:32px;padding:4px 0;border:1px solid transparent;background:transparent;font-size:14px}
.daily .day-heading:not(:disabled):hover,.daily .day-heading[aria-expanded=true]{color:var(--gold);border-color:currentColor;background:color-mix(in srgb,currentColor 9%,transparent)}
.daily .chosen{background:color-mix(in srgb,var(--gold) 13%,transparent)}
.daily .tide[aria-pressed=true]{outline:2px solid var(--gold);outline-offset:-2px}
.day-drawer{margin:10px 0 24px;border-block:1px solid var(--border)}
.day-tools{display:flex;align-items:center;flex-wrap:wrap;gap:8px;padding:10px 0}
.day-tools strong{margin-right:auto;color:var(--ink)}
.day-list{max-height:clamp(156px,29vh,350px);overflow:auto;overscroll-behavior:contain}
.day-list .day-message{display:grid;grid-template-columns:52px minmax(0,1fr) auto;align-items:center;gap:4px 10px;width:100%;text-align:left;border:0;border-radius:0;border-top:1px solid var(--border);background:transparent;padding:10px;font-size:14px}
.day-message time{color:var(--teal)}
.day-message span{color:var(--muted);font-size:13px}
.day-message span[lang]{grid-column:2/-1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.day-list .day-message[aria-pressed=true]{box-shadow:inset 3px 0 var(--gold)}
</style>
