package com.campus.safety.sync;

import java.nio.ByteBuffer;
import java.security.MessageDigest;

public class DeltaCalculator {
    public static class DeltaResult {
        public byte[] deltaData;
        public byte[] sha256;
        public int deltaSize;
    }

    public static DeltaResult computeDelta(float[] currentWeights, float[] baseWeights) {
        if (currentWeights.length != baseWeights.length) {
            throw new IllegalArgumentException("Weight arrays must be same length");
        }
        int n = currentWeights.length;
        float[] diff = new float[n];
        for (int i = 0; i < n; i++) {
            diff[i] = currentWeights[i] - baseWeights[i];
        }

        ByteBuffer buf = ByteBuffer.allocate(n * 4);
        buf.asFloatBuffer().put(diff);

        byte[] data = buf.array();
        DeltaResult result = new DeltaResult();
        result.deltaData = data;
        result.deltaSize = data.length;
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            result.sha256 = md.digest(data);
        } catch (Exception e) {
            result.sha256 = new byte[32];
        }
        return result;
    }

    public static String bytesToHex(byte[] bytes) {
        StringBuilder sb = new StringBuilder();
        for (byte b : bytes) {
            sb.append(String.format("%02x", b));
        }
        return sb.toString();
    }
}
