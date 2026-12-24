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

# First lunching is A16, api_level is 36
PRODUCT_SHIPPING_API_LEVEL := 36
PRODUCT_DTBO_TEMPLATE := $(LOCAL_PATH)/dt-overlay.in

-include hardware/rockchip/rvcam/rvcam_config.mk
include device/rockchip/common/build/rockchip/DynamicPartitions.mk
include device/rockchip/rk3576/rk3576_newbeepi_a7_tv/BoardConfig.mk
include device/rockchip/common/BoardConfig.mk

$(call inherit-product-if-exists, packages/services/Car/cpp/evs/apps/evs_etc.mk)
$(call inherit-product-if-exists, hardware/rockchip/rvcam/rvcam_device.mk)
$(call inherit-product, device/rockchip/rk3576/device.mk)
$(call inherit-product, device/rockchip/common/device.mk)
$(call inherit-product, frameworks/native/build/tablet-10in-xhdpi-2048-dalvik-heap.mk)

DEVICE_PACKAGE_OVERLAYS += $(LOCAL_PATH)/../overlay
DEVICE_PACKAGE_OVERLAYS += $(LOCAL_PATH)/overlay

PRODUCT_CHARACTERISTICS := tv

PRODUCT_NAME := rk3576_newbeepi_a7_tv
PRODUCT_DEVICE := rk3576_newbeepi_a7_tv
PRODUCT_BRAND := rockchip
PRODUCT_MODEL := RK3576 NewBeePi A7 TV
PRODUCT_MANUFACTURER := rockchip
PRODUCT_AAPT_PREF_CONFIG := xhdpi

# AOSP Android TV input method / provisioning.
# NOTE: the HOME app is the Google TV launcher (TVLauncher from MindTheGapps), so the AOSP
# TvSampleLeanbackLauncher is intentionally not built for this product.
PRODUCT_PACKAGES += \
    LeanbackIME

# Basic TV apps: domestic captive-portal/NTP overlay, AOSP gallery + music,
# NewBeePi "All Apps" helper (lists LAUNCHER apps that Google TV launcher hides).
PRODUCT_PACKAGES += \
    NewBeePiNetworkStackOverlay \
    NewBeePiAllApps \
    Gallery2 \
    Music

# MindTheGapps (Google TV): GMS core, Google TV launcher, YouTube, TTS, TalkBack, Katniss...
$(call inherit-product, device/rockchip/rk3576/rk3576_newbeepi_a7_tv/gapps/gapps.mk)

#
## add Rockchip properties
#
PRODUCT_PROPERTY_OVERRIDES += ro.sf.lcd_density=320
PRODUCT_PROPERTY_OVERRIDES += ro.wifi.sleep.power.down=true
PRODUCT_PROPERTY_OVERRIDES += persist.wifi.sleep.delay.ms=0
PRODUCT_PROPERTY_OVERRIDES += persist.bt.power.down=true
PRODUCT_PROPERTY_OVERRIDES += vendor.hwc.device.primary=HDMI-A
PRODUCT_PROPERTY_OVERRIDES += persist.vendor.bluetooth_port=/dev/ttyS7
PRODUCT_PROPERTY_OVERRIDES += persist.vendor.usb_mode=device
# Expose every EDID mode (4K/1440p/1080p/...) to SurfaceFlinger so the
# Android TV resolution picker can switch modes.
PRODUCT_PROPERTY_OVERRIDES += vendor.hwc.enable_display_configs=true

# Default language/region and timezone
PRODUCT_LOCALES := zh_CN en_US
PRODUCT_SYSTEM_PROPERTIES += \
    persist.sys.locale=zh-CN \
    persist.sys.timezone=Asia/Shanghai

PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/media_profiles_default.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_profiles_V1_0.xml
