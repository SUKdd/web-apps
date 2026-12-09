<template>
	<view class="wrap">
		<view class="card">
			<textarea
				class="lkinput"
				v-model="kw"
				:focus="focus"
				:maxlength="-1"
				:auto-height="true"
				:adjust-position="true"
				placeholder="粘贴题干，或只打几个关键词，自动出答案"
				placeholder-class="ph"
				@input="onInput"
				@compositionstart="onCompStart"
				@compositionend="onCompEnd"
			></textarea>
			<view class="row tools">
				<button class="btn sm" @click="doSearch">查</button>
				<button class="btn sm" @click="clearAll">清空</button>
				<text class="grow"></text>
				<text class="switch-label">隐藏答案</text>
				<switch :checked="hide" color="#8C1D18" style="transform: scale(.8)" @change="onHideChange" />
			</view>
			<view class="muted meta" v-if="metaLine">{{ metaLine }}</view>
		</view>

		<view class="card" v-for="(r, k) in results" :key="k">
			<view class="row head">
				<text class="chip red">{{ r.it.t }}</text>
				<text class="chip gray">编号 {{ r.it.n }}</text>
				<text class="grow"></text>
				<text class="pct">匹配度 {{ r.pct }}%</text>
				<button class="btn sm copy" @click="copyAns(r.it.a)">复制答案</button>
			</view>
			<view class="stem">{{ r.it.q }}</view>
			<view v-for="(o, oi) in r.it.o" :key="oi" class="opt" :class="{ right: showRight(r.it, oi) }">
				<text class="lt">{{ letter(oi) }}</text>
				<text class="grow">{{ o }}</text>
			</view>
			<view v-if="!hide" class="ansline">正确答案 {{ r.it.a }}　{{ ansText(r.it) }}</view>
			<view v-if="!hide && r.it.e" class="ansline">解析：{{ r.it.e }}</view>
		</view>

		<view class="card hint-card" v-if="!results.length && kw.trim() && searched">
			<view class="muted">没找到，试试少打几个字、或换个关键词。</view>
		</view>
		<view class="card hint-card" v-if="!kw.trim()">
			<view class="muted">输入题干或关键词，自动出答案。</view>
		</view>
	</view>
</template>

<script>
import { BANK, LETTERS, lookup, ansTextOf } from '../../common/quiz.js'

export default {
	data() {
		return {
			kw: '',
			results: [],
			hide: false,
			focus: true,
			composing: false,
			timer: null,
			ms: 0,
			searched: false,
			metaMs: 0
		}
	},
	computed: {
		metaLine() {
			if (!this.searched || !this.kw.trim()) return ''
			return this.ms ? '检索耗时 ' + this.ms.toFixed(1) + ' ms' : ''
			}
	},
	onUnload() {
		this.clearTimer()
	},
	methods: {
		letter(i) {
			return LETTERS[i]
		},
		ansText(it) {
			return ansTextOf(it)
		},
		showRight(it, oi) {
			if (this.hide) return false
			return it.a.indexOf(LETTERS[oi]) >= 0
		},
		clearTimer() {
			if (this.timer) {
				clearTimeout(this.timer)
				this.timer = null
			}
		},
		schedule(ms) {
			this.clearTimer()
			this.timer = setTimeout(() => {
				this.timer = null
				this.doSearch()
			}, ms)
		},
		onInput(e) {
			this.kw = e && e.detail ? e.detail.value : this.kw
			if (this.composing) return
			this.schedule(80)
		},
		onCompStart() {
			this.composing = true
			this.clearTimer()
		},
		onCompEnd(e) {
			this.composing = false
			if (e && e.detail && e.detail.value !== undefined) this.kw = e.detail.value
			this.schedule(80)
		},
		onHideChange(e) {
			this.hide = e.detail.value
		},
		doSearch() {
			this.clearTimer()
			const raw = String(this.kw || '')
			if (!raw.trim()) {
				this.results = []
				this.ms = 0
				this.searched = false
				return
			}
			const res = lookup(raw, 3)
			this.results = res.results.map((r) => ({ it: BANK[r.i], pct: Math.round(r.s * 100) }))
			this.ms = res.ms
			this.searched = true
		},
		clearAll() {
			this.kw = ''
			this.results = []
			this.ms = 0
			this.searched = false
			this.focus = true
		},
		copyAns(a) {
			uni.setClipboardData({
				data: a,
				success: () => {
					uni.showToast({ title: '已复制 ' + a, icon: 'none' })
				}
			})
		}
	}
}
</script>

<style scoped>
.lkinput {
	width: 100%;
	box-sizing: border-box;
	min-height: 120rpx;
	max-height: 320rpx;
	background: #F7F8FB;
	border: 2rpx solid #E3E7EE;
	border-radius: 18rpx;
	padding: 20rpx 22rpx;
	font-size: 32rpx;
	line-height: 1.6;
}
.ph { color: #98A2B3; }
.tools {
	margin-top: 18rpx;
	gap: 14rpx;
	align-items: center;
}
.tools .btn { margin: 0; }
.switch-label { font-size: 26rpx; color: #5B6573; margin-right: 4rpx; }
.meta { margin-top: 10rpx; }
.head { flex-wrap: wrap; margin-bottom: 12rpx; }
.pct { font-size: 26rpx; color: #8A6414; margin-right: 12rpx; }
.copy { flex: none; }
.hint-card { text-align: center; padding: 40rpx 28rpx; }
</style>
