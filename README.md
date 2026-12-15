# 玩枪我最6 · 离线复活版（恢复思路）

原游戏是微信小游戏「玩枪我最6」（安卓包名 `com.potatoplay.mergeguns`，1.1.6）。停服后，
PLAY68 SDK 的登录页、广告平台、云端存档接口都失效了，游戏卡在「登陆失败」进不去。

做这个纯属**回忆童年**——把小时候玩过的东西再打开看看。

这个仓库记录的是**恢复思路**：怎么把一个已经断网的 H5 壳游戏，一步步定位到卡点，
再把依赖外部服务的部分替换成本地实现。

## 恢复思路

整体三步走：**先看它想干什么，再找它卡在哪，最后把外部依赖换成本地**。

### 1. 它其实没死，只是断了

先确认服务端是不是真的没了。实测 `mg.h5haha.com` 的域名还活着、接口能响应，
只是 **TLS 证书过期**——所以普通请求直接报证书错误。这说明问题不在「服务器倒闭」，
而在**客户端不能接受这个证书**，方向就不必是重写游戏。

### 2. 卡点在哪一层

游戏是 Cocos Creator 打包的 H5（`assets/src/project.js` + `res/import` 资源包），
外面套着原生 WebView 壳和 PLAY68 SDK。逐层排查后发现：

- 存档走 `mg.h5haha.com` 的 01/02/03 三个接口 → 改成读写本地
- 真正的拦截在 `sdk.app.min.js` 的 `init()`：`playerLogin` 初始为 false，
  于是必然拉起内置 WebView 登录页（指向已失效的 `sdk.fb.h5haha.com`），
  页面打不开就弹「登陆失败」——这是**原生层**弹的，改游戏 JS 管不到
- 安卓壳的 `MainActivity` 没声明 `screenOrientation`，平板按横屏拉起竖屏游戏，画面转 90°
  （设计分辨率 640×1136，`index.html` 里写的是 portrait）

关键教训：**弹窗是原生层的，不是游戏的**，所以补丁要打在 SDK 桥那一层。

### 3. 把外部依赖换成本地

| 层 | 问题 | 处理 |
|---|---|---|
| 原生壳 | 没写 screenOrientation，平板横屏拉起竖屏游戏 | manifest 里给 `MainActivity` 补 `screenOrientation=portrait` |
| SDK 桥 `sdk.app.min.js` | `init()` 必进登录 → 拉起已失效的 WebView | `init/startLogin` 直接回调游客登录成功，并通知原生 `hideWebView()` |
| 游戏 JS `project.js` | 存档走 `mg.h5haha.com` | 改成本地存档 + 本地 uid |
| 广告 | 视频/插屏/横幅请求已失效平台 | 全部关闭 |
| 音频 | WebView 没拿到音频焦点，音量键识别不到 App | 首次触摸 resume AudioContext，音量检查 |
| 打包 | `resources.arsc` 被压缩，Android 11+ 拒装 | 不压缩 + 4 字节对齐 + 自签名 |

## 目录

```
patched/    补丁后新增的文件（自己写的离线补丁，不含原游戏代码）
  assets/src/offline_guard.js
  assets/src/offline_portrait.js
  assets/src/offline_login.html
scripts/    补丁脚本（对解包后的 APK 应用）
  patch_sdk.py      SDK 桥离线化
  patch2.py         广告/存档补丁
  clean_project.py  清理 project.js
  align.py          打包 4 字节对齐
```

**本仓库不包含原游戏的任何源码或打包产物**（`project.js`、`sdk.app.min.js`、
APK 等均不在此）。要复现，需要自备原版 APK，按上面思路与脚本自行应用，
只保留自己写的补丁与思路记录。

> 说明：原游戏是微信小游戏「玩枪我最6」，版权归原厂所有；本仓库是个人回忆存档与研究记录。
> 如需使用原游戏代码，请自行从合法渠道获取原版。

## 重建流程

1. 拿到原版 APK（本仓库不提供；请从合法渠道获取原版）
2. 解包，把解出的 `assets/`、`AndroidManifest.xml` 作为起点
3. 应用 `scripts/` 里的补丁
4. 重新压缩：`resources.arsc` 不压缩 + 所有 STORED 条目 4 字节对齐
5. `apksigner` 自签名（签名密钥留在本机，**不进仓库**）

## 警告

- **仅在私人设备上运行**，其他环境不保证。这是把第三方游戏改成离线版的研究记录，
  游戏素材版权归原厂所有，仅供个人学习/存档，请勿分发或商用。
- 签名密钥不随仓库分发；自己重签的包不能覆盖别人装的版本，需要先卸载旧版。
- 打补丁后的包切断了联网、广告与内购，行为与原版不同；不保证在其他机型、
  系统版本或渠道包上能跑。出问题自担。
- 本仓库**不含** APK 成品、原版 APK、原游戏源码与签名密钥。
