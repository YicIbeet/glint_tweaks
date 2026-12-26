package org.ibeet.glinttweaks.client;

import net.minecraft.client.Options;
import org.ibeet.glinttweaks.GlintTweaksDefaults;

/**
 * Safe accessors for the glint values on the client Options instance.
 *
 * <p>The fallback values are only used if the Options mixin did not apply; the
 * normal path reads the duck interface implemented by that mixin.</p>
 */
public final class GlintTweaksValues {

    private GlintTweaksValues() {
    }

    public static float glintSpeed(Options options) {
        return options instanceof GlintOptionsAccess access
                ? access.glintTweaks$getGlintSpeed()
                : GlintTweaksDefaults.DEFAULT_SPEED;
    }

    public static void setGlintSpeed(Options options, double value) {
        if (options instanceof GlintOptionsAccess access) {
            access.glintTweaks$setGlintSpeed((float) value);
        }
    }

    public static float glintStrength(Options options) {
        return options instanceof GlintOptionsAccess access
                ? access.glintTweaks$getGlintStrength()
                : GlintTweaksDefaults.DEFAULT_STRENGTH;
    }

    public static void setGlintStrength(Options options, double value) {
        if (options instanceof GlintOptionsAccess access) {
            access.glintTweaks$setGlintStrength((float) value);
        }
    }
}
