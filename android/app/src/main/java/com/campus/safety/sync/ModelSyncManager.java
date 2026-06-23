package com.campus.safety.sync;

import android.content.Context;
import android.util.Base64;
import android.util.Log;

import com.campus.safety.network.api.CampusApi;
import com.campus.safety.model.ApiResponse;

import java.util.HashMap;
import java.util.Map;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class ModelSyncManager {
    private static final String TAG = "ModelSyncManager";
    private final Context context;
    private final CampusApi api;
    private final String deviceId;

    public ModelSyncManager(Context context, CampusApi api, String deviceId) {
        this.context = context;
        this.api = api;
        this.deviceId = deviceId;
    }

    public void syncIfNeeded(
            float[] currentWeights,
            float[] baseWeights,
            String baseVersion,
            int fineTuneSampleCount,
            SyncCallback callback) {

        if (!SyncConstraints.canSync(context)) {
            callback.onError("Sync constraints not met (WiFi + battery > 30%)");
            return;
        }

        if (currentWeights == null || baseWeights == null) {
            callback.onError("Weight data not available");
            return;
        }

        DeltaCalculator.DeltaResult delta = DeltaCalculator.computeDelta(currentWeights, baseWeights);
        String sha256hex = DeltaCalculator.bytesToHex(delta.sha256);

        Map<String, Object> body = new HashMap<>();
        body.put("device_id", deviceId);
        body.put("base_version", baseVersion);
        body.put("delta_data", Base64.encodeToString(delta.deltaData, Base64.NO_WRAP));
        body.put("delta_size", delta.deltaSize);
        body.put("sample_count", fineTuneSampleCount);
        body.put("sha256", sha256hex);

        api.uploadModelDelta(body).enqueue(new Callback<ApiResponse<Map<String, Object>>>() {
            @Override
            public void onResponse(Call<ApiResponse<Map<String, Object>>> call, Response<ApiResponse<Map<String, Object>>> response) {
                if (response.isSuccessful() && response.body() != null) {
                    ApiResponse<Map<String, Object>> apiResp = response.body();
                    if (apiResp.code == 200) {
                        callback.onSuccess("synced");
                    } else {
                        callback.onError(apiResp.message);
                    }
                } else {
                    callback.onError("Upload failed: " + response.code());
                }
            }

            @Override
            public void onFailure(Call<ApiResponse<Map<String, Object>>> call, Throwable t) {
                callback.onError("Network error: " + t.getMessage());
            }
        });
    }
}
