package org.ibeet.glinttweaks.client;

/**
 * Duck interface added to {@code net.minecraft.client.Options} by
 * {@code org.ibeet.glinttweaks.mixin.OptionsMixin}.
 *
 * <p>Keeping the two values on the vanilla Options instance makes the option
 * screens and the renderer read the same source of truth. The persistence helper
 * reads and writes them through this interface.</p>
 */
public interface GlintOptionsAccess {

    float glintTweaks$getGlintSpeed();

    void glintTweaks$setGlintSpeed(float value);

    float glintTweaks$getGlintStrength();

    void glintTweaks$setGlintStrength(float value);
}
