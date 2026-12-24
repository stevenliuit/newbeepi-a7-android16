# 测试记录 / Testing notes

## 已在实机验证（TV 产品，build11/12/13）

* 开机进入 Android，`sys.boot_completed=1`，默认 `zh-CN` / `Asia/Shanghai`。
* 全刷 build12 后系统正常启动；Google TV 桌面 + 开机向导 + Play 商店（`com.android.vending`）
  可打开，已通过 Play 商店安装应用。
* **国内 NTP/联网探测**：旧版手工设置 `settings put global ntp_server ...` / `captive_portal_*`
  可立即生效（WiFi `VALIDATED`，不再被 `NETWORK_SELECTION_DISABLED_NO_INTERNET_PERMANENT` 永久禁用）；
  build11 起已写入 ROM 默认值（TV：framework overlay + `NewBeePiNetworkStackOverlay`；
  平板：`RkFwResOverlayVendor`）。
* **媒体中心**：build11 起使用 `BroadcastController` 兼容补丁，`MediaCenter` 不再因
  `RECEIVER_EXPORTED` 崩溃。
* **Google 助理**：
  * 未授 `RECORD_AUDIO` 时日志：`#launchVoiceInteraction not allowed to record audio.`，
    随后启动 `REQUEST_PERMISSIONS` 失败（`ActivityNotFoundException` / `START_CANCELED -91`）。
  * `pm grant com.google.android.katniss android.permission.RECORD_AUDIO` 后助理界面能正常打开
    （"请问我一个问题，或尝试任一个建议"）。build13 已带默认授权。
  * 板卡无麦克风：`AudioFlinger: read failed: framesRead=-38`（ENOSYS），遥控器 `HasMic: false`，
    因此语音输入不可用，只能文字搜索；需 USB 麦克风（USB Host 模式）或蓝牙带麦设备。
* **USB OTG 角色切换**（平板与 TV 共用驱动/HAL）：Device 模式 ADB 可用；
  TV 设置切换 Host 后 `role=host`、`vcc5v0_host` 5V、xHCI 初始化、`dumpsys usb` 显示
  `dfp/source/host`；重启后保持；切回 Device 后 ADB 恢复。
* **WiFi AIC8800**（2.4G/5G）、**蓝牙**、**eth0/eth1** 已验证工作。
* **开机时序**（build12 实测 dmesg/logcat）：U-Boot 与内核 logo 均为 1920x1080@60 且同一张
  `logo_kernel.bmp`；SurfaceFlinger 约 5.2 s 启动、bootanim 约 5.5 s 接管显示；
  屏幕模式 1920x1080 与 logo 一致（黑闪来自原厂 bootanimation，见 CHANGES 第 11 节）。

## build16 相关实测

* **首次开机擦除数据**：向 `misc` 写入 `boot-recovery` + `recovery --wipe_all` 后 `adb reboot`，
  实测 6 s 进入 recovery，约 35 s 完成 `/data` 重新格式化（make_f2fs -t 0，无 trim 卡死）、
  清零 `/frp`、清 BCB，然后自动重启进 Android，`pm list packages -3` 为空、`misc` 已清零。
  build16 起 `mkimage.sh` 打包原厂 `rkst/Image/misc.img`（含该 BCB），**整包刷机后第一次开机即恢复出厂**。
* **4K 分辨率**：`vendor.hwc.enable_display_configs=true` + 重启 hwcomposer 后
  `dumpsys display` 列出 3840x2160@60.02 等全部模式；`set-user-preferred-display-mode 3840 2160 60.024754 0 true`
  成功将 `activeMode` 切到 `3840x2160@60.02`（逻辑 UI 保持 `Override size: 1920x1080`）。
* **开机动画**：build16 恢复原厂动画帧的原始 543x143 尺寸（不再放大），首帧仍为内核 logo 并淡出。

## build15 新增（已单测 / 待刷机确认）

* `NewBeePiAllApps`（`com.newbeepi.allapps`）：单独 `adb install` 后启动正常，界面显示
  "全部应用 / 9 个应用"，正确列出 计算器、媒体中心、**萌新桌面**（只有 LAUNCHER 的第三方桌面）、
  设置、图库、文件、文件管理器+、音乐、Play 商店（`uiautomator` 实测）。
* `TvFrameworkOverlay.apk` 已包含 `config_longPressOnPowerBehavior=1` 和
  `config_globalActionsList=[power,restart,standby]`（`aapt2 dump resources` 确认），
  长按电源键菜单需刷 build15 后实机确认。
* 待机/蓝牙唤醒：短按电源键实测进入 `Asleep`，WiFi early suspend，蓝牙保持 ON
  （`dumpsys bluetooth_manager` 仍为 `state: ON`）；待机下蓝牙遥控按键唤醒需用实际遥控器确认。

## 待验证 / 未完成

* build14 无缝 bootanimation（已改源码，未编译/未刷机验证）。
* recovery `--wipe_all` 恢复出厂端到端复测（修复已入 recovery 镜像，因板上仍有旧数据/应用，
  恢复出厂会清 `/data`，按需执行）。
* 电视端 Google 助理语音输入（缺麦克风硬件）。
* 平板固件实机回归（build 时间 20261223-161955）。
