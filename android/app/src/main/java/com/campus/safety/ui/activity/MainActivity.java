package com.campus.safety.ui.activity;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.Build;
import android.os.Bundle;
import android.view.MenuItem;
import android.widget.Toast;

import androidx.activity.result.contract.ActivityResultContracts;
import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.fragment.app.Fragment;
import androidx.localbroadcastmanager.content.LocalBroadcastManager;
import androidx.viewpager2.adapter.FragmentStateAdapter;
import androidx.viewpager2.widget.ViewPager2;

import com.campus.safety.R;
import com.campus.safety.databinding.ActivityMainBinding;
import com.campus.safety.network.interceptor.ErrorInterceptor;
import com.campus.safety.service.CallMonitorService;
import com.campus.safety.ui.fragment.AlertsFragment;
import com.campus.safety.ui.fragment.CallCheckFragment;
import com.campus.safety.ui.fragment.CasesFragment;
import com.campus.safety.ui.fragment.HomeFragment;
import com.campus.safety.ui.fragment.ProfileFragment;

import java.util.ArrayList;
import java.util.List;

/**
 * 主 Activity
 * ============
 * - BottomNavigation 5 个 tab：首页 / 来电 / 案例 / 预警 / 我的
 * - 运行时权限批量请求
 * - 登录态监听
 * - ViewPager2 + FragmentStateAdapter 实现平滑切换与懒加载
 */
public class MainActivity extends AppCompatActivity {

    private ActivityMainBinding bd;

    private final androidx.activity.result.ActivityResultLauncher<String[]> permsLauncher =
        registerForActivityResult(new ActivityResultContracts.RequestMultiplePermissions(),
            result -> {
                int granted = 0;
                for (Boolean ok : result.values()) if (ok != null && ok) granted++;
                if (granted > 0) {
                    Toast.makeText(this, "已授权 " + granted + " 项权限，防护已启动", Toast.LENGTH_SHORT).show();
                    startMonitorService();
                }
            });

    private final BroadcastReceiver errorReceiver = new BroadcastReceiver() {
        @Override
        public void onReceive(Context context, Intent intent) {
            String action = intent.getAction();
            if (ErrorInterceptor.ACTION_UNAUTHORIZED.equals(action)) {
                Toast.makeText(MainActivity.this, "登录已过期，请重新登录", Toast.LENGTH_SHORT).show();
                startActivity(new Intent(MainActivity.this, LoginActivity.class)
                    .setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK));
                finish();
            } else if (ErrorInterceptor.ACTION_RATE_LIMITED.equals(action)) {
                Toast.makeText(MainActivity.this, "请求过于频繁，请稍后再试", Toast.LENGTH_SHORT).show();
            } else if (ErrorInterceptor.ACTION_SERVER_ERROR.equals(action)) {
                Toast.makeText(MainActivity.this, "服务器暂时不可用", Toast.LENGTH_SHORT).show();
            }
        }
    };

    @Override
    protected void onCreate(Bundle s) {
        super.onCreate(s);
        bd = ActivityMainBinding.inflate(getLayoutInflater());
        setContentView(bd.getRoot());

        // 使用 ViewPager2 替代 FragmentTransaction，提升滑动流畅度
        setupViewPager();

        bd.bottomNav.setOnItemSelectedListener(item -> {
            int id = item.getItemId();
            if (id == R.id.nav_home) bd.viewPager.setCurrentItem(0, false);
            else if (id == R.id.nav_call_check) bd.viewPager.setCurrentItem(1, false);
            else if (id == R.id.nav_cases) bd.viewPager.setCurrentItem(2, false);
            else if (id == R.id.nav_alerts) bd.viewPager.setCurrentItem(3, false);
            else if (id == R.id.nav_profile) bd.viewPager.setCurrentItem(4, false);
            return true;
        });

        // 权限请求
        requestRuntimePermissions();
    }

    private void setupViewPager() {
        bd.viewPager.setAdapter(new FragmentStateAdapter(this) {
            @NonNull @Override public Fragment createFragment(int pos) {
                switch (pos) {
                    case 0: return new HomeFragment();
                    case 1: return new CallCheckFragment();
                    case 2: return new CasesFragment();
                    case 3: return new AlertsFragment();
                    case 4: return new ProfileFragment();
                    default: return new HomeFragment();
                }
            }
            @Override public int getItemCount() { return 5; }
        });

        // 禁用滑动切换，防止与内部滚动冲突，保持 BottomNav 体验
        bd.viewPager.setUserInputEnabled(false);

        // 同步 ViewPager 与 BottomNav 状态
        bd.viewPager.registerOnPageChangeCallback(new ViewPager2.OnPageChangeCallback() {
            @Override
            public void onPageSelected(int position) {
                int menuId = new int[]{R.id.nav_home, R.id.nav_call_check, R.id.nav_cases,
                        R.id.nav_alerts, R.id.nav_profile}[position];
                bd.bottomNav.setSelectedItemId(menuId);
            }
        });
    }

    @Override
    protected void onResume() {
        super.onResume();
        IntentFilter f = new IntentFilter();
        f.addAction(ErrorInterceptor.ACTION_UNAUTHORIZED);
        f.addAction(ErrorInterceptor.ACTION_RATE_LIMITED);
        f.addAction(ErrorInterceptor.ACTION_SERVER_ERROR);
        LocalBroadcastManager.getInstance(this).registerReceiver(errorReceiver, f);
    }

    @Override
    protected void onPause() {
        super.onPause();
        LocalBroadcastManager.getInstance(this).unregisterReceiver(errorReceiver);
    }

    private void requestRuntimePermissions() {
        List<String> need = new ArrayList<>();
        String[] perms = {
            android.Manifest.permission.READ_PHONE_STATE,
            android.Manifest.permission.READ_CALL_LOG,
            android.Manifest.permission.RECEIVE_SMS,
            android.Manifest.permission.READ_SMS,
        };
        for (String p : perms) {
            if (ContextCompat.checkSelfPermission(this, p) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                need.add(p);
            }
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (ContextCompat.checkSelfPermission(this, android.Manifest.permission.POST_NOTIFICATIONS)
                != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                need.add(android.Manifest.permission.POST_NOTIFICATIONS);
            }
        }
        if (!need.isEmpty()) permsLauncher.launch(need.toArray(new String[0]));
        else startMonitorService();
    }

    private void startMonitorService() {
        Intent svc = new Intent(this, CallMonitorService.class);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            startForegroundService(svc);
        } else {
            startService(svc);
        }
    }

    public void switchToTab(int idx) {
        if (idx < 0 || idx >= 5) return;
        bd.viewPager.setCurrentItem(idx, true);
    }
}
