<script setup lang="ts">
import {computed} from 'vue'
import type {LabProps} from '../investigation'
const {data,state,index}=defineProps<LabProps>()
const example=computed(()=>data.cases[state.caseIndex])
const variant=computed(()=>example.value.variants.find(v=>v.mask===state.mask)!)
const names=computed(()=>[...new Set(example.value.ids.flatMap(id=>[index.get(id)!.sender,index.get(id)!.receiver]))])
const y=(name:string)=>62+names.value.indexOf(name)*51
const x=(i:number)=>210+i*spacing.value
const spacing=computed(()=>Math.min(220,640/(example.value.ids.length-1)))
const rows=computed(()=>example.value.ids.map(id=>index.get(id)!))
const other=computed(()=>variant.value.daily.flatMap((pairs,i)=>data.days[i].date===rows.value[0].date?[]:pairs))
function change(i:number){state.mask=0;state.caseIndex=i;state.selected=example.value.ids[0];state.compare=0}
function toggle(i:number){
  const next=state.mask^(1<<i)
  state.mask=example.value.variants.some(v=>v.mask===next)?next:1<<i
}
function read(a:number,b=0){state.selected=a;state.compare=b}
</script>
<template>
  <div class="lab-row">
    <select aria-label="对话案例" :value="state.caseIndex" @change="change(Number(($event.target as HTMLSelectElement).value))">
      <option v-for="(item,i) in data.cases" :key="item.name" :value="i">{{index.get(item.ids[0])!.date.slice(5)}}　{{item.name}}</option>
    </select>
    <button :aria-pressed="!state.mask" @click="state.mask=0">原始图</button>
    <button v-for="(p,i) in example.pairs" :key="p.join()" :aria-pressed="!!(state.mask & (1<<i))" @click="toggle(i)">{{p.join(' ↔ ')}}</button>
  </div>
  <div class="lab-canvas">
    <div class="lab-row"><b>相邻衔接　<span data-testid="connection-count">{{variant.connected}} / {{rows.length-1}}</span></b><span>实线　原始衔接</span><span class="sea">虚线　假设新增 {{variant.changed.length}}</span><span>空心起点 → 箭头终点</span></div>
    <svg :viewBox="`0 0 930 ${names.length*51+62}`" role="group" aria-label="按发送顺序排列的通信端点">
      <g v-for="name in names" :key="name">
        <text x="12" :y="y(name)+5">{{name}}</text><path :d="`M180 ${y(name)} H915`" stroke="#bdcfe4"/>
      </g>
      <template v-for="(link,i) in variant.links" :key="i">
        <path v-if="link" :d="`M${x(i)},${y(rows[i].receiver)} c${spacing/2},0 ${spacing/2},${y(rows[i+1].sender)-y(rows[i].receiver)} ${spacing},${y(rows[i+1].sender)-y(rows[i].receiver)}`" fill="none" :stroke="variant.changed.includes(i)?'#007766':'#617b9b'" :stroke-dasharray="variant.changed.includes(i)?'7 4':''" stroke-width="3"/>
      </template>
      <g v-for="(r,i) in rows" :key="r.id" tabindex="0" role="button" :aria-label="`通信 ${example.ids[i]}`" @click="read(example.ids[i])" @keydown.enter="read(example.ids[i])" class="weave-node" :class="{picked:state.selected===example.ids[i]}">
        <title>{{r.sender}} → {{r.receiver}} · {{r.content}}</title>
        <rect :x="x(i)-32" y="5" width="64" :height="names.length*51+48" rx="7"/>
        <text text-anchor="middle" :x="x(i)" y="28">{{r.timestamp.slice(11,16)}}</text>
        <line :x1="x(i)" :x2="x(i)" :y1="y(r.sender)" :y2="y(r.receiver)" stroke="currentColor" stroke-width="3"/>
        <circle :cx="x(i)" :cy="y(r.sender)" r="6" stroke="currentColor" stroke-width="3" fill="white"/>
        <path :transform="`translate(${x(i)},${y(r.receiver)}) scale(1,${y(r.sender)>y(r.receiver)?-1:1})`" d="M-8 -8 L0 5 L8 -8 Z" fill="currentColor"/>
        <text text-anchor="middle" :x="x(i)" :y="names.length*51+39">#{{example.ids[i]}}</text>
      </g>
    </svg>
  </div>
  <div class="lab-columns"><div><h3>{{example.name}}</h3><p>{{example.summary}}</p></div><div><h3>另一种解释</h3><p>{{example.alternative}}</p></div></div>
  <div class="lab-row"><b>全期互发冲突 {{variant.conflicts.length}} 条</b><button v-for="id in variant.conflicts" :key="id" @click="read(id)">#{{id}}</button>
    <b>剔除案例当天 · 新增衔接 {{other.length}} 对</b></div>
  <div class="lab-row"><button v-for="[a,b] in other" :key="`${a}-${b}`" @click="read(a,b)">#{{a}} → #{{b}}</button></div>
  <details><summary>查看计数方法与所有组合</summary><p>每列是一条原始通信。若前一列接收者与下一列发送者在当前假设下同名，计一次衔接。跨日复查使用十分钟内、正文 TF-IDF 余弦相似度至少 0.10 的通信对。同名映射造成的新自环列为互发冲突。</p>
    <div v-for="v in example.variants" :key="v.mask" class="lab-row"><button @click="state.mask=v.mask">{{example.pairs.filter((_,i)=>v.mask & (1<<i)).map(p=>p.join(' ↔ ')).join(' + ') || '原始图'}}</button>{{v.connected}} / {{rows.length-1}} 衔接 · {{v.conflicts.length}} 冲突</div>
  </details>
</template>
