<script setup lang="ts">
import {computed,ref,watch} from 'vue'
import {retrieve,matches,idOf,flags,searchTerms,type LabProps} from '../investigation'
const {state,data,index}=defineProps<LabProps>()
const rows=computed(()=>data.rows.filter(r=>(!state.subset.length || state.subset.includes(idOf(r))) && (!state.flag||r.flags.includes(state.flag)) && (!state.signal||r.signals.some(s=>s.label===state.signal)) && matches(r,state.query)))
const signals=computed(()=>Array.from(new Set(data.rows.flatMap(r=>r.signals.map(s=>s.label)))))
const limit=ref(30)
const answers=computed(()=>retrieve(data,index,state.submitted))
watch([rows,answers],([items,results])=>{
  limit.value=30
  const ids=state.submitted && results.length ? results.flatMap(r=>r.ids) : items.map(idOf)
  if(!ids.includes(state.selected))read(ids[0]??0)
},{immediate:true})
function submit(){
  state.submitted=state.ask.trim()
  const id=answers.value[0]?.ids[0]
  if(id)read(id)
}
function clear(){Object.assign(state,{ask:'',submitted:'',query:'',flag:'',signal:'',subset:[],label:''})}
function read(id:number){state.selected=id;state.compare=0}
const flagLabel=(k:string)=>flags[k]
</script>
<template>
  <form class="lab-row" @submit.prevent="submit"><b>离线调查助手</b><input style="flex:1;min-width:170px" v-model="state.ask" aria-label="调查助手提问" placeholder="例如：Nadia 为什么转移西南设备？"><button class="primary-action">查找依据</button><button type="button" v-if="state.submitted" @click="state.ask=state.submitted=''">收起研判</button></form>
  <template v-if="state.submitted">
    <p v-if="!answers.length">四题研判中没有匹配段落。可用下方原文检索查询通信编号和关键词。</p>
    <div v-for="a in answers" :key="a.text" class="answer"><b>{{a.title}}</b><p>{{a.text}}</p><div class="lab-row"><button v-for="id in a.ids" :key="id" :aria-pressed="state.selected===id" @click="read(id)">#{{id}}</button></div></div>
  </template>
  <div class="lab-row"><input v-model="state.query" @input="state.submitted=''" aria-label="检索证据" placeholder="输入 Nadia 西南、#521 或英文"/>
    <select v-model="state.signal" @change="state.submitted=''" aria-label="动作线索"><option value="">所有动作</option><option v-for="k in signals" :key="k">{{k}}</option></select>
    <select v-model="state.flag" @change="state.submitted=''" aria-label="质量线索"><option value="">所有质量标记</option><option v-for="(label,k) in flags" :key="k" :value="k">{{label}} · 全期 {{data.counts[k]}}</option></select>
    <button @click="clear">清空条件</button><b data-testid="query-count">{{rows.length}} 条</b></div>
  <div class="lab-row" v-if="state.subset.length"><button @click="state.subset=[];state.label=''">{{state.label}} ×</button></div>
  <details><summary>离线检索词表</summary><div class="lab-row"><button v-for="(terms,key) in searchTerms" :key="key" :title="terms" @click="state.submitted='';state.query=String(key)">{{key}}</button></div><p>多个词用空格分隔，逐项匹配正文、端点、编号和日期。悬停查看英文扩展词。</p></details>
  <button v-for="r in rows.slice(0,limit)" :key="r.id" class="record" :aria-pressed="state.selected===idOf(r)" @click="read(idOf(r))">
    <span>#{{idOf(r)}}　{{r.timestamp.slice(5,16)}}</span><b>{{r.sender}} → {{r.receiver}}</b><span class="warning">{{r.flags.map(flagLabel).join(' · ')}}</span>
    <span>{{r.content}}</span>
  </button>
  <button v-if="limit<rows.length" @click="limit+=30">继续展开</button><p v-if="!rows.length">没有匹配通信，试试单个关键词或清空条件。</p>
</template>
