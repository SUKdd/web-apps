<template>
	<view class="wrap">
		<view class="hero card">
			<view class="hero-title">长征国防知识练习</view>
			<view class="hero-sub">题库 308 题全部内置 · 完全离线 · 不联网</view>
			<view class="stats">
				<view class="stat">
					<text class="num">{{ stats.total }}</text>
					<text class="lbl">总题量</text>
				</view>
				<view class="stat">
					<text class="num">{{ stats['单选'] }}</text>
					<text class="lbl">单选题</text>
				</view>
				<view class="stat">
					<text class="num">{{ stats['多选'] }}</text>
					<text class="lbl">多选题</text>
				</view>
				<view class="stat">
					<text class="num">{{ stats['判断'] }}</text>
					<text class="lbl">判断题</text>
				</view>
			</view>
		</view>

		<view class="entry card" v-for="(m, i) in modes" :key="i" @click="open(m.url)">
			<view class="entry-ico" :style="{ background: m.bg, color: m.fg }">{{ m.ico }}</view>
			<view class="grow">
				<view class="entry-name">{{ m.name }}</view>
				<view class="muted">{{ m.desc }}</view>
			</view>
			<view class="arrow">›</view>
		</view>

		<view class="card tips">
			<view class="section-title">怎么用</view>
			<view class="tip-line">① 模考：随机 50 题，5 分钟，交卷即出分数与逐题对错。</view>
			<view class="tip-line">② 刷题：按编号顺序过全库，答错自动进错题本。</view>
			<view class="tip-line">③ 速查：打几个字就出答案，答案默认显示，可开「隐藏答案」自测。</view>
			<view class="hr"></view>
			<view class="muted">数据全部在本机，不上传、不联网。</view>
		</view>
	</view>
</template>

<script>
import { TYPE_TOTAL } from '../../common/quiz.js'

export default {
	data() {
		return {
			stats: TYPE_TOTAL,
			modes: [
				{
					name: '模拟考场',
					desc: '随机 50 题 · 5 分钟 · 自动交卷',
					url: '/pages/exam/exam',
					ico: '考',
					bg: '#FBEDEC',
					fg: '#8C1D18'
				},
				{
					name: '刷题模式',
					desc: '顺序过全库 · 即时对错 · 错题本',
					url: '/pages/practice/practice',
					ico: '练',
					bg: '#E8F6EE',
					fg: '#1F7A4D'
				},
				{
					name: '速查答案',
					desc: '边打边出答案 · 可隐藏答案自测',
					url: '/pages/lookup/lookup',
					ico: '查',
					bg: '#FCF3E2',
					fg: '#8A6414'
				}
			]
		}
	},
	methods: {
		open(url) {
			uni.navigateTo({ url })
		}
	}
}
</script>

<style scoped>
.hero-title {
	font-size: 42rpx;
	font-weight: 700;
	color: #8C1D18;
}
.hero-sub {
	margin-top: 8rpx;
	font-size: 26rpx;
	color: #5B6573;
}
.stats {
	display: flex;
	margin-top: 24rpx;
	background: #F7F8FB;
	border-radius: 18rpx;
	padding: 20rpx 0;
}
.stat {
	flex: 1;
	display: flex;
	flex-direction: column;
	align-items: center;
}
.num {
	font-size: 42rpx;
	font-weight: 700;
	color: #1E2430;
}
.lbl {
	font-size: 24rpx;
	color: #5B6573;
	margin-top: 4rpx;
}
.entry {
	display: flex;
	align-items: center;
}
.entry-ico {
	width: 88rpx;
	height: 88rpx;
	border-radius: 20rpx;
	display: flex;
	align-items: center;
	justify-content: center;
	font-size: 34rpx;
	font-weight: 700;
	margin-right: 22rpx;
	flex: none;
}
.entry-name {
	font-size: 34rpx;
	font-weight: 600;
}
.arrow {
	font-size: 42rpx;
	color: #B6BFCB;
	padding-left: 10rpx;
}
.tip-line {
	font-size: 28rpx;
	color: #3B4452;
	margin: 10rpx 0;
	line-height: 1.6;
}
</style>
