# 固件构建记录 / Firmware builds

均为 `./build.sh -A -u -J 10` 产出，路径 `rockdev/Image-rk3576_newbeepi_a7_tv/` 或
`rockdev/Image-rk3576_newbeepi_a7/`（构建服务器 `/home/steven/rk-board-dev/android16`）。

| 产品 | 文件名 | 大小 (bytes) | MD5 | 说明 |
|---|---|---|---|---|
| TV | `update-newbeepi-a7-android16-tv-20261223-150525.img` | 1,445,083,779 | `9c3c5ebab624eeb58282db5716231e21` | build11：国内 NTP/联网探测默认、媒体中心修复、桌面列出普通应用、自研文件管理器/相册/音乐（后移除文件管理器） |
| TV | `update-newbeepi-a7-android16-tv-20261223-213712.img` | 1,972,681,347 | `5e5288ccce096816a061a5d5c10cc582` | build12：MindTheGapps 全套（GMS Core、Play 商店 `Tubesky`、Google TV 桌面、开机向导、YouTube、Katniss 等）+ 源码重建 ATVOverlay RRO；去掉示例桌面/TvProvision |
| TV | `update-newbeepi-a7-android16-tv-20261223-221602.img` | 1,972,685,443 | `53c9081f3c57a3b3289a07d64708dd33` | build13：在 build12 基础上增加 `default-newbeepi-permissions.xml`（给 Katniss 默认授 `RECORD_AUDIO`） |
| TV | `update-newbeepi-a7-android16-tv-20261224-000739.img` | 1,987,422,851 | `e4ce6aae4a1b9032fd791a35be47359a` | build14：build13 + 无缝 `bootanimation.zip`（1920x1080，首帧等于内核 logo；镜像内 `/system/media/bootanimation.zip` SHA-256 `cbf7a21a…`）；`super.img` 1.83 GB |
| TV | `update-newbeepi-a7-android16-tv-20261224-090052.img` | 1,987,590,787 | `002de0632c1b365285d45dc17407bc45` | **build15（最新）**：build14 + 长按电源键弹出"关机/重启/待机"菜单（`TvFrameworkOverlay` `config_longPressOnPowerBehavior=1`、`config_globalActionsList`）、`NewBeePiAllApps`（"全部应用"，含新图标/banner） |
| 平板 | `update-newbeepi-a7-android16-lcd-20261223-161955.img` | 1,917,825,667 | `3ac44c2903633d6ab65c2a6491bed950` | 平板：板级支持 + blank misc + recovery 修复 + USB HAL 等待补丁 + 国内 NTP/联网探测 |

恢复出厂（`recovery --wipe_all`）相关修复先后经过 TV build9（`recovery.img` 含 roots.cpp 修复）
与 build10（f2fs trim 关闭）。

## 说明

* build14 的无缝开机动画源文件：`overlay/device/rockchip/rk3576/rk3576_newbeepi_a7_tv/bootanimation.zip`，
  由 `scripts/make_bootanimation.py` 生成，`device.mk` atv 分支引用（见 [CHANGES.md](CHANGES.md) 第 11 节）。

## 校验命令

```bash
md5sum rockdev/Image-rk3576_newbeepi_a7_tv/update-newbeepi-a7-android16-tv-*.img
```
