<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { get, type Aliases, type Heat, type Message, type Page } from '../api'

const candidates = ['Nadia Conti', 'Elise'] as const
type Candidate = typeof candidates[number]
const candidate = ref<Candidate>('Nadia Conti')
const sample = ref(0)
const labels = ['发出的指令与请求', '后续往来', '收到的消息']
const readings: Record<Candidate, { ids: [number, number]; reading: string }[]> = {
  'Nadia Conti': [
    { ids: [21, 529], reading: '若 Boss 是 Nadia 的化名，10 月 1 日讨论保护区漏洞与资金的人，后来也向 Liam 提出双倍报酬，请他维持港务长的配合。' },
    { ids: [21, 535], reading: '在这一假设下，早期讨论资金安排的人，随后收到了 Liam 关于调整巡逻的回复。Liam 还要求会面时带上报酬。' },
    { ids: [866, 535], reading: 'The Accountant 向 Boss 通报保护船的部署，Liam 向 Nadia 报告巡逻安排。这两段文字分别出自两名联系人。' },
  ],
  Elise: [
    { ids: [21, 647], reading: '若 Boss 是 Elise 的化名，早期讨论保护区漏洞与资金的人，后来请 Liam 打听 V. Miesel 是否计划扩大航运，调查重点转向工程范围与航运利益。' },
    { ids: [21, 727], reading: '在这一假设下，早期讨论资金分配的人，随后直接联系 V. Miesel Shipping，要求就扩张计划会面，并提到合规问题可能影响融资。' },
    { ids: [866, 724], reading: '两条来信都谈到保护船、V. Miesel 与清晨会面。左侧由 The Accountant 发给 Boss，右侧由 Liam 发给 Elise。相似措辞首先反映两人收到的消息语境。' },
  ],
}
const selected = computed(() => readings[candidate.value][sample.value]!)
function restoreChoice(value:{candidate?:string;sample?:number}){
  if(value.candidate==='Nadia Conti'||value.candidate==='Elise')candidate.value=value.candidate
  if(typeof value.sample==='number'&&labels[value.sample])sample.value=value.sample
}
defineExpose({choice:computed(()=>({candidate:candidate.value,sample:sample.value,...selected.value})),restoreChoice})
const records = ref<Message[]>([])
const scores = ref<Aliases>()
const rhythms = ref<{name:string;daily:Heat['daily'];first:number;second:number}[]>([])
const dailyMax = computed(() => Math.max(1, ...rhythms.value.flatMap(r => r.daily.map(d => d.count))))
const busy = ref(true)
const error = ref('')
const sources = computed(() => selected.value.ids.flatMap(n => records.value.filter(m => m.id === 'Event_Communication_' + n)))
const paths = computed(() => sources.value.map((m, i) => {
  const subject = i === 0 ? 'Boss' : candidate.value
  const sent = m.sender === subject
  const inner = i === 0 ? 292 : 628
  const outer = i === 0 ? 95 : 825
  const offset = i === 0 ? -1 : 1
  const near = (inner + offset * 32) + ',88'
  const far = (outer - offset * 22) + ',157'
  return { m, subject, sent, peer: sent ? m.receiver : m.sender, inner, outer,
    d: sent ? 'M ' + near + ' L ' + far : 'M ' + far + ' L ' + near }
}))
function focusSource(index: number) {
  document.getElementById('hypothesis-source-' + index)?.focus()
}
async function load() {
  busy.value = true
  error.value = ''
  try {
    const ids = [...new Set(Object.values(readings).flatMap(rows => rows.flatMap(row => row.ids)))].map(n => 'Event_Communication_' + n)
    const [messages, ranking, trends] = await Promise.all([
      get<Page<Message>>('messages', { ids: ids.join(','), page_size: ids.length }),
      get<Aliases>('aliases', { alias: 'Boss' }),
      Promise.all(['Boss', ...candidates].map(async name => {
        const { daily } = await get<Heat>('temporal/heatmap', { entity_id: name, start:'2040-10-01', end:'2040-10-14' })
        const sum = (days:Heat['daily']) => days.reduce((total, day) => total + day.count, 0)
        return { name, daily, first:sum(daily.slice(0,7)), second:sum(daily.slice(7)) }
      })),
    ])
    if (ids.some(id => !messages.items.some(m => m.id === id))) throw new Error('部分引用通信缺失，请重新读取。')
    records.value = messages.items
    scores.value = ranking
    rhythms.value = trends
  } catch (e) { error.value = (e as Error).message }
  finally { busy.value = false }
}
onMounted(load)
</script>

<template>
  <section class="hypothesis" aria-label="Boss 身份假设比较">
    <aside class="hyp-rail">
      <h1>谁在使用 Boss？</h1>
      <fieldset>
        <legend>候选身份 <span>相似分</span></legend>
        <button v-for="name in candidates" :key="name" :aria-pressed="candidate===name" @click="candidate=name">
          <i aria-hidden="true"></i><strong>{{ name }}</strong>
          <small>{{ scores?.items.find(r => r.candidate===name)?.score.toFixed(3) ?? '—' }}</small>
        </button>
      </fieldset>
      <fieldset class="hyp-samples">
        <legend>对读线索</legend>
        <button v-for="(label,i) in labels" :key="label" :aria-pressed="sample===i" @click="sample=i">{{ label }}<span aria-hidden="true">›</span></button>
      </fieldset>
      <section v-if="!busy&&!error" class="hyp-trends" aria-label="每日参与通信，两周对比">
        <h2>每日参与通信</h2>
        <div class="hyp-week-key"><span>10.01 — 07</span><span>10.08 — 14</span></div>
        <div v-for="row in rhythms.filter(r=>r.name==='Boss'||r.name===candidate)" :key="row.name" class="hyp-trend">
          <div><strong>{{ row.name }}</strong><span :aria-label="`第一周 ${row.first} 条，第二周 ${row.second} 条`">{{ row.first }} → {{ row.second }} 条</span></div>
          <svg viewBox="0 0 210 30" role="img" :aria-label="`${row.name} 每日通信数：${row.daily.map(d=>d.count).join('、')}`">
            <path d="M 0 28 H 210 M 105 1 V 28" stroke="#c7d2e0" fill="none"/>
            <rect v-for="(day,i) in row.daily" :key="day.date" :x="i*15+2" :y="28-25*day.count/dailyMax" width="10" :height="25*day.count/dailyMax" rx="1" :fill="row.name==='Boss'?'#476e97':'#74628e'"><title>{{ day.date }} · {{ day.count }} 条</title></rect>
          </svg>
        </div>
      </section>
    </aside>
    <div class="hyp-body">
      <div v-if="busy" role="status" class="hyp-status">正在读取候选与原文…</div>
      <div v-else-if="error" class="hyp-status" role="alert">{{ error }} <button @click="load">重新读取</button></div>
      <template v-else>
        <div class="hyp-canvas">
          <header><h2>身份假设下的通信关系</h2></header>
          <div class="hyp-scroll">
            <svg viewBox="0 0 920 223" role="group" :aria-label="'Boss 与 '+candidate+' 的身份假设及两条真实通信'">
              <defs><marker id="hyp-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 1 1 L 9 5 L 1 9" fill="none" stroke="#376593" stroke-width="1.7"/></marker></defs>
              <path d="M 322 76 H 598" fill="none" stroke="#7557a0" stroke-width="2" stroke-dasharray="6 5"/>
              <rect x="404" y="60" width="112" height="31" rx="15" fill="#f8f5ff" stroke="#bbabd6"/>
              <text x="460" y="80" class="hyp-tag">同一身份假设</text>
              <g v-for="(side,i) in paths" :key="i">
                <path :d="side.d" stroke="#376593" fill="none" stroke-width="2" marker-end="url(#hyp-arrow)"/>
                <circle :cx="side.inner" cy="76" r="26" :fill="i ? '#535084' : '#274e79'"/>
                <text :x="side.inner" y="83" class="hyp-initial">{{ side.subject.charAt(0) }}</text>
                <text :x="side.inner" y="126" class="hyp-subject">{{ side.subject }}</text>
                <circle :cx="side.outer" cy="166" r="12" fill="#f9fcff" stroke="#6184ab" stroke-width="2"/>
                <circle :cx="side.outer" cy="166" r="4" fill="#6184ab"/>
                <text :x="side.outer" y="202" class="hyp-peer">{{ side.peer }}</text>
                <g class="hyp-link" role="button" tabindex="0" :aria-label="'阅读 '+side.m.id" @click="focusSource(i)" @keydown.enter.prevent="focusSource(i)" @keydown.space.prevent="focusSource(i)">
                  <rect :x="(side.outer+side.inner)/2-35" y="109" width="70" height="28" rx="6"/>
                  <text :x="(side.outer+side.inner)/2" y="128">#{{ selected.ids[i] }}</text>
                </g>
              </g>
            </svg>
          </div>
          <p aria-live="polite">{{ selected.reading }}</p>
        </div>
        <section class="hyp-evidence">
          <h2>通信原文对读</h2>
          <div class="hyp-pair">
            <article v-for="(side,i) in paths" :key="i" :id="'hypothesis-source-'+i" tabindex="-1" :aria-label="side.m.id">
              <header><strong>#{{ selected.ids[i] }}</strong><time>{{ side.m.timestamp.slice(5,16) }}</time></header>
              <h3>{{ side.m.sender }} <span aria-label="发给">→</span> {{ side.m.receiver }}</h3>
              <p lang="en">{{ side.m.content }}</p>
            </article>
          </div>
        </section>
      </template>
    </div>
  </section>
</template>

<style scoped>
.hypothesis{display:grid;grid-template-columns:clamp(228px,18.3vw,280px) minmax(0,1fr);min-height:calc(100dvh - 116px);color:#1d2d44}
.hyp-rail{padding:28px 20px;background:#f5f7fa;border-right:1px solid #d5dde7}
.hyp-rail h1{font-size:23px;letter-spacing:-.6px;margin:0 0 30px}
.hyp-rail fieldset{border:0;padding:0;margin:0 0 28px;min-width:0}
.hyp-rail legend{display:flex;justify-content:space-between;width:100%;font-size:13px;color:#465a74;padding:0 5px 10px}
.hyp-rail legend span,.hyp-rail small{font-variant-numeric:tabular-nums;font-size:12px}
.hyp-rail button{display:flex;width:100%;align-items:center;gap:10px;min-height:43px;padding:8px 12px;margin:4px 0;background:transparent;border:1px solid transparent;color:#3e5068;text-align:left}
.hyp-rail button[aria-pressed=true]{background:white;border-color:#c6d4e4;color:#18375e;box-shadow:0 1px 4px #223e600a}
.hyp-rail button:hover{background:#e9eff6}.hyp-rail button i{width:14px;height:14px;border:1.5px solid #8e9eaf;border-radius:50%}
.hyp-rail button[aria-pressed=true] i{border:4px solid #315e92}.hyp-rail button small,.hyp-samples button span{margin-left:auto}
.hyp-samples button[aria-pressed=false] span{visibility:hidden}
.hyp-trends{border-top:1px solid #d4dde8;padding:16px 5px 0}.hyp-trends h2{font-size:14px;margin:0 0 12px}.hyp-week-key,.hyp-trend>div{display:flex;justify-content:space-between;gap:6px;font-size:12px;color:#52647b;font-variant-numeric:tabular-nums}.hyp-trend{margin-top:12px}.hyp-trend svg{display:block;width:100%;height:30px;margin-top:3px}.hyp-trend strong{color:#294562}
.hyp-body{min-width:0;background:#fff}.hyp-status{padding:32px}
.hyp-canvas{padding:24px clamp(20px,3vw,54px) 21px;background-color:#e2ebfa;background-image:radial-gradient(#b4c5df 0.7px,transparent .85px);background-size:20px 20px;border-bottom:1px solid #c8d5e5}
.hyp-body h2{margin:0;font-size:clamp(19px,1.7vw,27px);letter-spacing:-.6px;color:#1b304c}
.hyp-scroll svg{display:block;width:100%;height:clamp(200px,26vh,285px);text-anchor:middle}
.hyp-tag{font-size:13px;fill:#665085;font-weight:600}.hyp-initial{font-size:22px;fill:white;font-weight:650}
.hyp-subject{font-size:21px;fill:#213552;font-weight:650}.hyp-peer{font-size:16px;fill:#394f6a;font-weight:600}
.hyp-link{cursor:pointer}.hyp-link rect{fill:#f9fbff;stroke:#a9bdd7}.hyp-link text{font-size:14px;fill:#305783;font-weight:600}.hyp-link:hover rect,.hyp-link:focus-visible rect{stroke:#315c95;stroke-width:2}
.hyp-canvas>p{margin:7px 0 0;border-left:3px solid #6a6592;padding:4px 0 4px 14px;line-height:1.8;font-size:15px;color:#263c57}
.hyp-evidence{padding:22px clamp(20px,3vw,54px) 38px}.hyp-evidence h2{font-size:19px;margin-bottom:16px}
.hyp-pair{display:grid;grid-template-columns:1fr 1fr;gap:18px}.hyp-pair article{padding:16px 20px 20px;border:1px solid #d6dfe9;border-top:3px solid #3f668e;border-radius:6px;background:#fafbfd;scroll-margin-block:12px}
.hyp-pair article+article{border-top-color:#75638e}.hyp-pair article:focus{outline:2px solid #3567d6;outline-offset:2px}
.hyp-pair header{display:flex;align-items:center;justify-content:space-between;gap:10px;font-variant-numeric:tabular-nums;color:#5f7187;font-size:12px}
.hyp-pair header strong{font-size:14px;color:#3d5676}.hyp-pair h3{font-size:16px;margin:15px 0 9px;line-height:1.5}.hyp-pair h3 span{color:#687c92}
.hyp-pair p{font-size:15px;line-height:1.65;color:#34465c;margin:0;overflow-wrap:anywhere}
@media(max-width:760px){.hypothesis{display:block}.hyp-rail{padding:18px;border-right:0}.hyp-rail h1{margin-bottom:16px}.hyp-rail fieldset{display:flex;gap:4px;flex-wrap:wrap;margin:0 0 8px}.hyp-rail button{width:auto;min-height:36px}.hyp-rail legend{padding:0}.hyp-scroll{overflow-x:auto}.hyp-scroll svg{min-width:570px;height:180px}.hyp-pair{grid-template-columns:1fr}.hyp-canvas,.hyp-evidence{padding:20px}}
</style>
