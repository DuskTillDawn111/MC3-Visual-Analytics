"""Question-level readings. The source numbers always address communication nodes."""
from .aliases import aliases
from .data import dataset as d


def rankings():
    scopes = [{}, dict(end=d.days[6]), dict(start=d.days[7])]
    def top(name, scope):
        return [dict(candidate=row['candidate'], score=row['score'], sample=row['sample_size'],
                     direct=row['refuting_ids']) for row in aliases(name, scope)['items'][:3]]
    return [dict(alias=name, periods=[top(name, scope) for scope in scopes])
            for name in ['Boss','The Lookout','The Intern','Mrs. Money','The Accountant','The Middleman','Mako']]


def briefs(days, groups):
    def point(text, *ids):
        return dict(text=text, ids=ids)
    def question(title, tab, *points):
        return dict(title=title, tab=tab, points=points)
    weeks = [[r for r in d.messages if r['date'] in dates] for dates in (d.days[:7], d.days[7:])]
    am = [f"{sum(r['hour']<12 for r in week)}/{len(week)}" for week in weeks]
    look = [sum(r['sender']=='The Lookout' for r in week) for week in weeks]
    peaks = [max(map(len,g['topics'])) for g in groups]
    return [
        question('每日节律与任务影响', 3,
            point(f"14 天里有 {sum(day['first_sender']=='The Lookout' for day in days)} 天由 The Lookout 首报，通常是 08:03 至 08:10。10 月 6 日首报推迟至 09:25，Paackland Harbor 催促 Mako 确认位置及许可安排。", *[day['first'] for day in days]),
            point(f'前后两周中午前发报分别占 {am[0]} 与 {am[1]}。The Lookout 的发报量从 {look[0]} 条增至 {look[1]} 条，后期话题扩展到保护船监测与水下设备。', 1, 159, 441, 859, 862),
            point('Mrs. Money 多次影响 The Intern 的调查任务。她先要求汇总海龟保护报告，再要求摸清巡逻和执法范围。后一次 The Intern 一分钟后回复已开始收集。10 月 5 日，查签字人的要求又在六分钟后得到具名答复。', 90, 91, 92, 161, 162, 369, 372)),
        question('核心群体与跨群协作', 3,
            point(f'Mako 群内通信中安保与队伍主题有 {peaks[0]} 条。Neptune 向 Mako 反复确认设备运输、东部路线和付款交接。Sailor Shifts Team 则通过 Nadia 寻求许可支持。', 403, 405, 460, 504, 520),
            point(f'议会与保护组织所在群体有 {peaks[1]} 条环境与封闭主题通信。Sentinel 追问 Mako 的提取工具与许可，EcoVigil 向 Liam 询问西南线索与北部部署之间的矛盾。', 574, 575, 751, 753),
            point(f'Mrs. Money 所在群体以会面与协调为主（{peaks[2]} 条），签字人线索从港口进入 Boss 的决策讨论。Clepper Jensen 与 Miranda Jordan 构成独立双人组，{peaks[3]} 条聚焦环境与封闭。', 369, 370, 371, 372, 373, 126, 128),
            point('前一周 Nadia 和 Liam 与议会同群，后一周两人与 Boss、Elise 等人同群。对读 ROV 调度与许可文件，能看到他们在机构和作业团队间传递安排。分周重算时，群体也随活跃成员变化。', 333, 334, 751, 753, 795, 847)),
        question('化名如何改变信息路径', 0,
            point('Kelly 与 The Lookout、Sam 与 The Intern 是两组优先复核候选。联合映射让货箱照片从观察、索取、拍摄到上报连续衔接，也把许可签字的两处断点接上。共同出游或共享照片仍可解释内容相似。', 2, 3, 441, 442, 443, 446, 369, 370, 371, 372),
            point('Boss 的全期首选为 Nadia，移除文本后为 Elise。西南清场与 21:00 会面把 Nadia、Liam、Boss 和 The Middleman 联系起来。后两种称呼可能属于同一指令链的不同角色。#519 和 #721 的图端点与正文称呼冲突。', 795, 796, 847, 519, 721),
            point('Elise 同时出现在 Mrs. Money 和 The Accountant 的高位候选中。两组证据分别指向管理层会面与财务转述。多人参加同一场会议、多人轮用称呼都值得复核。', 724, 726, 727, 728, 730, 866),
            point('Mako 和 Neptune 在船舶比较中高度相似，双方却有明确的准备确认和追问。运输协作可以产生相似的文本与联系人，船舶身份暂分列。', 403, 405, 460, 504)),
        question('Nadia 的可疑程度与替代解释', 2,
            point('Clepper 有充分理由继续调查。10 月 5 日 Nadia 要求撤销特殊通道并销毁文件，港口随后报告议会，她向议会解释为旅游项目时间冲突。两个场合对文件处置的叙述差异是首要疑点。', 330, 331, 332, 333, 334),
            point('8 日 Nadia 提出加倍报酬，条件是让港务负责人继续配合。Liam 自述已经转移注意并调整巡逻。Nadia 也质疑工程越界，并向 Neptune 追问设备成本，显示她对扩建范围仍有疑问。', 528, 529, 535, 536, 537, 538, 601),
            point('12 日 Nadia 明确要求转移西南设备，随后向船运公司称 CR-7844 文件完成，建议加速作业。14 日 Remora 仍在请求水下照明审批。文件销毁、实际付款和照明获批均需查执行记录。', 753, 795, 846, 847, 881, 933, 943),
            point('港口通知引用 NR-1045，Mako 解释其运输使用 CR-7844。两组编号可能对应不同审批事项。优先核对许可范围、签字人、资金流水与巡逻变更日志，违法性质仍待核定。', 353, 356, 574, 575, 847))]
