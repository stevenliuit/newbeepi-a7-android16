# 修改说明 / Change log by topic

每一项修改都标注了位置（`overlay/...` 表示新增/覆盖文件，`patches/...` 表示 git patch）。

---

## 1. 板级支持（RK3576 NewBeePi A7）

**位置**：`overlay/device/rockchip/rk3576/`（整目录均为新增，SDK 中没有）

* `device/rockchip/rk3576/BoardConfig.mk`、`device.mk`、`init.rk3576.rc`、`init.gki.rc`、
  `overlay/`（默认壁纸、power_profile）、`overlay_vendor/`（`RkFwResOverlay_rk3576`）、
  `sepolicy_vendor/`、`bluetooth/`、`package_performance.xml`、`public.libraries.txt`、
  `wake_lock_filter.xml`。
* 两个产品目录：
  * `rk3576_newbeepi_a7/` — 平板。
  * `rk3576_newbeepi_a7_tv/` — Android TV：`TARGET_BOARD_PLATFORM_PRODUCT := atv`、
    `PRODUCT_CHARACTERISTICS := tv`、`BOARD_USE_ROCKCHIP_ATV_AUDIO_POLICY := false`、
    `PRODUCT_LOCALES := zh_CN en_US`、`persist.sys.locale=zh-CN`、
    `persist.sys.timezone=Asia/Shanghai`、`persist.vendor.usb_mode=device` 等。
* 默认语言 `zh-CN`、时区 `Asia/Shanghai` 在两个产品中都设置。

---

## 2. USB OTG 角色切换（Device/ADB ↔ Host）

**目标**：OTG0 默认作为设备（ADB 可用）；可在 TV 设置中切到 Host（U 盘/键鼠/麦克风），
重启后保持上次模式；框架 `UsbPortStatus` 与真实内核状态一致。

| 位置 | 修改 |
|---|---|
| `patches/kernel-6.12.patch` | `arch/arm64/boot/dts/rockchip/rk3576-newbeepi-a7.dts`：DWC3 OTG 配 `usb-role-switch`、`role-switch-default-mode = "peripheral"`、`allow_userspace_control`、`u2phy0_otg` 的 `vbus-supply = <&vcc5v0_host>`；`drivers/usb/dwc3/drd.c` 放开角色切换 |
| `patches/hardware_rockchip_usb_usb.patch` | `Usb.cpp`（+140 行）：切角色后轮询内核 `usb_role` sysfs 直到生效再通知框架；正确上报 `UsbPortStatus`（`power_role/data_role/current_mode`）；持久化 `persist.vendor.usb_mode`，开机按持久化值恢复角色 |
| `patches/packages_apps_TvSettings.patch` + `overlay/packages/apps/TvSettings/...` | 新增 `UsbModeFragment`（`Settings/src/com/android/tv/settings/system/UsbModeFragment.java`）与 `res/xml/usb_mode.xml`，在 `device.xml` / `device_two_panel.xml` 加入口；声明并白名单 `MANAGE_USB` 权限；新的中英文字符串 |
| `patches/packages_apps_Settings.patch` | `ConnectedUsbDeviceUpdater`：USB 偏好项常驻显示当前 USB 模式摘要（Host / Device），不再因未连接设备而隐藏；文案统一为 "USB Host mode / Device / ADB mode" |
| `patches/device_rockchip_common.patch` | `sepolicy/vendor/hal_usb_impl.te`（sysfs 读写）、`init.te`（`sysfs_usb`）、`property_contexts`（`persist.vendor.usb_mode`）、`rootdir/ueventd.rockchip.rc` |

验证：Device 模式 ADB 可用、`vcc5v0_host=disabled`；切 Host 后 `role=host`、
`vcc5v0_host` 使能 5V、xHCI 初始化、`dumpsys usb` 显示 `dfp/source/host`；重启后保持 Host；
切回 Device 后 ADB 恢复。

---

## 3. Recovery / 恢复出厂（eMMC discard 卡死修复）

**现象**：RK3576 eMMC 上 `BLKSECDISCARD` / `f2fs trim` 会卡在 `mmc_poll_for_busy`；
另外原厂 `misc.img` 里写死了 `boot-recovery --wipe_all`，整包刷机后每次开机都会进 recovery。

| 位置 | 修改 |
|---|---|
| `patches/bootable_recovery.patch` (`recovery_utils/roots.cpp`) | 禁用 metadata 加密分区的 `wipe_block_device`(`BLKSECDISCARD`) 分支，直接走 `make_f2fs`；`/frp` 用普通写循环清零；`make_f2fs` 增加 `-t 0` 关闭 trim |
| `patches/system_extras.patch` (`ext4_utils/wipe.cpp`) | `wipe_block_device()` 改为普通写零清掉文件系统头，不再调用 `BLKSECDISCARD`/`BLKDISCARD` |
| `patches/external_f2fs-tools.patch` (`lib/libf2fs.c`) | 默认 `c.trim = 0`，覆盖 vold / recovery 里的所有 `make_f2fs` 调用路径 |

> **关于首次开机清空数据**：`device/rockchip/common/mkimage.sh`/`mkimage_ab.sh` 保持打包原厂
> `rkst/Image/misc.img`（内含 `boot-recovery` + `recovery\n--wipe_all`），因此整包刷机后第一次
> 开机进入 recovery 自动执行 `--wipe_all`（格式化 `/data`、清零 `/frp`、清 BCB 后重启进入
> Android），即"刷机后恢复出厂"。build15 及之前曾改为全零 `misc_data.img` 以避免 wipe 卡死；
> 在 recovery/f2fs 修复完成后，build16 已改回原厂 `misc.img`（已实测：recovery 约 35 秒完成
> wipe 并正常重启，`misc` BCB 清空、无第三方应用残留）。
> 若刷机后想**保留数据**，可用 `upgrade_tool`/RKDevTool 的跳过 misc 或只刷 system/product 等分区。

---

## 4. SELinux / RKNN / 系统框架兼容

* **TV 启动循环修复**：`patches/device_rockchip_common.patch` (`modules/android_sepolicy.mk`) —
  `SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS += device/rockchip/sys_sepolicy/system_ext/private`
  （原为 `?=` 在 atv 产品下被覆盖/为空，缺少 `magic_boost_service`、`rkbox_management` 规则导致
  system_ext 服务反复重启）。
* **RKNN 保持启用**：`modules/rknn.mk` 改为 `rknn_server + librknnrt + librknnrt.vendor`；
  `sepolicy/rknn/{file_contexts,rknn_server.te}`、新增 `rknpu_device.te`、
  `rootdir/ueventd.rockchip.rc` `/dev/rknpu 0666`。
* **AIC8800 蓝牙**：`sepolicy/vendor/hal_bluetooth_default.te` 增加 sysfs/device 读写权限。
* **TV SystemUI**：`patches/packages_apps_TvSystemUI.patch`
  `TvSysUIComponent.kt` 增加 `PCModeQSModule::class`（Android 16 ATV Dagger 编译修复）。
* **ATV 音频策略**：`patches/device_rockchip_common.patch` (`modules/audio.mk`) —
  仅当 `BOARD_USE_ROCKCHIP_ATV_AUDIO_POLICY != false` 时启用 Rockchip 旧版 ATV audio policy
  （其 `ATVAudioPolicyManager.cpp` 不兼容 Android 16 的 `AudioPolicyManager`）。
* **老应用动态广播兼容**：`patches/frameworks_base.patch`
  `BroadcastController.java` — 动态广播导出标志要求改为按**调用方包名**的 targetSdk 判断
  （原来按 uid 查 compat，共享 `android.uid.system` 的老应用会被平台包 targetSdk 连累）。
  修复 Rockchip `MediaCenter`（`targetSdk 28`, `sharedUserId=android.uid.system`）启动即崩
  `SecurityException: One of RECEIVER_EXPORTED or RECEIVER_NOT_EXPORTED should be specified`，
  以及 AOSP `Gallery2` 的同类问题。
* **其它**：`rootdir/init.insmod.cfg` 改为加载 `aic8800_bsp` / `aic8800_btlpm` / `aic8800_fdrv`。

---

## 5. Kernel 6.12

| 位置 | 内容 |
|---|---|
| `overlay/kernel-6.12/arch/arm64/boot/dts/rockchip/rk3576-newbeepi-a7.dts` | 新增板级 DTS（从 Linux 6.18 移植并适配 Rockchip 6.12 内核）：VOP2/HDMI、eMMC HS400、USB OTG、WiFi SDIO、风扇、LED、电源/PMIC 等 |
| `patches/kernel-6.12.patch` | DTS `Makefile` 加入新板、`drivers/usb/dwc3/drd.c` 角色切换、AIC8800 驱动更新（`aic_load_fw` 删除，新增 `aic8800_bsp`/`aic8800_btlpm`，`aic8800_fdrv` USB 等修改） |
| `overlay/kernel-6.12/kernel/configs/rk3576-newbeepi-a7.config` | 配置片段：AIC8800 WiFi/BT、PWM 风扇、LED 等 |
| `overlay/kernel-6.12/drivers/net/wireless/rockchip_wlan/aic8800/**` | 新增的驱动源码文件（`aic8800_bsp`、`aic8800_btlpm`、`aic8800_fdrv` 未跟踪源码） |
| `overlay/kernel-6.12/logo.bmp`, `logo_kernel.bmp` | 新开机 logo（1672x941，24bpp，U-Boot 与内核共用同一张图） |

---

## 6. U-Boot

`overlay/u-boot/`：

* `configs/rk3576-newbeepi-a7_defconfig` — 基于 `rk3576` 的板级 defconfig（DRM logo、HDMI QP、
  RockUSB/fastboot 等）。
* `arch/arm/dts/rk3576-newbeepi-a7-u-boot.dtsi` — U-Boot 附加节点（eMMC/SD、UART、PMIC 等）。
* `dts/upstream/src/arm64/rockchip/rk3576-newbeepi-a7.dts` — U-Boot 控制设备树。

U-Boot 会把 `logo.bmp`/`logo_kernel.bmp` 以及选定的显示模式（`video,hdisplay=1920`、
`video,vdisplay=1080`、`video,vrefresh=60`、`logo,mode=center`）写入内核 DT，
内核用同一模式显示 `logo_kernel.bmp`，因此 U-Boot → 内核 logo 是无缝的。

---

## 7. WiFi / Bluetooth（AIC8800）

* `overlay/hardware/aic/firmware/SDIO/aic8800D80/*` — 固件文件（11 个）。
* `patches/hardware_aic.patch` — `device-aic.mk` 固件目录 `firmware/USB` → `firmware/SDIO`；
  `aicbt.conf` `BtDeviceNode=/dev/aicbt_dev` → `/dev/ttyS7`。
* kernel AIC8800 驱动见第 5 节；蓝牙 sepolicy 见第 4 节。

---

## 8. 国内网络默认值（NTP + 联网探测 / captive portal）

**问题**：AOSP 默认用 `time.android.com` 校时、`connectivitycheck.gstatic.com` /
`www.google.com/generate_204` 做联网探测。国内网络下探测失败 → WiFi 显示"未连接到互联网"，
且 Android 会把该网络标记为 `NETWORK_SELECTION_DISABLED_NO_INTERNET_PERMANENT`（永久禁用自动连接）。

| 位置 | 内容 |
|---|---|
| `overlay/device/rockchip/rk3576/rk3576_newbeepi_a7_tv/overlay/frameworks/base/core/res/res/values/config.xml` | TV：`config_ntpServers` = `ntp.aliyun.com` / `ntp.tencent.com` / `cn.pool.ntp.org` |
| `patches/device_rockchip_common.patch` (`overlay_vendor/.../values/config.xml`) | 平板（`RkFwResOverlayVendor`）：同样改为国内 NTP |
| `overlay/device/rockchip/rk3576/overlay_networkstack/` | `NewBeePiNetworkStackOverlay`（RRO，target `com.android.networkstack`）：HTTP/HTTPS 探测 `connect.rom.miui.com/generate_204`，fallback `connectivitycheck.platform.hicloud.com` / `wifi.vivo.com.cn` |

---

## 9. TV 桌面与应用

* 使用 MindTheGapps 的 Google TV 桌面（`com.google.android.tvlauncher`）作为唯一 HOME，
  AOSP 的 `TvSampleLeanbackLauncher` 与 `TvProvision` 不再编入 TV 产品
  （见 `rk3576_newbeepi_a7_tv.mk`）。
* `patches/optional/device_google_atv_launcher.patch`（AOSP 示例桌面显示普通 LAUNCHER 应用）
  仅作参考保留，当前 TV 构建不使用。
* 曾自研的 `TvFileManager` 已移除（Play 商店/第三方文件管理器可替代）。
* TV 产品仍包含 AOSP `Gallery2`、`Music`；`MediaCenter`（Rockchip）由第 4 节的框架补丁修复。

---

## 10. MindTheGapps / Google TV 集成

* `scripts/integrate-gapps.sh` + `scripts/gen_gapps_bp.py`：见 [BUILD.md](BUILD.md) 第 3 节。
* `overlay/device/rockchip/rk3576/rk3576_newbeepi_a7_tv/gapps/`：
  * `atv_overlay/` — 源码重建的 `com.mtg.atvoverlay` RRO（target `android`，priority 1337，
    static），等价于 MindTheGapps 的 `ATVOverlay.apk`：设置默认助理 `com.google.android.katniss`、
    默认无障碍 `talkback`、默认输入/自动填充/桌面组件等 26 项 framework 资源。
  * `product/etc/default-permissions/default-atv-permissions.xml` — MindTheGapps 自带。
  * `product/etc/default-permissions/default-newbeepi-permissions.xml` — **新增**：
    给 `com.google.android.katniss` 默认授予 `RECORD_AUDIO`（否则 Android 16 上助理拒绝录音，
    且其权限申请 Activity `exported=false` 从后台进程启动会被拦截，导致"Google 助理用不了"）。
  * `product/etc/{permissions,sysconfig}`、`system/etc/permissions`、`system_ext/etc/permissions` —
    MindTheGapps 的 privapp 权限白名单与 sysconfig。
  * `product/etc/init/gapps.rc` — `setprop ro.com.google.gmsversion 16_202602`。

---

## 11. 开机动画无缝衔接

**问题**：原厂 `bootanimation.zip` 是 543x143 的横向画面（在 1080p 上不缩放、居中显示成很小一条），
且 `part0` 是纯黑帧、`part1` 从纯黑淡入；SurfaceFlinger 在 ~5.5 s 接管显示时，内核 logo
被替换成黑帧 → 看起来就是"logo 一闪就没了，第二屏第一帧也闪，没有衔接"。

**修改**：

* `overlay/device/rockchip/rk3576/rk3576_newbeepi_a7_tv/bootanimation.zip`（新，约 6.9 MB）：
  * canvas `1920 1080 60`；
  * `part0`：1920x1080 黑底 + `logo_kernel.bmp` 原尺寸居中（1672x941 @ (124,69)），
    与内核 logo 像素级一致；`c 1 45 part0` 停留约 0.75 秒；
  * `part1`：15 帧把 logo 淡出到黑（平滑过渡，不再突兀黑闪）；
  * `part2..part5`：原厂动画帧 **保持原始 543x143 尺寸居中显示（不放大）**，
    内容与原厂 `bootanimation.zip` 的 part1..part4 一一对应。
* `patches/device_rockchip_common.patch` (`device.mk`)：atv 分支的 bootanimation
  改为 `device/rockchip/rk3576/rk3576_newbeepi_a7_tv/bootanimation.zip`。
* 生成脚本：`scripts/make_bootanimation.py`。

> build14 曾把原厂 543x143 点状动画放大到 1600x421，用户反馈图标太大，build16 已恢复原始尺寸
> （只保留"首帧等于内核 logo + 淡出"的无缝部分）。

**未修改/待办**：

* 鼠标光标问题不是软件故障：2.4G 飞鼠键盘（`YYKQ Mouse`/`YYKQ Keyboard`）暴露了 MOUSE 输入设备，
  Android 检测到鼠标即显示指针；15 秒无操作会淡出（`PointerController`）。
* 以上 bootanimation 改动已编译进 **build14**（`update-newbeepi-a7-android16-tv-20261224-000739.img`）。

---

## 12. 电源菜单（长按电源键）、待机与蓝牙遥控

**位置**：`patches/device_google_atv.patch`
（`device/google/atv/overlay/TvFrameworkOverlay/res/values/config.xml`）

* `config_longPressOnPowerBehavior`：`3`（直接关机、无确认）→ **`1`**（Global actions menu）。
* 新增 `config_globalActionsList`：`power`、`restart`、`standby`
  → 长按电源键弹出"**关机 / 重启 / 待机**"菜单（字符串来自 framework 的
  `values-zh-rCN`；`TvSystemUI` 已绑定 `GlobalActionsComponent`，遥控器方向键可操作）。
* 短按电源键行为不变：`PowerManager.goToSleep` → Android 待机（`mWakefulness=Asleep`，
  WiFi 进入 early suspend，蓝牙保持 ON）。
* "待机"菜单项同样调用 `PowerManager.goToSleep`；蓝牙保持供电/开启，
  DTS `wireless_bluetooth` 的 `BT,wake_host-gpios = <&gpio4 RK_PB1>` 由
  `rfkill-bt` 驱动在 suspend prepare 时 `enable_irq_wake`，蓝牙遥控器按键可唤醒屏幕。
  已配对的 YYKQ BLE HID 遥控（`00001812` HOGP）在待机下可重连/唤醒。
* "关机"为真正 `shutdown`（PMIC 断电），之后只能按板载电源键 / 重新上电开机；
  想用蓝牙遥控"开机"请用"待机"。

## 13. 全部应用（All Apps）TV 辅助应用

**位置**：`overlay/device/rockchip/rk3576/rk3576_newbeepi_a7_tv/apps/NewBeePiAllApps/`
（`com.newbeepi.allapps`，platform 签名，product 分区；`rk3576_newbeepi_a7_tv.mk` 加入
`PRODUCT_PACKAGES += NewBeePiAllApps`）

* 背景：Google TV 桌面的"应用"页只列 `CATEGORY_LEANBACK_LAUNCHER` 应用，手机/平板类应用
  以及第三方桌面（如"萌新桌面" `com.mengxin.launcher.native`，只有 `LAUNCHER`/`HOME`）
  不会显示。
* App 声明 `QUERY_ALL_PACKAGES`，同时查询 `LEANBACK_LAUNCHER` 与 `LAUNCHER` 活动，去重后按
  本地化名称排序，用 6 列 `GridView` 展示（图标 72dp + 名称），方向键选择、确定键启动，
  返回键退出；`onResume` 时刷新（新装应用立即出现）。自身也声明
  `LEANBACK_LAUNCHER + LAUNCHER`，所以会出现在 Google TV 桌面"应用"里。
* 图标：512x512 渐变圆角底 + 电视 + 3x3 彩色磁贴，TV banner 640x360；由
  `scripts/make_allapps_icon.py` 生成（`res/mipmap-xxxhdpi/ic_launcher.png`、
  `res/drawable-xhdpi/banner.png`）。

## 14. 分辨率（4K 输出 / 设置分辨率）

**问题**：4K 显示器上只能输出 1080p，Android TV 设置里也没有/无法切换分辨率。

**原因**：Rockchip HWC（`drmhwc2`）默认 `vendor.hwc.enable_display_configs=false`，
`DrmDisplay::GetDisplayConfigs()` 只向上层（SurfaceFlinger/DisplayManager）上报当前 1 个 mode，
所以 `TvSettings → 分辨率` 列表只有一个 1920x1080（内核 DRM 实际有 32 个模式，含 4K/2K 等）。

**修改**：两个产品 mk 都增加：
```
PRODUCT_PROPERTY_OVERRIDES += vendor.hwc.enable_display_configs=true
```
（`rk3576_newbeepi_a7_tv.mk` / `rk3576_newbeepi_a7.mk`）

**实测验证**（build15 设备上临时 `setprop` + 重启 hwcomposer 验证）：
* `dumpsys display` / `SurfaceFlinger` 立即列出全部模式：`3840x2160@60.02/59.94/50/30/29.97/25/24/23.976`、
  `2560x1440@144/59.95`、`1920x1080@144/60/59.94/50`、`1280x720@...` 等；
* TvSettings 的"分辨率"界面（`ResolutionSelectionFragment`）使用 `DisplayManager.setGlobalUserPreferredDisplayMode()`
  切换（必须匹配精确刷新率，如 `60.024754` / `59.9401`）；
* 用 `cmd display set-user-preferred-display-mode 3840 2160 60.024754 0 true` 验证：
  `activeMode` 变为 `3840x2160@60.02`，同时系统保留 `Override size: 1920x1080`（逻辑 UI 仍为 1080p 缩放，不会变大）。

## 15. TV 开机鼠标指针 / 长按电源菜单遥控选择（build17）

**问题**：
1. 开机后屏幕上仍会出现鼠标指针（约 15 秒才自动淡出）。
2. 长按电源键弹出"关机 / 重启 / 待机"菜单后，遥控器方向键和确定键无法选择。

**原因**：
1. 蓝牙遥控器（YYKQ）的 HID 同时带 MOUSE collection。Android
   `PointerChoreographer` 在输入设备接入/变化时（`updatePointerControllersLocked()`）
   对 mouse/touchpad 设备无条件 `unfade()` 鼠标指针，遥控器开机自动连上蓝牙后指针就被显示；
   另外 `processMouseEventLocked()` 对任意鼠标事件（包括位移为 0 的报告）也都会 `unfade()`。
2. `GlobalActionsDialogLite` 的 TV 分支只把图标 `ImageView` 设为 focusable，但：
   * `GlobalActionsLayoutLite` 构造时为拦截外部点击设置了 `OnClickListener`（clickable → 自动 focusable）；
   * `MyAdapter.getView()` 给 `GlobalActionsItem` 整行也设置了 `OnClickListener`（同样自动 focusable）；
   * 图标在 `updateList()` 中创建时对话框窗口尚未 attach，`requestFocus()` 丢失；
     窗口显示后焦点被外层 clickable 布局/行抢占，遥控器方向键/确定键落不到图标上。

**修改**：
* `patches/frameworks_native.patch`（`frameworks/native` `services/inputflinger/PointerChoreographer.cpp`）：
  TV 产品（`ro.build.characteristics` 含 `tv`）不再在鼠标设备接入时自动 `unfade` 指针；
  并且只有指针实际移动或鼠标按下（`ACTION_DOWN` / `BUTTON_PRESS`）才 `unfade`。
  平板保持原行为；TV 上真正移动鼠标/点击仍会正常显示光标。
* `patches/frameworks_base.patch`（`GlobalActionsDialogLite.java`）：
  * TV 下取消 `GlobalActionsLayoutLite` 外层布局和 `GlobalActionsItem` 行容器的自动焦点；
  * 仅让图标 `ImageView` 获得焦点（同时 `focusableInTouchMode=true`，触屏模式也可用）；
  * `ActionsDialogLite.start()` 更新列表后 `post(focusFirstAction)`，等窗口 attach 后聚焦第一个操作；
  * `ActionsDialogLite.dispatchKeyEvent()` 兜底：无焦点时收到方向键/确定键自动聚焦第一个操作，
    确定键直接执行点击。
* `patches/series` 新增 `frameworks/native	frameworks_native.patch`。

## 16. 电源菜单焦点高亮不可见（build18）

**问题**：build17 后长按电源键菜单可以用遥控器左右切换，但看不出当前选中的是
"关机 / 重启 / 待机"哪一个。

**原因**（与是否恢复出厂设置无关）：
* 实机 `uiautomator dump` 确认焦点确实在三个操作图标之间切换（第二个图标变为
  `focused="true"`），但前后截图 SHA-256 完全相同，画面没有任何变化。
* Android 16 SystemUI 的 `QsInCompose.isEnabled()` 为 true，`SinglePressAction.create()`
  在 TV 分支之后执行：

  ```java
  if (QsInCompose.isEnabled()) {
      messageView.setTextColor(textAndIconColor);
      mIconView.setBackgroundTintList(ColorStateList.valueOf(surfaceContainerHighest));
      mIconView.setImageTintList(ColorStateList.valueOf(textAndIconColor));
  }
  ```

  把图标背景统一 tint 成同一种深色，覆盖了 `global_actions_lite_button_background`
  的 `state_focused` 颜色（`#808080`），文字颜色和图标也不随焦点变化，所以焦点虽然移动了，
  视觉上却完全没有区别。

**修改**：`patches/frameworks_base.patch`（`GlobalActionsDialogLite.java`）在
`QsInCompose` 之后为 TV 增加显式焦点样式（`OnFocusChangeListener`）：
* 选中：白色圆形背景 + 深色图标 + 白色加粗文字 + 图标放大 1.10 倍；
* 未选中：保持深色圆形背景 + 浅色图标/文字，不加粗、不放大。

## 17. 已知限制

* 板卡无麦克风（ALSA 仅 `rockchip-hdmi`，录音返回 `-ENOSYS`），Google 助理只能文字交互；
  要语音需外接 USB 麦克风（先切 USB Host 模式，内核已启用 `CONFIG_SND_USB_AUDIO=y`）
  或蓝牙带麦设备。
* 设备未通过 Google 认证，Play 商店会提示"设备未认证"。
* build16 起整包刷机首次开机自动清空 `/data`（原厂 `misc.img` 带 `--wipe_all`）；
  若需保留数据请使用工具跳过 `misc` 分区或只刷部分分区。
