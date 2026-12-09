# 如何出 APK（长征国防知识练习）

工程已经**能编译通过**（无头 vite 编译，见文末），但**打包成 APK 必须在 HBuilderX 里点**：云打包依赖你在 HBuilderX 登录 DCloud 账号、领取 appid、走 DCloud 云端构建，任何命令行/无头方式都替代不了这一步。

---

## 一、先准备

1. 装 **HBuilderX**（选「App 开发版」，不是标准版）：https://www.dcloud.io/hbuilderx.html
2. 注册并登录 **DCloud 账号**（HBuilderX 右上角头像 → 登录）。
3. 本机工程目录：
   ```
   C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\长征题库App
   ```

## 二、导入工程 + 领 appid（必须先做）

1. HBuilderX 菜单 **文件 → 导入 → 从本地目录导入**，选中上面的 `长征题库App` 文件夹。
2. 打开 `manifest.json`（双击，右侧是可视化界面）。
3. 顶部「应用名称」应已是 **长征国防知识练习**；**appid 现在是空的**，点旁边 **「重新获取」/「获取 appid」**，登录状态下会自动分配一个 `__UNI__XXXXXXX`。
   - 没有 appid 无法云打包，也无法真机调试。
   - 领到后不要再改，改一次等于换一个应用。
4. 顺便确认「应用版本名称」= `1.0.0`、「版本号」= `100`（已填好）。
5. 图标已配好：`app-plus → distribute → icons → android` 五个密度都指向 `static/icon-*.png`。HBuilderX 若提示「图标不完整」，在可视化界面里上传 `static/icon-1024.png` 让它自动裁切即可。

## 三、云打包（正式出 APK）

点击路径：

```
菜单「发行」→「原生 App - 云打包」
```

弹出的对话框按下面填：

| 字段 | 选什么 | 说明 |
|---|---|---|
| 平台 | **Android（apk）** | 要上架 Google Play 才选 aab |
| 包名（Android 包名） | 例如 `com.skdd.czgf` | **定了就不能改**，改包名等于换应用；只能用字母数字点，不能中文 |
| 证书 | **使用公共测试证书** | 自己练手/内部装就用这个，DCloud 提供，免申请 |
|  | 或 **使用自有证书** | 要长期发布/上架市场才需要：jks 文件 + 证书别名 + 密码，**证书丢了就不能再更新同一个应用** |
| 渠道 | 留空 / 默认 | 不打渠道包就留空 |
| 广告 | **不勾选** | 本工程无广告 SDK，勾了会多穿广告 SDK、影响包体和审核 |
| 打包类型 | **正式版** | 先要装到手机调试可用「自定义调试基座」，但那个不是 APK，只用于真机联调 |

填完点 **「打包」**，然后：

- 首次打包一般 **5–15 分钟**（云端排队 + 编译 + 签名），别关窗口；
- 完成后控制台会给一个**下载链接/二维码**，APK 也会落到本机 `unpackage/release/apk/` 下；
- 装到手机：扫码下载，或数据线拷 APK 手动安装（需允许「安装未知来源应用」）。

## 四、这些步骤无头做不了，必须你在 HBuilderX 点

| 步骤 | 为什么做不了 |
|---|---|
| 登录 DCloud 账号 | 要人工扫码/输密码 |
| 获取 appid | 依赖登录态，由 DCloud 分配 |
| 云打包（发行→原生 App-云打包） | 云端构建 + 签名，必须由 HBuilderX 发起 |
| 生成/选择证书 | 公共测试证书要登录领取；自有证书要你提供 jks |
| 装到真机、看实际效果 | 需要手机 |
| 上架应用市场（可选） | 需要开发者账号与资质 |

命令行能做的只有一件事：**验证工程能不能编译**（已做，见文末）。

## 五、已经替你验证过的

- 无头编译通过：`✓ 16 modules transformed` / `✓ built in 5.04s`，产物在 `dist/`，题库 308 条全部进了 `dist/app-service.js`。
- 4 个页面路径都在 `pages.json` 且都有对应 `.vue`。
- `manifest.json` 合法 JSON，`permissions: []`（**未申请任何 Android 权限**，包括网络权限）。
- 源码 0 个外部 URL、0 处 `uni.request/fetch/XMLHttpRequest`，完全离线。
- 图标 7 个尺寸实测像素正确（48/72/96/144/192/512/1024）。

> 备注：DCloud 云打包会按平台基线补最基础的权限声明（如网络访问），这是打包器行为，不是本工程申请的；本工程没有定位、相机、存储、通讯录等任何敏感权限。

## 六、想自己重跑编译验证

PowerShell（路径按本机 HBuilderX 安装位置）：

```powershell
$env:UNI_INPUT_DIR='C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\长征题库App'
$env:UNI_OUTPUT_DIR="$env:UNI_INPUT_DIR\unpackage\dist\build\app-plus"
$env:UNI_PLATFORM='app'
$env:UNI_CLI_CONTEXT='D:\HBuilderX\plugins\uniapp-cli-vite'
$env:NODE_ENV='production'
Set-Location 'D:\HBuilderX\plugins\uniapp-cli-vite'
& 'D:\HBuilderX\plugins\node18\node.exe' 'node_modules/vite/bin/vite.js' build --config vite.config.js --logLevel info
```

看到 `✓ built in ...` 即通过；`dist/` 是编译产物，可随时删，不影响工程。
