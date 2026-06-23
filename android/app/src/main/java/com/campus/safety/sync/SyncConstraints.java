package com.campus.safety.sync;

import android.content.Context;
import android.net.ConnectivityManager;
import android.net.NetworkInfo;
import android.os.BatteryManager;
import android.content.Intent;
import android.content.IntentFilter;

public class SyncConstraints {
    public static boolean canSync(Context context) {
        return isWifiConnected(context) && isBatteryOk(context);
    }

    private static boolean isWifiConnected(Context context) {
        ConnectivityManager cm = (ConnectivityManager)
            context.getSystemService(Context.CONNECTIVITY_SERVICE);
        NetworkInfo info = cm.getActiveNetworkInfo();
        return info != null && info.isConnected()
            && info.getType() == ConnectivityManager.TYPE_WIFI;
    }

    private static boolean isBatteryOk(Context context) {
        IntentFilter filter = new IntentFilter(Intent.ACTION_BATTERY_CHANGED);
        Intent battery = context.registerReceiver(null, filter);
        if (battery == null) return false;
        int level = battery.getIntExtra(BatteryManager.EXTRA_LEVEL, -1);
        int scale = battery.getIntExtra(BatteryManager.EXTRA_SCALE, -1);
        return scale > 0 && (level * 100.0f / scale) > 30.0f;
    }
}
