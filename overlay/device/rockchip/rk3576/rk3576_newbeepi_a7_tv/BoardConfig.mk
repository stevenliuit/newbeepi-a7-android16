#
# Copyright 2023 The Android Open-Source Project
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

# RK3576 Android 16 TV variant (kernel 6.12)
BOARD_SHIPPING_API_LEVEL := 202504
ROCKCHIP_LUNCHING_API_LEVEL := 202504

# Use the AOSP Android TV product family (Leanback / TV framework / TvSettings)
TARGET_BOARD_PLATFORM_PRODUCT := atv

PRODUCT_KERNEL_VERSION := 6.12

TARGET_BOARD_CPU := RK3576

BUILD_WITH_GO_OPT := false

#64-bit only
DEVICE_IS_64BIT_ONLY := true

# NewBeePi A7: no MIPI camera, no sensors, dual GbE + M.2 PCIe + HDMI
BOARD_GRAVITY_SENSOR_SUPPORT := false
BOARD_COMPASS_SENSOR_SUPPORT := false
BOARD_GYROSCOPE_SENSOR_SUPPORT := false
BOARD_PROXIMITY_SENSOR_SUPPORT := false
BOARD_LIGHT_SENSOR_SUPPORT := false
BOARD_CAMERA_SUPPORT := false
BOARD_CAMERA_SUPPORT_EXT := false
BOARD_CAMERA_AIDL := false
BOARD_CAMERA_SUPPORT_AUTOMOTIVE := false

PRODUCT_KERNEL_DTS := rk3576-newbeepi-a7
PRODUCT_KERNEL_CONFIG += rk3576-newbeepi-a7.config

BOARD_HS_ETHERNET := true
TARGET_USE_AUDIO_AIDL := true

# The legacy Rockchip ATV audio policy uses pre-Android-16 AudioPolicyManager APIs.
# Use the stock AOSP AudioPolicyManager for this ATV product.
BOARD_USE_ROCKCHIP_ATV_AUDIO_POLICY := false

BOARD_SEPOLICY_DIRS += $(TARGET_DEVICE_DIR)/sepolicy

include device/rockchip/rk3576/BoardConfig.mk
