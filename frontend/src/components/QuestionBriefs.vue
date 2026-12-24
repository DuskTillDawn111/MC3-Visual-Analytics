<script setup lang="ts">
import {computed} from 'vue'
import {tabs,type LabProps} from '../investigation'
const {data,state}=defineProps<LabProps>()
const emit=defineEmits<{navigate:[tab:number]}>()
const brief=computed(()=>data.briefs[state.question])
function read(id:number){state.selected=id;state.compare=0}
function choose(i:number){state.question=i;read(brief.value.points[0].ids[0])}
</script>
<template>
  <div class="lab-row"><button v-for="(b,i) in data.briefs" :key="b.title" :aria-pressed="i===state.question" @click="choose(i)">{{i+1}}　{{b.title}}</button></div>
  <div v-for="p in brief.points" :key="p.text"><p>{{p.text}}</p><div class="lab-row"><button v-for="id in p.ids" :key="id" :aria-pressed="state.selected===id" @click="read(id)">#{{id}}</button></div></div>
  <button class="primary-action" @click="emit('navigate',brief.tab)">打开{{tabs[brief.tab]}} ↗</button>
  <template v-if="state.question===2">
    <h3>分周重算 · 同类候选前三名</h3>
    <div class="lab-table"><table><thead><tr><th>比较主体</th><th>全期</th><th>10 月 1–7 日</th><th>10 月 8–14 日</th></tr></thead>
      <tbody><tr v-for="r in data.rankings" :key="r.alias"><th>{{r.alias}}</th><td v-for="(period,i) in r.periods" :key="i"><span v-if="!period.length">无比较样本</span><div v-for="p in period" :key="p.candidate" :title="`样本 ${p.sample.alias} / ${p.sample.candidate} · 互发 ${p.direct.length}`">{{p.candidate}} · {{p.score.toFixed(3)}}</div></td></tr></tbody>
    </table></div>
    <p>各期独立计算联系人、时段、文本与上下文相似度，并扣除互发惩罚。样本和词表随周次改变，优先看同期排序。悬停可见样本量与互发条数。</p>
  </template>
</template>
<style scoped>
.lab-table td{padding:8px 4px;border-bottom:1px solid var(--border)}.lab-table td div:first-child{color:#20599b;font-weight:600}.lab-table td div{line-height:1.7}
</style>
