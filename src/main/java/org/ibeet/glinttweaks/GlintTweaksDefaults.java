package org.ibeet.glinttweaks;

/**
 * Shared defaults and bounds for the two glint options.
 *
 * <p>Defaults match the vanilla 1.21.1 options: speed 0.5, strength 0.75. The
 * 1.18.2 baseline is speed 1.0 (no multiplier) and strength 1.0 (no {@code
 * GlintAlpha} uniform); both values are exposed as the top of the 0..1 slider.</p>
 */
public final class GlintTweaksDefaults {

    public static final float DEFAULT_SPEED = 0.5F;
    public static final float DEFAULT_STRENGTH = 0.75F;
    public static final float MIN_VALUE = 0.0F;
    public static final float MAX_VALUE = 1.0F;

    private GlintTweaksDefaults() {
    }

    public static float clamp(float value) {
        return Math.max(MIN_VALUE, Math.min(MAX_VALUE, value));
    }
}
