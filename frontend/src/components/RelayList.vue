<script setup lang="ts">
import {computed,ref,watch} from 'vue'
import {matches,type LabProps,type Lead} from '../investigation'
const {state,index,leads}=defineProps<LabProps & {leads:Lead[]}>()
const limit=ref(25)
const pool=computed(()=>{
  const rows=leads.filter(p=>p.minutes<=state.minutes && (matches(index.get(p.a)!,state.shared)||matches(index.get(p.b)!,state.shared)))
  if(state.method==='仅时间')return rows.sort((a,b)=>a.minutes-b.minutes||a.a-b.a||a.b-b.b)
  if(state.method==='正文')return rows.sort((a,b)=>b.similarity-a.similarity)
  if(state.method==='端点')return rows.filter(p=>p.linked).sort((a,b)=>a.minutes-b.minutes)
  if(state.method==='断点')return rows.filter(p=>!p.linked).sort((a,b)=>b.similarity-a.similarity)
  return rows
})
watch(pool,items=>{
  limit.value=25
  if(!items.some(p=>p.a===state.selected&&p.b===state.compare)){
    if(items.length)select(items[0]);else state.selected=state.compare=0
  }
},{immediate:true})
function select(p:Lead){state.selected=p.a;state.compare=p.b}
</script>
<template>
  <div class="lab-row"><input v-model="state.shared" aria-label="接力检索" placeholder="照片、许可、#442 或英文词"><label>{{state.minutes}} 分钟<input v-model.number="state.minutes" type="range" min="1" max="30" aria-label="接力时间窗"></label>
    <select v-model="state.method" aria-label="排序方法"><option value="综合">综合分排序</option><option value="仅时间">仅时间 · 最短间隔</option><option value="正文">正文相似优先</option><option value="端点">端点连续 · 最短间隔</option><option value="断点">端点断开 · 正文相似</option></select><b>{{pool.length}} 对</b></div>
  <details><summary>匹配方法</summary><p>在时间窗内枚举不同正文、严格先后的消息对。综合分 = 0.65 × 去实体 TF-IDF 余弦 + 0.15 × 端点连续 + 0.12 / (1 + 间隔分钟 / 5) + 0.08 × 问号后接无问号。条形长度表示正文相似度。</p></details>
  <div class="lab-row"><span>追踪</span><button v-for="word in ['Jensen','照片','西南','麦克风','CR-7844']" :key="word" @click="state.shared=word">{{word}}</button><button @click="state.shared=''">全部</button></div>
  <button class="lead" v-for="p in pool.slice(0,limit)" :key="p.a+'-'+p.b" :aria-pressed="state.selected===p.a&&state.compare===p.b" @click="select(p)">
    <span>{{index.get(p.a)!.timestamp.slice(5,16)}}<br>+{{p.minutes}} 分钟</span>
    <span><strong>#{{p.a}}　{{index.get(p.a)!.sender}} → {{index.get(p.a)!.receiver}}</strong><br><strong>#{{p.b}}　{{index.get(p.b)!.sender}} → {{index.get(p.b)!.receiver}}</strong></span>
    <span>{{p.shared.join(' · ')||'无共同词项'}}<br><em :style="{width:p.similarity*100+'%'}"/></span>
    <span :class="{sea:p.linked}">{{p.linked?'连续':'断开'}}{{p.question?' · 问句':''}}<br>综合 {{p.score.toFixed(3)}}</span>
  </button>
  <button v-if="pool.length>limit" @click="limit+=25">继续展开</button><p v-if="!pool.length">当前时间窗没有匹配记录，请扩大时间窗或调整关键词。</p>
</template>
