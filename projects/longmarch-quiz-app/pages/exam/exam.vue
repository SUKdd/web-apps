<template>
	<view class="wrap">
		<!-- 开始前 -->
		<view v-if="phase === 'idle'" class="card">
			<view class="section-title">模拟考场</view>
			<view class="muted">随机 50 题 · 限时 5 分钟 · 时间到自动交卷 · 分数按答对比例计算</view>
			<view class="chips">
				<text class="chip gray">题库共 {{ bankTotal }} 题</text>
				<text class="chip gray">单选 / 多选 / 判断</text>
			</view>
			<button class="btn primary" @click="start">开始模考</button>
		</view>

		<!-- 答题中 -->
		<block v-else-if="phase === 'running'">
			<view class="hud">
				<view class="hud-time" :class="{ low: remaining <= 60 }">{{ mmss }}</view>
				<view class="hud-mid">已答 {{ answered }} / {{ ids.length }}</view>
				<button class="btn sm" @click="askSubmit">交卷</button>
			</view>

			<view class="card">
				<view class="row head">
					<text class="chip red">{{ q.t }}</text>
					<text class="chip gray">第 {{ idx + 1 }} / {{ ids.length }} 题</text>
					<text class="chip gray">编号 {{ q.n }}</text>
				</view>
				<view class="stem">{{ q.q }}</view>
				<view
					v-for="(o, oi) in q.o"
					:key="oi"
					class="opt"
					:class="{ sel: isSel(oi) }"
					@click="choose(oi)"
				>
					<text class="lt">{{ letter(oi) }}</text>
					<text class="grow">{{ o }}</text>
				</view>
				<view v-if="q.t === '多选'" class="muted hint">多选题：可点多个选项，选完点「下一题」继续</view>
				<view class="navrow">
					<button class="btn" :disabled="idx === 0" @click="prev">上一题</button>
					<button class="btn primary" :disabled="idx === ids.length - 1" @click="next">下一题</button>
				</view>
			</view>

			<view class="card">
				<view class="muted">答题卡（点数字跳题）</view>
				<view class="grid">
					<view
						v-for="(id, k) in ids"
						:key="k"
						class="cell"
						:class="{ done: sel[k], cur: k === idx }"
						@click="idx = k"
					>{{ k + 1 }}</view>
				</view>
			</view>
		</block>

		<!-- 交卷后 -->
		<block v-else>
			<view class="card score">
				<view class="score-num">{{ score.percent }}<text class="score-unit">分</text></view>
				<view class="muted">
					答对 {{ score.right }} / {{ score.total }} 题 · {{ autoSubmit ? '时间到，已自动交卷' : '已交卷' }}
				</view>
				<view class="navrow">
					<button class="btn" @click="backHome">返回首页</button>
					<button class="btn primary" @click="start">再来一场</button>
				</view>
			</view>

			<view class="card" v-for="(it, k) in review" :key="k">
				<view class="row head">
					<text class="chip" :class="it.ok ? 'okc' : 'badc'">{{ it.ok ? '答对' : '答错' }}</text>
					<text class="chip gray">第 {{ k + 1 }} 题 · 编号 {{ it.n }} · {{ it.t }}</text>
				</view>
				<view class="stem">{{ it.q }}</view>
				<view v-for="(o, oi) in it.o" :key="oi" class="opt" :class="revClass(it, oi)">
					<text class="lt">{{ letter(oi) }}</text>
					<text class="grow">{{ o }}</text>
				</view>
				<view class="feedback" :class="it.ok ? 'ok' : 'bad'">
					你的答案：{{ it.sel ? it.sel : '未作答' }}　正确答案：{{ it.a }}
				</view>
			</view>
		</block>
	</view>
</template>

<script>
import { BANK, LETTERS, buildExam, gradeExam, isCorrect } from '../../common/quiz.js'

const TOTAL_SECONDS = 300

export default {
	data() {
		return {
			phase: 'idle',
			ids: [],
			sel: [],
			idx: 0,
			remaining: TOTAL_SECONDS,
			timer: null,
			score: { right: 0, total: 0, percent: 0 },
			review: [],
			autoSubmit: false,
			bankTotal: BANK.length,
			LETTERS
		}
	},
	computed: {
		q() {
			return this.ids.length ? BANK[this.ids[this.idx]] : BANK[0]
		},
		mmss() {
			const m = Math.floor(this.remaining / 60)
			const s = this.remaining % 60
			return (m < 10 ? '0' + m : m) + ':' + (s < 10 ? '0' + s : s)
		},
		answered() {
			return this.sel.filter((x) => x && x.length).length
		}
	},
	onUnload() {
		this.clearTimer()
	},
	onHide() {
		this.clearTimer()
	},
	onShow() {
		if (this.phase === 'running' && !this.timer) this.tickTimer()
	},
	methods: {
		letter(i) {
			return LETTERS[i]
		},
		isSel(oi) {
			const s = this.sel[this.idx] || ''
			return s.indexOf(LETTERS[oi]) >= 0
		},
		choose(oi) {
			const L = LETTERS[oi]
			const it = this.q
			if (it.t === '多选') {
				let s = this.sel[this.idx] || ''
				if (s.indexOf(L) >= 0) s = s.split('').filter((c) => c !== L).join('')
				else s = (s + L).split('').sort().join('')
				this.sel[this.idx] = s
			} else {
				this.sel[this.idx] = L
			}
		},
		prev() {
			if (this.idx > 0) this.idx--
		},
		next() {
			if (this.idx < this.ids.length - 1) this.idx++
		},
		start() {
			this.clearTimer()
			this.ids = buildExam(50)
			this.sel = this.ids.map(() => '')
			this.idx = 0
			this.remaining = TOTAL_SECONDS
			this.autoSubmit = false
			this.score = { right: 0, total: this.ids.length, percent: 0 }
			this.review = []
			this.phase = 'running'
			this.tickTimer()
		},
		tickTimer() {
			this.clearTimer()
			this.timer = setInterval(() => {
				this.remaining--
				if (this.remaining <= 0) {
					this.remaining = 0
					this.submit(true)
				}
			}, 1000)
		},
		clearTimer() {
			if (this.timer) {
				clearInterval(this.timer)
				this.timer = null
			}
		},
		askSubmit() {
			uni.showModal({
				title: '交卷',
				content: '还有 ' + (this.ids.length - this.answered) + ' 题未作答，确定交卷？',
				success: (r) => {
					if (r.confirm) this.submit(false)
				}
			})
		},
		submit(auto) {
			this.clearTimer()
			this.autoSubmit = !!auto
			this.score = gradeExam(this.ids, this.sel)
			this.review = this.ids.map((id, k) => {
				const it = BANK[id]
				return {
					n: it.n,
					t: it.t,
					q: it.q,
					o: it.o,
					a: it.a,
					sel: this.sel[k] || '',
					ok: isCorrect(it, this.sel[k])
				}
			})
			this.phase = 'done'
		},
		revClass(it, oi) {
			const L = LETTERS[oi]
			const inAns = it.a.indexOf(L) >= 0
			const inSel = (it.sel || '').indexOf(L) >= 0
			if (inAns && inSel) return 'right'
			if (inAns && !inSel) return 'miss'
			if (!inAns && inSel) return 'wrong'
			return ''
		},
		backHome() {
			uni.navigateBack({ delta: 1 })
		}
	}
}
</script>

<style scoped>
.chips { margin: 18rpx 0 24rpx; }
.hud {
	display: flex;
	align-items: center;
	background: #FFFFFF;
	border-radius: 20rpx;
	padding: 18rpx 24rpx;
	margin-bottom: 20rpx;
	box-shadow: 0 6rpx 20rpx rgba(30, 36, 48, .06);
}
.hud-time {
	font-size: 44rpx;
	font-weight: 700;
	color: #1E2430;
	letter-spacing: 2rpx;
	font-variant-numeric: tabular-nums;
}
.hud-time.low { color: #C0392B; }
.hud-mid {
	flex: 1;
	text-align: center;
	font-size: 28rpx;
	color: #5B6573;
}
.head { margin-bottom: 14rpx; flex-wrap: wrap; }
.hint { margin-top: 6rpx; }
.navrow {
	display: flex;
	gap: 18rpx;
	margin-top: 26rpx;
}
.navrow .btn { flex: 1; margin: 0; }
.grid {
	display: flex;
	flex-wrap: wrap;
	margin-top: 14rpx;
}
.cell {
	width: 60rpx;
	height: 60rpx;
	border-radius: 12rpx;
	background: #F1F3F7;
	color: #5B6573;
	display: flex;
	align-items: center;
	justify-content: center;
	font-size: 26rpx;
	margin: 0 12rpx 12rpx 0;
}
.cell.done { background: #FBEDEC; color: #8C1D18; font-weight: 600; }
.cell.cur { border: 2rpx solid #8C1D18; }
.score { text-align: center; }
.score-num {
	font-size: 96rpx;
	font-weight: 700;
	color: #8C1D18;
	line-height: 1.2;
}
.score-unit { font-size: 34rpx; margin-left: 8rpx; }
.chip.okc { background: #E8F6EE; color: #1F7A4D; font-weight: 600; }
.chip.badc { background: #FCECEA; color: #C0392B; font-weight: 600; }
</style>
