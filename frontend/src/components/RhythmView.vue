<script setup lang="ts">
import {computed,ref} from 'vue'
import {idOf,type LabProps} from '../investigation'
import AnomalyView from './AnomalyView.vue'
import {reset} from '../store'
const {data,state,partial=false}=defineProps<LabProps & {partial?:boolean}>()
const emit=defineEmits<{filter:[ids:number[],label:string]}>()
reset()
const all=ref(false)
const hours=Array.from({length:24},(_,hour)=>({
  hour, cells:data.days.map(d=>data.rows.filter(r=>r.date===d.date&&r.hour===hour).map(idOf))
}))
const peak=Math.max(...hours.flatMap(h=>h.cells.map(c=>c.length)))
const visible=computed(()=>hours.filter(h=>all.value||h.cells.some(c=>c.length)))
function read(id:string){state.selected=Number(id.split('_').at(-1));state.compare=0}
</script>
<template>
  <div class="lab-row"><h3>每日通信量 · 2040 年 10 月</h3>
    <button :aria-pressed="all" @click="all=!all">{{all?'仅看活跃时段':'显示全天'}}</button>
    <span>每格一小时 · 最高 {{peak}} 条</span>
  </div>
  <div class="lab-table"><table>
    <thead><tr><th>日期</th><th v-for="d in data.days" :key="d.date">{{d.date.slice(-2)}}</th></tr></thead>
    <tbody><tr v-for="{hour,cells} in visible" :key="hour">
      <th>{{String(hour).padStart(2,'0')}} 时</th>
      <td v-for="(ids,i) in cells" :key="i"><button v-if="ids.length" class="tide" :style="{'--intensity':ids.length/peak}"
        :aria-label="data.days[i].date+' '+hour+' 时 '+ids.length+' 条'" @click="emit('filter',ids,data.days[i].date+' '+hour+' 时')">{{ids.length}}</button></td>
    </tr></tbody>
    <tfoot><tr><th>合计</th><td v-for="d in data.days" :key="d.date">{{d.total}}</td></tr></tfoot>
  </table></div>
  <AnomalyView v-if="!partial" :revision="0" :reset-key="0" @evidence="read"/>
  <template v-else-if="peak"><h3>所选范围内最忙的时段</h3>
    <div class="lab-row"><template v-for="h in visible" :key="h.hour">
      <template v-for="(ids,i) in h.cells" :key="i">
        <button v-if="ids.length===peak" @click="emit('filter',ids,data.days[i].date+' '+h.hour+' 时')">{{data.days[i].date.slice(5)}}　{{h.hour}} 时 · {{peak}} 条</button>
      </template>
    </template></div>
  </template>
</template>
<style scoped>
.lab-row h3{margin-right:auto}tfoot td{padding:6px;color:var(--gold)}
</style>
