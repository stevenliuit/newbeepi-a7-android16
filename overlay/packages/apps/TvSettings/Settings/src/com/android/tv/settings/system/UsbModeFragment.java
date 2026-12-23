/*
 * Copyright (C) 2025 The Android Open Source Project
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package com.android.tv.settings.system;

import static android.hardware.usb.UsbPortStatus.DATA_ROLE_DEVICE;
import static android.hardware.usb.UsbPortStatus.DATA_ROLE_HOST;
import static android.hardware.usb.UsbPortStatus.POWER_ROLE_SINK;
import static android.hardware.usb.UsbPortStatus.POWER_ROLE_SOURCE;

import android.app.tvsettings.TvSettingsEnums;
import android.hardware.usb.UsbManager;
import android.hardware.usb.UsbPort;
import android.hardware.usb.UsbPortStatus;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.TextUtils;
import android.util.Log;
import android.widget.Toast;

import androidx.annotation.Keep;
import androidx.preference.Preference;
import androidx.preference.PreferenceGroup;

import com.android.tv.settings.R;
import com.android.tv.settings.RadioPreference;
import com.android.tv.settings.SettingsPreferenceFragment;

import java.util.List;

/**
 * Lets the user switch the OTG port between USB device/ADB and USB host mode.
 */
@Keep
public class UsbModeFragment extends SettingsPreferenceFragment {
    private static final String TAG = "UsbModeFragment";

    private static final String KEY_USB_MODE_GROUP = "usb_mode_group";
    private static final String KEY_USB_MODE_DEVICE = "usb_mode_device";
    private static final String KEY_USB_MODE_HOST = "usb_mode_host";

    private UsbManager mUsbManager;
    private PreferenceGroup mPreferenceGroup;
    private RadioPreference mDevicePref;
    private RadioPreference mHostPref;
    private Handler mHandler;

    @Override
    public void onCreatePreferences(Bundle savedInstanceState, String rootKey) {
        setPreferencesFromResource(R.xml.usb_mode, null);
        mUsbManager = requireContext().getSystemService(UsbManager.class);
        mPreferenceGroup = findPreference(KEY_USB_MODE_GROUP);
        mDevicePref = findPreference(KEY_USB_MODE_DEVICE);
        mHostPref = findPreference(KEY_USB_MODE_HOST);
        mHandler = new Handler(Looper.getMainLooper());
    }

    @Override
    public void onResume() {
        super.onResume();
        refresh();
    }

    @Override
    public void onPause() {
        super.onPause();
        if (mHandler != null) {
            mHandler.removeCallbacksAndMessages(null);
        }
    }

    @Override
    public boolean onPreferenceTreeClick(Preference preference) {
        final String key = preference.getKey();
        if (!TextUtils.isEmpty(key)
                && (KEY_USB_MODE_DEVICE.equals(key) || KEY_USB_MODE_HOST.equals(key))) {
            final boolean wantHost = KEY_USB_MODE_HOST.equals(key);
            final RadioPreference selected = wantHost ? mHostPref : mDevicePref;
            selectPreference(selected);
            if (!switchMode(wantHost)) {
                Toast.makeText(requireContext(), R.string.usb_mode_switch_failed,
                        Toast.LENGTH_SHORT).show();
            }
            // Refresh once the HAL/kernel role transition has completed.
            mHandler.postDelayed(this::refresh, 1500);
            mHandler.postDelayed(this::refresh, 4500);
            return true;
        }
        return super.onPreferenceTreeClick(preference);
    }

    private void selectPreference(RadioPreference selected) {
        if (selected == null) {
            return;
        }
        selected.setChecked(true);
        if (mPreferenceGroup != null) {
            selected.clearOtherRadioPreferences(mPreferenceGroup);
        }
    }

    private UsbPortStatus getPortStatus() {
        if (mUsbManager == null) {
            return null;
        }
        final List<UsbPort> ports = mUsbManager.getPorts();
        for (UsbPort port : ports) {
            final UsbPortStatus status = port.getStatus();
            if (status != null && status.isConnected()) {
                return status;
            }
        }
        return null;
    }

    private void refresh() {
        if (!isAdded() || getContext() == null) {
            return;
        }
        final UsbPortStatus status = getPortStatus();
        final boolean isHost = status != null
                && status.getCurrentDataRole() == DATA_ROLE_HOST;
        if (isHost) {
            selectPreference(mHostPref);
        } else {
            selectPreference(mDevicePref);
        }
    }

    private boolean switchMode(boolean host) {
        if (mUsbManager == null) {
            return false;
        }
        final List<UsbPort> ports = mUsbManager.getPorts();
        for (UsbPort port : ports) {
            final UsbPortStatus status = port.getStatus();
            if (status == null || !status.isConnected()) {
                continue;
            }
            final int targetDataRole = host ? DATA_ROLE_HOST : DATA_ROLE_DEVICE;
            if (status.getCurrentDataRole() == targetDataRole) {
                return true;
            }
            int powerRole = status.getCurrentPowerRole();
            if (powerRole != POWER_ROLE_SOURCE && powerRole != POWER_ROLE_SINK) {
                powerRole = host ? POWER_ROLE_SOURCE : POWER_ROLE_SINK;
            }
            try {
                port.setRoles(powerRole, targetDataRole);
                Log.i(TAG, "Requested USB data role " + (host ? "host" : "device"));
                return true;
            } catch (RuntimeException e) {
                Log.e(TAG, "Failed to switch USB role", e);
                return false;
            }
        }
        Log.w(TAG, "No connected USB port found");
        return false;
    }

    @Override
    protected int getPageId() {
        return TvSettingsEnums.SYSTEM;
    }
}
