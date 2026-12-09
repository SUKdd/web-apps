<template>
	<view class="wrap">
		<view class="card">
			<view class="row top">
				<view class="grow">
					<view class="section-title">刷题模式</view>
					<view class="muted">{{ scopeText }} · 已答 {{ answeredCount }} / {{ list.length }}</view>
				</view>
				<button class="btn sm ghost" @click="toggleScope">{{ mode === 'all' ? '只练错题' : '练全部' }}</button>
			</view>
			<view class="row tools">
				<text class="chip gray">第 {{ pos + 1 }} / {{ list.length }} 题</text>
				<text class="chip red" v-if="wrongCount">错题本 {{ wrongCount }} 题</text>
				<text class="grow"></text>
				<text class="link" @click="clearWrong">清空错题本</text>
			</view>
		</view>

		<view class="card" v-if="q">
			<view class="row head">
				<text class="chip red">{{ q.t }}</text>
				<text class="chip gray">编号 {{ q.n }}</text>
				<text class="chip gray" v-if="inWrong">已在错题本</text>
			</view>
			<view class="stem">{{ q.q }}</view>

			<view
				v-for="(o, oi) in q.o"
				:key="oi"
				class="opt"
				:class="optClass(oi)"
				@click="choose(oi)"
			>
				<text class="lt">{{ letter(oi) }}</text>
				<text class="grow">{{ o }}</text>
			</view>

			<view v-if="q.t === '多选' && pick && !isChecked" class="navrow">
				<button class="btn primary" @click="checkMulti">提交本题</button>
			</view>

			<view v-if="isChecked" class="feedback" :class="ok ? 'ok' : 'bad'">
				{{ ok ? '答对了' : '答错了' }}　你选：{{ pick || '未作答' }}　正确答案：{{ q.a }}
			</view>
			<view v-if="isChecked && q.e" class="ansline">解析：{{ q.e }}</view>
			<view v-if="isChecked" class="row markrow">
				<button class="btn sm" @click="toggleWrong">{{ inWrong ? '移出错题本' : '加入错题本' }}</button>
			</view>

			<view class="navrow">
				<button class="btn" :disabled="pos === 0" @click="prev">上一题</button>
				<button class="btn primary" :disabled="pos >= list.length - 1" @click="next">下一题</button>
			</view>
		</view>

		<view class="card" v-else>
			<view class="section-title">没有可练的题</view>
			<view class="muted">错题本是空的，先切回「练全部」答几道题吧。</view>
		</view>
	</view>
</template>

<script>
import { BANK, LETTERS, isCorrect } from '../../common/quiz.js'

const KEY = 'cz_wrong_v1'

export default {
	data() {
		return {
			mode: 'all',
			list: [],
			pos: 0,
			picks: {},
			ansMap: {},
			wrong: [],
			LETTERS
		}
	},
	computed: {
		q() {
			return this.list.length ? BANK[this.list[this.pos]] : null
		},
		pick() {
			if (!this.q) return ''
			return this.picks[this.q.n] || ''
		},
		isChecked() {
			if (!this.q) return false
			return !!this.ansMap[this.q.n]
		},
		ok() {
			return this.q ? isCorrect(this.q, this.pick) : false
		},
		inWrong() {
			return this.q ? this.wrong.indexOf(this.q.n) >= 0 : false
		},
		answeredCount() {
			return this.list.filter((i) => this.ansMap[BANK[i].n]).length
		},
		wrongCount() {
			return this.wrong.length
		},
		scopeText() {
			return this.mode === 'all' ? '全部题目' : '只练错题'
		}
	},
	onLoad() {
		const saved = uni.getStorageSync(KEY)
		this.wrong = Array.isArray(saved) ? saved.slice() : []
		this.buildList()
	},
	methods: {
		letter(i) {
			return LETTERS[i]
		},
		buildList() {
			if (this.mode === 'wrong') {
				const ns = this.wrong
				this.list = BANK.map((it, i) => i).filter((i) => ns.indexOf(BANK[i].n) >= 0)
			} else {
				this.list = BANK.map((it, i) => i)
			}
			if (this.pos >= this.list.length) this.pos = 0
		},
		toggleScope() {
			this.mode = this.mode === 'all' ? 'wrong' : 'all'
			this.pos = 0
			this.buildList()
		},
		choose(oi) {
			if (!this.q) return
			if (this.isChecked) return
			const L = LETTERS[oi]
			if (this.q.t === '多选') {
				let s = this.picks[this.q.n] || ''
				if (s.indexOf(L) >= 0) s = s.split('').filter((c) => c !== L).join('')
				else s = (s + L).split('').sort().join('')
				this.picks[this.q.n] = s
			} else {
				this.picks[this.q.n] = L
				this.checkMulti()
			}
		},
		checkMulti() {
			const it = this.q
			if (!it) return
			const s = this.picks[it.n] || ''
			if (!s) return
			this.ansMap[it.n] = true
			if (!isCorrect(it, s)) {
				if (this.wrong.indexOf(it.n) < 0) {
					this.wrong.push(it.n)
					uni.setStorageSync(KEY, this.wrong)
				}
			}
		},
		optClass(oi) {
			const L = LETTERS[oi]
			const s = this.pick
			if (!this.isChecked) {
				return s.indexOf(L) >= 0 ? 'sel' : ''
			}
			const inAns = this.q.a.indexOf(L) >= 0
			const inSel = s.indexOf(L) >= 0
			if (inAns && inSel) return 'right'
			if (inAns && !inSel) return 'miss'
			if (!inAns && inSel) return 'wrong'
			return ''
		},
		toggleWrong() {
			const n = this.q.n
			const k = this.wrong.indexOf(n)
			if (k >= 0) this.wrong.splice(k, 1)
			else this.wrong.push(n)
			uni.setStorageSync(KEY, this.wrong)
			if (this.mode === 'wrong') this.buildList()
		},
		clearWrong() {
			if (!this.wrong.length) {
				uni.showToast({ title: '错题本已是空的', icon: 'none' })
				return
			}
			uni.showModal({
				title: '清空错题本',
				content: '将删除 ' + this.wrong.length + ' 道错题记录，确定？',
				success: (r) => {
					if (!r.confirm) return
					this.wrong = []
					uni.removeStorageSync(KEY)
					this.buildList()
					uni.showToast({ title: '已清空', icon: 'none' })
				}
			})
		},
		prev() {
			if (this.pos > 0) this.pos--
		},
		next() {
			if (this.pos < this.list.length - 1) this.pos++
			else uni.showToast({ title: '已经是最后一题', icon: 'none' })
		}
	}
}
</script>

<style scoped>
.top { align-items: flex-start; }
.tools { margin-top: 16rpx; flex-wrap: wrap; }
.link { color: #8C1D18; font-size: 26rpx; }
.head { margin-bottom: 14rpx; flex-wrap: wrap; }
.navrow {
	display: flex;
	gap: 18rpx;
	margin-top: 26rpx;
}
.navrow .btn { flex: 1; margin: 0; }
.markrow { margin-top: 18rpx; }
</style>
