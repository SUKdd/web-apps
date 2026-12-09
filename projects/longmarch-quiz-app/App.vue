<script>
export default {
	onLaunch: function () {},
	onShow: function () {},
	onHide: function () {}
}
</script>

<style>
page {
	background: #F5F6F8;
	color: #1E2430;
	font-size: 32rpx;
	line-height: 1.6;
	font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
}
.wrap { padding: 24rpx 24rpx 60rpx; }
.card {
	background: #FFFFFF;
	border-radius: 24rpx;
	padding: 28rpx;
	margin-bottom: 24rpx;
	box-shadow: 0 6rpx 20rpx rgba(30, 36, 48, .06);
}
.muted { color: #5B6573; font-size: 26rpx; }
.section-title { font-size: 34rpx; font-weight: 700; margin: 8rpx 0 16rpx; }
.row { display: flex; align-items: center; }
.grow { flex: 1; }
.btn {
	display: flex; align-items: center; justify-content: center;
	height: 88rpx; border-radius: 18rpx; font-size: 32rpx;
	background: #FFFFFF; color: #1E2430; border: 2rpx solid #E3E7EE;
	margin: 0;
}
.btn::after { border: none; }
.btn.primary { background: #8C1D18; color: #FFFFFF; border-color: #8C1D18; font-weight: 600; }
.btn.ghost { background: #FBEDEC; color: #8C1D18; border-color: #FBEDEC; font-weight: 600; }
.btn.sm { height: 68rpx; font-size: 28rpx; padding: 0 22rpx; }
.btn[disabled] { opacity: .5; }
.chip {
	display: inline-flex; align-items: center;
	padding: 6rpx 18rpx; border-radius: 999rpx;
	font-size: 24rpx; line-height: 1.5;
	background: #EEF1F6; color: #5B6573; margin-right: 10rpx;
}
.chip.red { background: #FBEDEC; color: #8C1D18; font-weight: 600; }
.chip.gray { background: #EEF1F6; color: #5B6573; }
.stem { font-size: 34rpx; line-height: 1.65; font-weight: 600; margin: 6rpx 0 20rpx; }
.opt {
	display: flex; align-items: flex-start;
	border: 2rpx solid #E3E7EE; border-radius: 18rpx;
	padding: 24rpx 22rpx; margin-bottom: 16rpx;
	font-size: 32rpx; line-height: 1.55; background: #FFFFFF;
}
.opt .lt {
	width: 56rpx; height: 56rpx; border-radius: 50%;
	background: #F1F3F7; color: #5B6573;
	display: flex; align-items: center; justify-content: center;
	font-weight: 700; font-size: 28rpx; margin-right: 16rpx; flex: none;
}
.opt.sel { border-color: #8C1D18; background: #FBEDEC; }
.opt.sel .lt { background: #8C1D18; color: #FFFFFF; }
.opt.right { border-color: #1F7A4D; background: #E8F6EE; }
.opt.right .lt { background: #1F7A4D; color: #FFFFFF; }
.opt.wrong { border-color: #C0392B; background: #FCECEA; }
.opt.wrong .lt { background: #C0392B; color: #FFFFFF; }
.opt.miss { border-color: #1F7A4D; border-style: dashed; }
.feedback { margin-top: 8rpx; font-size: 28rpx; }
.feedback.ok { color: #1F7A4D; }
.feedback.bad { color: #C0392B; }
.ansline { margin-top: 12rpx; background: #E8F6EE; border-radius: 14rpx; padding: 16rpx 18rpx; color: #1F7A4D; font-size: 28rpx; font-weight: 600; }
.hr { height: 2rpx; background: #E3E7EE; margin: 20rpx 0; }
</style>
