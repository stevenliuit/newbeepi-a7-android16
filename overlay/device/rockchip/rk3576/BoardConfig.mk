#
# Copyright (c) 2023 Rockchip Electronics Co., Ltd
#

CURRENT_SDK_VERSION := RK3576_ANDROID16.0_RKR1

TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-a
TARGET_CPU_ABI := arm64-v8a
TARGET_CPU_ABI2 :=
TARGET_CPU_VARIANT := generic
TARGET_CPU_VARIANT_RUNTIME := cortex-a72

ifeq ($(DEVICE_IS_64BIT_ONLY), true)
    TARGET_2ND_ARCH :=
    TARGET_2ND_ARCH_VARIANT :=
    TARGET_2ND_CPU_ABI :=
    TARGET_2ND_CPU_ABI2 :=
    TARGET_2ND_CPU_VARIANT :=
else
    TARGET_2ND_ARCH := arm
    TARGET_2ND_ARCH_VARIANT := armv8-a
    TARGET_2ND_CPU_ABI := armeabi-v7a
    TARGET_2ND_CPU_ABI2 := armeabi
    TARGET_2ND_CPU_VARIANT := generic
    TARGET_2ND_CPU_VARIANT_RUNTIME := cortex-a53
endif

PRODUCT_UBOOT_CONFIG ?= rk3576-newbeepi-a7_defconfig
PRODUCT_KERNEL_ARCH ?= arm64
PRODUCT_KERNEL_DTS ?= rk3576-newbeepi-a7

#BOARD_AVB_ENABLE := true
# used for fstab_generator, sdmmc controller address
# RK3576: eMMC 2a330000.mmc, UFS 2a2d0000.ufs, SDMMC 2a310000.mmc
# Note: RK3576 vendor dtsi places devices directly under /devices/platform,
# without a /soc/ simple-bus level, so do NOT add the "soc/" prefix here.
PRODUCT_BOOT_DEVICE := 2a330000.mmc,2a2d0000.ufs
PRODUCT_SDMMC_DEVICE := 2a310000.mmc

BOARD_UBOOT_PARTITION_SIZE := 8388608

SF_PRIMARY_DISPLAY_ORIENTATION := 0

# Disable emulator for "make dist" until there is a 64-bit qemu kernel
BUILD_EMULATOR := false
TARGET_BOARD_PLATFORM := rk3576
TARGET_BOARD_PLATFORM_GPU := mali-G52
TARGET_BOARD_CPU ?= RK3576
TARGET_RK_GRALLOC_AIDL := true
TARGET_RK_GRALLOC_VERSION := 5
BOARD_USE_DRM := true

# Use Vulkan Skia
TARGET_USES_VULKAN := true

# RenderScript
BOARD_OVERRIDE_RS_CPU_VARIANT_32 := cortex-a53
BOARD_OVERRIDE_RS_CPU_VARIANT_64 := cortex-a72

TARGET_USES_64_BIT_BCMDHD := true

# HACK: Build apps as 64b for volantis_64_only
ifneq (,$(filter ro.zygote=zygote64, $(PRODUCT_DEFAULT_PROPERTY_OVERRIDES)))
TARGET_PREFER_32_BIT_APPS :=
TARGET_SUPPORTS_64_BIT_APPS := true
endif

# Sensors (NewBeePi A7 has no on-board sensors)
BOARD_SENSOR_ST ?= false
BOARD_SENSOR_MPU_VR ?= false
BOARD_SENSOR_MPU_PAD ?= false

BOARD_USES_GENERIC_INVENSENSE := false

TARGET_BOARD_PLATFORM_PRODUCT ?= tablet

ENABLE_CPUSETS := true

# Enable Dex compile opt as default
WITH_DEXPREOPT := true

BOARD_NFC_SUPPORT ?= false
BOARD_HAS_GPS ?= false

BOARD_GRAVITY_SENSOR_SUPPORT ?= false
BOARD_COMPASS_SENSOR_SUPPORT ?= false
BOARD_GYROSCOPE_SENSOR_SUPPORT ?= false
BOARD_PROXIMITY_SENSOR_SUPPORT ?= false
BOARD_LIGHT_SENSOR_SUPPORT ?= false
BOARD_PRESSURE_SENSOR_SUPPORT ?= false
BOARD_TEMPERATURE_SENSOR_SUPPORT ?= false
BOARD_USB_HOST_SUPPORT := true

BOARD_USE_SPARSE_SYSTEM_IMAGE := true

# Google Service and frp overlay
BUILD_WITH_GOOGLE_MARKET ?= false
BUILD_WITH_GOOGLE_MARKET_ALL ?= false
BUILD_WITH_GOOGLE_FRP := true
BUILD_WITH_GOOGLE_GMS_EXPRESS ?= false

#rknn
BOARD_RKNN_SUPPORT := true

# camera enable (NewBeePi A7 has no MIPI camera connector)
BOARD_CAMERA_SUPPORT ?= false
BOARD_CAMERA_SUPPORT_EXT ?= false
BOARD_CAMERA_AIDL ?= false
ALLOW_MISSING_DEPENDENCIES=true

#Config omx to support codec type.
BOARD_SUPPORT_VP9 := true
BOARD_SUPPORT_VP6 := false
BOARD_SUPPORT_HEVC_ENC := true

# Allow deprecated BUILD_ module types to get DDK building
BUILD_BROKEN_USES_BUILD_COPY_HEADERS := true
BUILD_BROKEN_USES_BUILD_HOST_EXECUTABLE := true
BUILD_BROKEN_USES_BUILD_HOST_SHARED_LIBRARY := true
BUILD_BROKEN_USES_BUILD_HOST_STATIC_LIBRARY := true

BOARD_SHOW_HDMI_SETTING ?= true

# for dynamaic afbc target
BOARD_HS_DYNAMIC_AFBC_TARGET := false

PRODUCT_HAVE_OPTEE := true

#trust is merging into uboot
BOARD_ROCKCHIP_TRUST_MERGE_TO_UBOOT := true

BOARD_BASEPARAMETER_SUPPORT := true

#pcie ethernet
PRODUCT_HAVE_PCIE_ETHERNET := true

#BOARD_HDMI_IN_SUPPORT := true
#BOARD_SUPPORT_MULTIAUDIO := true
