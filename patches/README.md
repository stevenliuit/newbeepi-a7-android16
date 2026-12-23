# Patches

一个是项目一个 patch 文件，`series` 列出（AOSP 项目相对路径 <TAB> patch 文件名），
由 `scripts/apply.sh` 依次 `git -C <project> apply`。

* 文件位置：在 AOSP 根目录下对应项目目录中执行 `git apply`。
* 新增文件不在这里，而在 `../overlay/` 中（二进制/大文件也都在 overlay 里，
  例如 `kernel-6.12/logo*.bmp`、`bootanimation.zip`、AIC 固件）。
* `optional/device_google_atv_launcher.patch` 不在 `series` 中（仅供参考）。
* `kernel-6.12.patch` 不包含 `logo.bmp` / `logo_kernel.bmp` 的二进制改动（由 overlay 提供）。
