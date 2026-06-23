package com.campus.safety.sync;

public interface SyncCallback {
    void onSuccess(String newVersion);
    void onError(String message);
    void onProgress(int percent);
}
