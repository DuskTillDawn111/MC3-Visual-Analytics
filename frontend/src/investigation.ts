import type {Message} from './api'
export type RecordRow = Message & {
  flags:string[]; signals:{label:string;quote:string}[]; times:{day:string|null;clock:string;quote:string}[]
  places:string[]; objects:string[]; permits:string[]; relatives:string[]; copies:string[]; review:string
}
export type Lead = {a:number;b:number;minutes:number;similarity:number;score:number;shared:string[];linked:boolean;question:boolean}
export type Variant = {mask:number;connected:number;links:boolean[];changed:number[];conflicts:number[];daily:number[][][]}
export type Example = {name:string;summary:string;alternative:string;ids:number[];pairs:string[][];variants:Variant[]}
export interface Investigation {
  briefs:{title:string;tab:number;points:{text:string;ids:number[]}[]}[]
  rankings:{alias:string;periods:{candidate:string;score:number;sample:{alias:number;candidate:number};direct:string[]}[][]}[]
  source:string; rows:RecordRow[]; counts:Record<string,number>; cases:Example[]
  days:{date:string;first:number;first_sender:string;internal:number[][];bridges:number[];total:number}[]
  weeks:{start:string;end:string;members:string[][]}[]
  groups:{names:string[];members:string[];topics:number[][]}[]; terms:string[][]
}
export const idOf=(row:Message)=>Number(row.id.split('_').at(-1))
export const flags:Record<string,string>={self_loop:'收发同名',speaker_mismatch:'自称待核',duplicate_content:'同文记录',no_target:'缺证据目标'}
export const tabs=['身份编织','信息接力','行动双时轴','群体潮汐','证据检索','四题研判']
export function initialState(){
  return {tab:0,caseIndex:0,mask:0,selected:441,compare:0,query:'',flag:'',signal:'',entity:'Nadia Conti',
    minutes:10,method:'综合',shared:'',pins:[] as number[],note:'',subset:[] as number[],label:'',question:0,ask:'',submitted:'',reviews:{} as Record<number,string>}
}
export type State=ReturnType<typeof initialState>
export type LabProps={data:Investigation;state:State;index:Map<number,RecordRow>}
export const searchTerms:Record<string,string>={许可:'permit|nr-1045|cr-7844',转移:'redirect|shifting|relocat|move equipment',巡逻:'patrol',西南:'southwest',照片:'photo|picture',销毁:'destroy',照明:'lighting',会议:'meeting|meet ',报酬:'payment|fee',望远镜:'binocular',水下:'underwater',货箱:'crate',麦克风:'microphone',保密:'confidential|discreet|under radar|under the radar'}
// Rank authored passages, never synthesize claims. Return only their original citations.
export function retrieve(data:Investigation,index:Map<number,RecordRow>,question:string){
  const q=question.toLowerCase()
  const tokens=new Set([...q.matchAll(/[a-z0-9-]{2,}|(?=([\u4e00-\u9fff]{2}))/g)].map(m=>m[1]||m[0]))
  const terms=Object.keys(searchTerms).filter(t=>q.includes(t))
  return data.briefs.flatMap(b=>b.points.map(p=>{
    const text=p.text.toLowerCase()
    const hits=[...tokens].filter(t=>text.includes(t))
    const support=p.ids.map(i=>index.get(i)!)
    const evidence=terms.filter(t=>support.some(r=>matches(r,t)))
    const score=hits.length+evidence.length*2+Number(hits.includes('nadia')&&b.tab===2)
    return {...p,title:b.title,score}
  })).filter(p=>p.score>0).sort((a,b)=>b.score-a.score).slice(0,3)
}
export function matches(r:RecordRow,query:string){
  const text=[r.sender,r.receiver,r.content,r.date,r.id,...r.evidence_ids].join(' ').toLowerCase()
  return query.trim().toLowerCase().split(/\s+/).every(q=>{
    if(/^#\d+$/.test(q))return q==='#'+idOf(r)
    if(/^#[a-z]{2}-\d{4}$/.test(q))return text.includes(q.slice(1))
    return typeof searchTerms[q]==='string' ? searchTerms[q].split('|').some(x=>text.includes(x)) : text.includes(q)
  })
}
