package org.ibeet.glinttweaks.client;

import org.ibeet.glinttweaks.GlintTweaksDefaults;

/**
 * Pure math shared by the glint renderer and the offline self-test.
 *
 * <p>The 1.21.1 vanilla formula is {@code (long)(millis * glintSpeed * 8.0)}.
 * 1.18.2 has the same moduli and matrix composition, but no speed multiplier.</p>
 */
public final class GlintTweaksMath {

    public static final long HORIZONTAL_PERIOD = 110000L;
    public static final long VERTICAL_PERIOD = 30000L;

    private GlintTweaksMath() {
    }

    public static long glintTimeMillis(long millis, float speed) {
        return (long) ((double) millis * (double) GlintTweaksDefaults.clamp(speed) * 8.0D);
    }

    public static float horizontalOffset(long glintTime) {
        return (float) (glintTime % HORIZONTAL_PERIOD) / 110000.0F;
    }

    public static float verticalOffset(long glintTime) {
        return (float) (glintTime % VERTICAL_PERIOD) / 30000.0F;
    }
}
