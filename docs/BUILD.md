# 编译说明 / Build guide

## 1. 环境要求

* Rockchip Android 16 SDK（kernel 6.12，`rk3576` 平台，manifest 分支如 `rk3572_android16_r6`），
  能正常编译 `rk3576` 的 Android 16 用户空间。
* Linux 编译主机（建议 ≥ 16 核、32 GB 内存、≥ 300 GB 磁盘），已按 Rockchip 文档装好依赖。
* 本仓库 `overlay/`、`patches/` 对应的 AOSP 树路径：
  * `device/rockchip/rk3576/...`
  * `kernel-6.12/...`（kernel 目录名以 SDK 为准）
  * `u-boot/...`
  * `hardware/aic/...`、`hardware/rockchip/usb/usb/...`
  * `frameworks/base`、`bootable/recovery`、`external/f2fs-tools`、`system/extras`
  * `packages/apps/Settings`、`TV/Settings`（TvSettings）、`TvSystemUI`

> 如果 SDK 的 kernel 目录不叫 `kernel-6.12`，把 `overlay/kernel-6.12/` 和
> `patches/kernel-6.12.patch` 对应到实际目录并在该目录 `git apply` 即可。

## 2. 应用补丁与新增文件

```bash
cd /path/to/aosp
/path/to/newbeepi-a7-android16/scripts/apply.sh
```

`apply.sh` 做两件事：

1. `cp -a overlay/. .` —— 把新增文件拷进 AOSP 树（设备树、kernel DTS/config、u-boot、
   TV 产品配置、overlay、GApps 脚本/配置、TvSettings USB UI、AIC8800 firmware 等）。
2. 按 `patches/series` 顺序，对每个项目 `git apply patches/<name>.patch`（重复执行会检测并跳过）。

新增但属于二进制的大文件（`kernel-6.12/logo*.bmp`、`bootanimation.zip`、AIC firmware）都在
`overlay/` 里，不在 patch 中。

## 3. 集成 MindTheGapps（仅 TV 产品需要）

Google 应用是专有 APK，不随本仓库分发。请自行下载
`MindTheGapps-16.0.0-arm64-ATV-full-*.zip`（ATV 版），然后：

```bash
cd /path/to/aosp
/path/to/newbeepi-a7-android16/scripts/integrate-gapps.sh \
    /path/to/MindTheGapps-16.0.0-arm64-ATV-full-20261128_211955.zip
```

脚本行为（`scripts/gen_gapps_bp.py`）：

* 解压 zip，把 `system/product`、`system/system_ext`、`system/system`、`system/addon.d`
  下的文件拷到 `device/rockchip/rk3576/rk3576_newbeepi_a7_tv/gapps/` 下对应目录；
* 17 个 APK 生成 Soong `android_app_import` 模块（`gapps/Android.bp`）：
  `presigned: true`、`preprocessed: true`、priv-app 加 `privileged: true`、
  `dex_preopt` 关闭、每个 APK 的 `<uses-library>` 填入 `optional_uses_libs`
  （跳过可见性受限的 `android.ext.adservices`）；
* 非 APK 文件（权限 XML、sysconfig XML、default-permissions、`gapps.rc`、`addon.d`）
  用 `PRODUCT_COPY_FILES` 拷到对应分区（`gapps/gapps.mk`）；
* zip 里的 `ATVOverlay.apk` **不会**装进镜像，而是使用 `gapps/atv_overlay/` 里
  源码重建的 RRO（包名 `com.mtg.atvoverlay`，同样的 26 项 framework 默认值）——
  因为 `prebuilt_etc` 无法装到 `<partition>/overlay/`，而静态 RRO 只从 overlay 目录加载。
* 保留本仓库自定义的 `product/etc/default-permissions/default-newbeepi-permissions.xml`
  （给 `com.google.android.katniss` 默认授予 `RECORD_AUDIO`）。

### 包名对照（方便排查）

| zip 里的 APK | 真实包名 |
|---|---|
| `Tubesky.apk` | `com.android.vending`（Play 商店） |
| `PrebuiltGmsCorePano.apk` | `com.google.android.gms` |
| `GoogleServicesFramework.apk` | `com.google.android.gsf` |
| `TVLauncher.apk` | `com.google.android.tvlauncher`（Google TV 桌面） |
| `TVRecommendations.apk` | `com.google.android.tvrecommendations` |
| `SetupWraithPrebuilt.apk` | `com.google.android.tungsten.setupwraith` |
| `Katniss.apk` | `com.google.android.katniss`（Google 助理） |
| `AtvRemoteService.apk` | `com.google.android.tv.remote.service` |
| `DfuService.apk` | `com.google.android.tv.dfuservice` |
| `Backdrop.apk` | `com.google.android.backdrop` |
| `AndroidMediaShell.apk` | `com.google.android.apps.mediashell`（Cast） |
| `GoogleTTS.apk` / `talkback.apk` | `com.google.android.tts` / `com.google.android.marvin.talkback` |
| `GoogleCalendarSyncAdapter.apk` | `com.google.android.syncadapters.calendar` |
| `GoogleFeedback.apk` / `GoogleExtShared.apk` | `com.google.android.feedback` / `com.google.android.ext.shared` |
| `ATVOverlay.apk`（未使用） | `com.mtg.atvoverlay` |

## 4. 编译

```bash
# TV 产品
scripts/build-tv.sh
# 平板产品
scripts/build-tablet.sh
```

等价的手动命令：

```bash
source build/envsetup.sh
lunch rk3576_newbeepi_a7_tv-bp4a-userdebug     # 或 rk3576_newbeepi_a7-bp4a-userdebug
./build.sh -A -u -J 10
```

产物在 `rockdev/Image-rk3576_newbeepi_a7_tv/`（平板为 `Image-rk3576_newbeepi_a7/`）：
`update.img`、`super.img`、`boot.img`、`recovery.img`、`misc.img`、`uboot.img`、`resource.img` 等。

`build-*.sh` 会把 `update.img` 复制为：
* TV：`update-newbeepi-a7-android16-tv-<YYYYMMDD-HHMMSS>.img`
* 平板：`update-newbeepi-a7-android16-lcd-<YYYYMMDD-HHMMSS>.img`

并打印 MD5。

> 首次编译（或切换过产品后）会重新生成大量 Soong 中间产物，TV 产品在 16 核机器上约 1–1.5 小时；
> 增量编译约 10–20 分钟。

## 5. 刷机

* 整包 `update.img` 用 Rockchip 刷机工具（RKDevTool / upgrade_tool）在 loader 模式下刷入。
  **整包刷机默认只覆盖固件分区，不会擦除 `/data`**（旧 app / 设置会保留）；要恢复出厂请在
  设置里恢复出厂，或在刷机工具中勾选擦除/格式化 userdata。
* 只刷某分区时可用 `adb reboot fastboot` 进入 fastbootd 后 `fastboot flash <partition> <img>`。

## 6. 修改开机动画（可选）

TV 产品的 `bootanimation.zip` 由 `scripts/make_bootanimation.py` 生成：

```bash
python3 scripts/make_bootanimation.py \
  --logo kernel-6.12/logo_kernel.bmp \
  --stock device/rockchip/common/bootanimation.zip \
  --out device/rockchip/rk3576/rk3576_newbeepi_a7_tv/bootanimation.zip
```

它把第一段设为与内核 logo 完全一致的 1920x1080 画面（logo 1672x941 居中于 (124,69)），
随后 16 帧淡入原厂点状动画（放大到 1600x421 居中），消除开机 logo 到 bootanim 之间的黑闪。
