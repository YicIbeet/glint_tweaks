package org.ibeet.glinttweaks;

/**
 * Single source of truth for the version string.
 *
 * <p>Must match {@code gradle.properties} {@code mod_version} and {@code release.json}.</p>
 */
public final class GlintTweaksMetadata {

    public static final String MOD_VERSION = "1.0.0";

    private GlintTweaksMetadata() {
    }
}
