<script setup lang="ts">
import {computed} from 'vue'
import {idOf,type LabProps} from '../investigation'
const {data,state}=defineProps<LabProps>()
const entities=computed(()=>Array.from(new Set(data.rows.flatMap(r=>[r.sender,r.receiver]))).sort())
const rows=computed(()=>data.rows.filter(r=>[r.sender,r.receiver].includes(state.entity)))
const position=(clock:string)=>{const [h,m]=clock.split(':').map(Number);return `${(60*h+m)/14.4}%`}
function read(id:number){state.selected=id;state.compare=0}
</script>
<template>
  <div class="lab-row"><select v-model="state.entity" aria-label="时轴主体" @change="read(idOf(rows[0]))"><option v-for="name in entities" :key="name">{{name}}</option></select>
    <b>{{rows.length}} 条通信</b><span>● 发送时刻</span><span class="sea">◆ 正文提及时刻 {{rows.flatMap(r=>r.times).length}} 次</span></div>
  <p v-if="state.entity==='Nadia Conti'">10 月 8 日，Nadia 在 08:18 提出次日 22:00 见面，Liam 六分钟后确认。12 日，#795 和 #847 又共同提及 21:00。点击记录对照正文中的计划与行动自述。</p>
  <div class="lab-clock"><div class="time-row time-head"><b>日期 / 编号</b><span>对方</span><div class="axis"><span v-for="h in [0,6,12,18,24]" :key="h" :style="{left:h/24*100+'%'}">{{h}}时</span></div><span>提及日期与时刻</span></div>
    <button v-for="r in rows" :key="r.id" class="time-row" :aria-pressed="state.selected===idOf(r)" @click="read(idOf(r))">
      <span>{{r.date.slice(5)}}　#{{idOf(r)}}</span><span>{{r.sender===state.entity?'→ '+r.receiver:'← '+r.sender}}</span>
      <span class="axis"><i :style="{left:position(r.timestamp.slice(11,16))}" :title="r.timestamp"/><i v-for="(t,i) in r.times" :key="i" class="mentioned" :title="t.quote" :style="{left:position(t.clock)}"/></span>
      <span>{{r.times.map(t=>(t.day?.slice(5)??'日期待核')+' '+t.clock).join('、')||'—'}}</span>
    </button>
  </div>
</template>
